from __future__ import annotations

import asyncio
import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

import httpx

from .checks import answers_match
from .config import ChartTrapConfig
from .eval_adapters import (
    MODEL_PRICING_PER_M,
    AnthropicAdapter,
    DryRunMockAdapter,
    GoogleAdapter,
    ModelAdapter,
    OpenAIAdapter,
    create_adapter,
    estimate_cost_usd,
)
from .schemas import AnswerType, EvalPrediction, TaskRecord

__all__ = [
    "MODEL_PRICING_PER_M",
    "AnthropicAdapter",
    "DryRunMockAdapter",
    "EvalCache",
    "GoogleAdapter",
    "ModelAdapter",
    "OpenAIAdapter",
    "build_prompt",
    "create_adapter",
    "estimate_cost_usd",
    "evaluate_tasks",
    "evaluate_tasks_async",
    "parse_model_answer",
]


def build_prompt(task: TaskRecord) -> str:
    fmt_hint = {
        AnswerType.NUMERIC: "a single number (no units, no % sign, no extra text)",
        AnswerType.STRING: "the exact requested label or category string",
        AnswerType.RANK_LIST: "a comma-separated list from highest to lowest",
    }[task.answer_type]
    return (
        "You are evaluating a business analytics chart. Read the chart carefully and answer the question.\n"
        f"Question: {task.question}\n\n"
        f'Respond ONLY with valid JSON of the form {{"answer": <value>}} where <value> is {fmt_hint}.'
    )


def parse_model_answer(
    raw_response: str,
    answer_type: AnswerType,
) -> tuple[float | str | list[str] | None, str | None]:
    text = raw_response.strip()
    if not text:
        return None, "Empty response"

    extracted: Any = None
    json_match = re.search(r"\{.*?\}", text, flags=re.DOTALL)
    if json_match:
        try:
            obj = json.loads(json_match.group(0))
            if isinstance(obj, dict) and "answer" in obj:
                extracted = obj["answer"]
        except json.JSONDecodeError:
            pass

    if extracted is None:
        tag_match = re.search(r"<answer>(.*?)</answer>", text, flags=re.DOTALL | re.IGNORECASE)
        extracted = tag_match.group(1).strip() if tag_match else text.splitlines()[-1].strip()

    if answer_type == AnswerType.NUMERIC:
        if isinstance(extracted, (int, float)) and not isinstance(extracted, bool):
            return float(extracted), None
        s = str(extracted).strip().replace(",", "").replace("$", "").replace("%", "")
        num_match = re.search(r"[-+]?\d*\.?\d+", s)
        if not num_match:
            return None, f"Could not parse numeric value from: {extracted!r}"
        return float(num_match.group(0)), None

    if answer_type == AnswerType.RANK_LIST:
        if isinstance(extracted, list):
            return [str(x).strip() for x in extracted if str(x).strip()], None
        s = str(extracted).strip()
        sep = ">" if ">" in s else ","
        parts = [p.strip().strip('"').strip("'") for p in s.split(sep) if p.strip()]
        if not parts:
            return None, f"Could not parse rank list from: {extracted!r}"
        return parts, None

    s = str(extracted).strip().strip('"').strip("'")
    return (s, None) if s else (None, "Empty string answer")


class EvalCache:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._data: dict[str, dict[str, Any]] = {}
        if self.path.exists():
            try:
                self._data = json.loads(self.path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self._data = {}

    @staticmethod
    def make_key(model: str, task_id: str, prompt: str) -> str:
        ph = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12]
        return f"{model}::{task_id}::{ph}"

    def get(self, key: str) -> dict[str, Any] | None:
        return self._data.get(key)

    def set(self, key: str, value: dict[str, Any]) -> None:
        self._data[key] = value

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")


def _score_to_prediction(
    task: TaskRecord,
    model_name: str,
    adapter: ModelAdapter,
    raw: str,
    in_tokens: int,
    out_tokens: int,
    cost_usd: float,
    latency_ms: float,
    cached: bool,
) -> EvalPrediction:
    parsed, parse_err = parse_model_answer(raw, task.answer_type)
    ok = answers_match(parsed, task.answer, task.answer_type, task.tolerance, task.tolerance_abs_floor)
    return EvalPrediction(
        task_id=task.id,
        model=model_name,
        provider=adapter.provider,
        raw_response=raw,
        parsed_answer=parsed,
        is_correct=ok,
        parse_error=parse_err,
        latency_ms=latency_ms,
        input_tokens=in_tokens,
        output_tokens=out_tokens,
        cost_usd=cost_usd,
        cached=cached,
        is_dry_run=adapter.is_dry_run,
    )


