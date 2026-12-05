from __future__ import annotations

import base64
import hashlib
import json
import os
import random
from abc import ABC, abstractmethod
from typing import Any, ClassVar

import httpx

from .config import ChartTrapConfig
from .schemas import AnswerType, QuestionType, TaskRecord

# Approximate USD per 1M tokens (input, output) for logging
MODEL_PRICING_PER_M: dict[str, tuple[float, float]] = {
    "claude-3-5-sonnet": (3.0, 15.0),
    "claude-3-7-sonnet": (3.0, 15.0),
    "claude-sonnet-4": (3.0, 15.0),
    "gpt-4o": (2.5, 10.0),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4.1": (2.0, 8.0),
    "gemini-2.5-flash": (0.15, 0.60),
    "gemini-2.5-pro": (1.25, 10.0),
    "gemini-3.5-flash-lite": (0.10, 0.40),
    "gemini-3.6-flash": (0.15, 0.60),
    "gemini-3.8-flash": (0.20, 0.80),
}


def estimate_cost_usd(model: str, in_tokens: int, out_tokens: int) -> float:
    for prefix, (pin, pout) in MODEL_PRICING_PER_M.items():
        if prefix in model.lower():
            return round((in_tokens * pin + out_tokens * pout) / 1_000_000.0, 6)
    return round((in_tokens * 1.0 + out_tokens * 4.0) / 1_000_000.0, 6)


def _raise_for_api_error(resp: httpx.Response, provider: str) -> None:
    if resp.is_success:
        return
    try:
        data = resp.json()
        if isinstance(data, dict) and isinstance(data.get("error"), dict):
            detail = str(data["error"].get("message") or data["error"])
        else:
            detail = str(data)
    except (ValueError, UnicodeDecodeError):
        detail = resp.text.strip()
    msg = f"{provider} API HTTP {resp.status_code}: {detail[:300]}"
    raise httpx.HTTPStatusError(msg, request=resp.request, response=resp)


class ModelAdapter(ABC):
    provider: str
    is_dry_run: bool = False

    def __init__(self, model: str, timeout: float = 45.0) -> None:
        self.model = model
        self.timeout = timeout

    @abstractmethod
    async def predict(self, task: TaskRecord, prompt: str, image_bytes: bytes) -> dict[str, Any]:
        """Return raw_response, input_tokens, and output_tokens."""


class AnthropicAdapter(ModelAdapter):
    provider = "anthropic"

    def __init__(self, model: str, timeout: float = 45.0) -> None:
        super().__init__(model, timeout)
        self.api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not self.api_key:
            raise OSError("ANTHROPIC_API_KEY environment variable is required for Anthropic models.")

    async def predict(self, task: TaskRecord, prompt: str, image_bytes: bytes) -> dict[str, Any]:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        payload = {
            "model": self.model,
            "max_tokens": 256,
            "temperature": 0.0,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}},
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        }
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post("https://api.anthropic.com/v1/messages", json=payload, headers=headers)
            _raise_for_api_error(resp, "Anthropic")
            data = resp.json()
        raw = "".join(block.get("text", "") for block in data.get("content", []) if block.get("type") == "text")
        usage = data.get("usage", {})
        return {
            "raw_response": raw,
            "input_tokens": int(usage.get("input_tokens", 0)),
            "output_tokens": int(usage.get("output_tokens", 0)),
        }


class OpenAIAdapter(ModelAdapter):
    provider = "openai"

    def __init__(self, model: str, timeout: float = 45.0) -> None:
        super().__init__(model, timeout)
        self.api_key = os.environ.get("OPENAI_API_KEY", "")
        if not self.api_key:
            raise OSError("OPENAI_API_KEY environment variable is required for OpenAI models.")

    async def predict(self, task: TaskRecord, prompt: str, image_bytes: bytes) -> dict[str, Any]:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        payload = {
            "model": self.model,
            "temperature": 0.0,
            "max_tokens": 256,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                    ],
                }
            ],
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
            _raise_for_api_error(resp, "OpenAI")
            data = resp.json()
        raw = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        return {
            "raw_response": raw,
            "input_tokens": int(usage.get("prompt_tokens", 0)),
            "output_tokens": int(usage.get("completion_tokens", 0)),
        }