async def evaluate_tasks_async(
    tasks: list[TaskRecord],
    models: list[str],
    cfg: ChartTrapConfig,
    dry_run: bool = False,
    use_cache: bool = True,
) -> list[EvalPrediction]:
    cache = EvalCache(cfg.eval.cache_path)
    sem = asyncio.Semaphore(cfg.eval.max_concurrency)
    adapters = {m: create_adapter(m, cfg, dry_run=dry_run) for m in models}
    img_bytes_map = {t.id: Path(t.image_path).read_bytes() for t in tasks}

    total_calls = len(models) * len(tasks)
    completed = 0

    async def run_one(task: TaskRecord, model_name: str) -> EvalPrediction:
        nonlocal completed
        adapter = adapters[model_name]
        prompt = build_prompt(task)
        cache_key = EvalCache.make_key(model_name, task.id, prompt)

        cached = cache.get(cache_key) if use_cache else None
        if cached is not None:
            completed += 1
            return _score_to_prediction(
                task, model_name, adapter, cached["raw_response"],
                cached.get("input_tokens", 0), cached.get("output_tokens", 0),
                cached.get("cost_usd", 0.0), latency_ms=0.0, cached=True,
            )

        async with sem:
            last_err: Exception | None = None
            for attempt in range(cfg.eval.max_retries):
                t0 = time.perf_counter()
                try:
                    res = await adapter.predict(task, prompt, img_bytes_map[task.id])
                    dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                    in_tok, out_tok = int(res.get("input_tokens", 0)), int(res.get("output_tokens", 0))
                    cost = 0.0 if adapter.is_dry_run else estimate_cost_usd(model_name, in_tok, out_tok)
                    raw = str(res["raw_response"])
                    if use_cache:
                        cache.set(cache_key, {"raw_response": raw, "input_tokens": in_tok, "output_tokens": out_tok, "cost_usd": cost})
                    pred = _score_to_prediction(task, model_name, adapter, raw, in_tok, out_tok, cost, dt_ms, cached=False)
                    completed += 1
                    if completed % 10 == 0 or completed == total_calls:
                        if use_cache:
                            cache.save()
                        print(f"[eval] {completed}/{total_calls} ({model_name} {task.id}: {'OK' if pred.is_correct else 'MISS'})", flush=True)
                    return pred
                except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
                    last_err = exc
                    if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code in (400, 401, 403, 404):
                        break
                    wait_sec = 0.4 * (2**attempt)
                    if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code == 429:
                        retry_after = exc.response.headers.get("Retry-After")
                        try:
                            wait_sec = max(2.0, float(retry_after)) if retry_after else min(30.0, 2.5 * (2**attempt))
                        except ValueError:
                            wait_sec = min(30.0, 2.5 * (2**attempt))
                    await asyncio.sleep(wait_sec)

            completed += 1
            if completed % 10 == 0 or completed == total_calls:
                print(f"[eval] {completed}/{total_calls} ({model_name} {task.id}: ERROR: {last_err})", flush=True)
            return EvalPrediction(
                task_id=task.id,
                model=model_name,
                provider=adapter.provider,
                raw_response=f"ERROR: {last_err}",
                parsed_answer=None,
                is_correct=False,
                parse_error=str(last_err),
                latency_ms=0.0,
                is_dry_run=adapter.is_dry_run,
            )

    preds = await asyncio.gather(*(run_one(t, m) for m in models for t in tasks))
    if use_cache:
        cache.save()
    return list(preds)


def _run_dry_coro_sync(coro):
    # Step synchronous dry-run coroutines without creating an asyncio socketpair (fails in restricted sandboxes).
    try:
        while True:
            coro.send(None)
    except StopIteration as stop:
        return stop.value


def evaluate_tasks(
    tasks: list[TaskRecord],
    models: list[str],
    cfg: ChartTrapConfig,
    dry_run: bool = False,
    use_cache: bool = True,
) -> list[EvalPrediction]:
    if dry_run or all(m.startswith("dry-run") for m in models):
        cache = EvalCache(cfg.eval.cache_path)
        adapters = {m: create_adapter(m, cfg, dry_run=True) for m in models}
        img_bytes_map = {t.id: Path(t.image_path).read_bytes() for t in tasks}
        preds: list[EvalPrediction] = []
        for m in models:
            adapter = adapters[m]
            for task in tasks:
                prompt = build_prompt(task)
                cache_key = EvalCache.make_key(m, task.id, prompt)
                cached = cache.get(cache_key) if use_cache else None
                if cached is not None:
                    preds.append(
                        _score_to_prediction(
                            task, m, adapter, cached["raw_response"],
                            cached.get("input_tokens", 0), cached.get("output_tokens", 0),
                            cached.get("cost_usd", 0.0), latency_ms=0.0, cached=True,
                        )
                    )
                    continue
                t0 = time.perf_counter()
                res = _run_dry_coro_sync(adapter.predict(task, prompt, img_bytes_map[task.id]))
                dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                in_tok, out_tok = int(res.get("input_tokens", 0)), int(res.get("output_tokens", 0))
                raw = str(res["raw_response"])
                if use_cache:
                    cache.set(cache_key, {"raw_response": raw, "input_tokens": in_tok, "output_tokens": out_tok, "cost_usd": 0.0})
                preds.append(_score_to_prediction(task, m, adapter, raw, in_tok, out_tok, 0.0, dt_ms, cached=False))
        if use_cache:
            cache.save()
        return preds

    return asyncio.run(evaluate_tasks_async(tasks, models, cfg, dry_run=dry_run, use_cache=use_cache))