class GoogleAdapter(ModelAdapter):
    provider = "google"

    def __init__(self, model: str, timeout: float = 45.0) -> None:
        super().__init__(model, timeout)
        self.api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
        if not self.api_key:
            raise OSError("GEMINI_API_KEY or GOOGLE_API_KEY environment variable is required for Google models.")

    async def predict(self, task: TaskRecord, prompt: str, image_bytes: bytes) -> dict[str, Any]:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": "image/png", "data": b64}},
                    ]
                }
            ],
            "generationConfig": {"temperature": 0.0, "maxOutputTokens": 256, "responseMimeType": "application/json"},
        }
        headers = {"x-goog-api-key": self.api_key, "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post(url, headers=headers, json=payload)
            _raise_for_api_error(resp, "Google")
            data = resp.json()
        candidates = data.get("candidates", [])
        parts = candidates[0]["content"]["parts"] if candidates else []
        raw = "".join(p.get("text", "") for p in parts)
        usage = data.get("usageMetadata", {})
        return {
            "raw_response": raw,
            "input_tokens": int(usage.get("promptTokenCount", 0)),
            "output_tokens": int(usage.get("candidatesTokenCount", 0)),
        }


class DryRunMockAdapter(ModelAdapter):
    """Deterministic offline baseline simulating VLM sensitivity to visual traps."""

    provider = "dry-run"
    is_dry_run = True

    PROFILES: ClassVar[dict[str, dict[str, float]]] = {
        "dry-run-strong": {"base_acc": 0.92, "trap_penalty": 0.09, "label_bonus": 0.05},
        "dry-run-mid": {"base_acc": 0.80, "trap_penalty": 0.14, "label_bonus": 0.06},
        "dry-run-weak": {"base_acc": 0.66, "trap_penalty": 0.17, "label_bonus": 0.06},
    }

    async def predict(self, task: TaskRecord, prompt: str, image_bytes: bytes) -> dict[str, Any]:
        h = int(hashlib.sha256(f"{self.model}:{task.id}".encode()).hexdigest()[:8], 16)
        rng = random.Random(h)
        prof = self.PROFILES.get(self.model, self.PROFILES["dry-run-mid"])
        p_ok = prof["base_acc"]
        k = task.knobs
        pen = prof["trap_penalty"]
        penalties = [
            (k.truncated_y_axis, 0.9),
            (k.log_scale, 1.15),
            (k.dual_axis, 1.1),
            (k.similar_palette, 1.0),
            (k.far_legend, 0.55),
            (not k.gridlines_on, 0.65),
            (k.noise_blur_jpeg, 0.95),
            (k.small_font, 0.5),
            (k.num_series >= 5, 0.85),
            (
                task.question_type in (QuestionType.STACKED_SEGMENT_VALUE, QuestionType.CROSSING_POINT, QuestionType.RANK_ORDER),
                0.7,
            ),
        ]
        for active, weight in penalties:
            if active:
                p_ok -= pen * weight
        if k.data_labels_on:
            p_ok += prof["label_bonus"]

        p_ok = max(0.18, min(0.96, p_ok))
        ans = task.answer if rng.random() < p_ok else self._corrupt_answer(task, rng)
        return {
            "raw_response": json.dumps({"answer": ans}),
            "input_tokens": rng.randint(850, 1200),
            "output_tokens": rng.randint(12, 28),
        }

    def _corrupt_answer(self, task: TaskRecord, rng: random.Random) -> Any:
        if task.answer_type == AnswerType.NUMERIC:
            val = float(task.answer)
            if task.question_type == QuestionType.STACKED_SEGMENT_VALUE:
                return round(val * rng.uniform(1.45, 2.3), 1)
            if task.question_type == QuestionType.COUNT_ABOVE_THRESHOLD:
                return max(0, int(val) + rng.choice([-1, 1]))
            factor = rng.choice([rng.uniform(0.72, 0.88), rng.uniform(1.12, 1.38)])
            return round(val * factor, 2)
        if task.answer_type == AnswerType.RANK_LIST:
            items = list(task.answer) if isinstance(task.answer, list) else []
            if len(items) >= 2:
                i = rng.randrange(len(items) - 1)
                items[i], items[i + 1] = items[i + 1], items[i]
            return items
        pool = [c for c in task.target_categories if c != task.answer]
        if not pool and task.question_type == QuestionType.TREND_DIRECTION:
            pool = [w for w in ("increasing", "decreasing", "volatile", "positive", "negative", "weak") if w != task.answer]
        return rng.choice(pool or ["Other"])


def create_adapter(model_name: str, cfg: ChartTrapConfig, dry_run: bool = False) -> ModelAdapter:
    timeout = cfg.eval.timeout_seconds
    if dry_run or model_name.startswith("dry-run"):
        return DryRunMockAdapter(model_name, timeout=timeout)
    low = model_name.lower()
    if low.startswith(("claude", "anthropic/")):
        return AnthropicAdapter(model_name.split("/", 1)[-1], timeout=timeout)
    if low.startswith(("gpt", "o1", "o3", "openai/")):
        return OpenAIAdapter(model_name.split("/", 1)[-1], timeout=timeout)
    if low.startswith(("gemini", "google/")):
        return GoogleAdapter(model_name.split("/", 1)[-1], timeout=timeout)
    raise ValueError(f"Unknown model provider for '{model_name}'. Prefix with anthropic/, openai/, google/, or use dry-run-*.")
