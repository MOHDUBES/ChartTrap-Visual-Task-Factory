from __future__ import annotations

import json
import random
import shutil
from collections import Counter
from pathlib import Path
from typing import Any

from .checks import (
    answers_match,
    export_spot_check_csv,
    pixel_verify_chart,
    rederive_answer_from_spec,
    validate_task,
)
from .config import ChartTrapConfig
from .data_gen import generate_dataset, sample_knobs
from .eval import evaluate_tasks
from .qa_gen import SUPPORTED_QUESTIONS, generate_qa_candidate
from .render import render_chart
from .schemas import (
    ChartType,
    EvalPrediction,
    QACandidate,
    QuestionType,
    RenderSpec,
    TaskRecord,
)

TRAP_DESCRIPTIONS = {
    "truncated_y_axis": "truncated non-zero y-axis exaggerating visual differences",
    "log_scale": "logarithmic y-axis compressing large values",
    "dual_axis": "dual left/right y-axes requiring series-to-axis matching",
    "rotated_labels": "40-degree rotated x-axis labels",
    "similar_palette": "perceptually similar color shades across series",
    "far_legend": "legend positioned outside the main plot area",
    "no_gridlines": "missing horizontal gridlines",
    "no_data_labels": "no numeric data labels on marks",
    "noise_blur_jpeg": "Gaussian blur, noise, and JPEG compression artifacts",
    "small_font": "compact 7.5pt axis and tick typography",
}


def _describe_traps(knobs) -> str:
    traps = knobs.active_trap_names()
    if not traps:
        return "Clean baseline chart with full gridlines and clear distinct colors."
    desc = [
        f"dense {knobs.num_series}-series chart" if t == "many_series" else TRAP_DESCRIPTIONS.get(t, t)
        for t in traps
    ]
    return "Active visual traps: " + "; ".join(desc) + "."


def _bucket_reason(reason: str) -> str:
    if reason.startswith("Pixel verification failed:"):
        return "Pixel verification: element detection miss" if "Failed to detect" in reason else "Pixel verification: calibration error > tolerance"
    if "too close to threshold" in reason:
        return "Value too close to threshold"
    if reason.startswith("Rank order near-tie"):
        return "Rank order near-tie"
    return reason.split("(")[0].strip()


def cmd_generate(
    n: int,
    seed: int,
    cfg: ChartTrapConfig,
    samples_dir: Path,
    output_dir: Path,
) -> tuple[list[TaskRecord], dict[str, Any]]:
    samples_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    for old_f in samples_dir.glob("ct_*"):
        old_f.unlink()

    chart_types = [ChartType(ct) for ct in cfg.chart_types]
    rng = random.Random(seed)
    max_attempts = max(n + 20, int(n * cfg.oversample_factor) + 30)

    accepted: list[TaskRecord] = []
    rejection_reasons: Counter[str] = Counter()
    rejection_logs: list[dict[str, Any]] = []
    attempted = 0
    cand_idx = 0
    accepted_counts: dict[ChartType, int] = {ct: 0 for ct in chart_types}
    q_counters: dict[ChartType, int] = {ct: 0 for ct in chart_types}

    while len(accepted) < n and attempted < max_attempts:
        attempted += 1
        cand_idx += 1
        ct = min(chart_types, key=lambda c: (accepted_counts[c], c.value))
        cand_seed = seed * 10000 + cand_idx
        supported_qs = SUPPORTED_QUESTIONS[ct]
        preferred_q = supported_qs[q_counters[ct] % len(supported_qs)]
        if ct == ChartType.MULTI_LINE and q_counters[ct] % 4 == 0:
            preferred_q = QuestionType.CROSSING_POINT
        elif ct == ChartType.STACKED_BAR and q_counters[ct] % 3 == 0:
            preferred_q = QuestionType.STACKED_SEGMENT_VALUE
        q_counters[ct] += 1

        knobs = sample_knobs(rng, ct, cfg)
        temp_id = f"cand_{cand_idx:05d}"
        dataset = generate_dataset(temp_id, cand_seed, ct, knobs)
        qa = generate_qa_candidate(dataset, cfg, cand_seed, preferred_qtype=preferred_q)

        tmp_img = output_dir / "_tmp" / f"{temp_id}.png"
        tmp_spec = output_dir / "_tmp" / f"{temp_id}.render_spec.json"
        spec = render_chart(dataset, knobs, tmp_img, tmp_spec, cfg)
        ver = validate_task(dataset, spec, qa, cfg)

        ok = (
            ver.sufficiency_passed
            and ver.ambiguity_passed
            and ver.spec_rederivation_passed
            and (ver.pixel_check_passed is not False)
        )
        if not ok:
            reasons = (
                ver.sufficiency_reasons
                + ver.ambiguity_reasons
                + ([] if ver.spec_rederivation_passed else ["Spec re-derivation mismatch"])
                + ([] if ver.pixel_check_passed is not False else [f"Pixel verification failed: {ver.pixel_check_details}"])
            )
            for r in reasons:
                rejection_reasons[_bucket_reason(r)] += 1
            rejection_logs.append({"candidate": temp_id, "chart_type": ct.value, "question_type": qa.question_type.value, "reasons": reasons})
            tmp_img.unlink(missing_ok=True)
            tmp_spec.unlink(missing_ok=True)
            continue

        task_id = f"ct_{len(accepted) + 1:04d}"
        final_img = samples_dir / f"{task_id}.png"
        final_spec = samples_dir / f"{task_id}.render_spec.json"
        final_task_json = samples_dir / f"{task_id}.json"

        shutil.move(str(tmp_img), str(final_img))
        spec.task_id = task_id
        spec.image_path = str(final_img).replace("\\", "/")
        final_spec.write_text(spec.model_dump_json(indent=2), encoding="utf-8")
        tmp_spec.unlink(missing_ok=True)

        task = TaskRecord(
            id=task_id, seed=cand_seed, domain=dataset.domain, chart_type=ct,
            image_path=str(final_img).replace("\\", "/"), render_spec_path=str(final_spec).replace("\\", "/"),
            question_type=qa.question_type, question=qa.question, answer=qa.answer,
            answer_display=qa.answer_display, answer_type=qa.answer_type, tolerance=qa.tolerance,
            tolerance_abs_floor=qa.tolerance_abs_floor, target_series=qa.target_series,
            target_categories=qa.target_categories, metadata=qa.metadata, knobs=knobs,
            verification=ver, visual_trap_note=_describe_traps(knobs),
        )
        final_task_json.write_text(task.model_dump_json(indent=2), encoding="utf-8")
        accepted.append(task)
        accepted_counts[ct] += 1

    tmp_dir = output_dir / "_tmp"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir, ignore_errors=True)

    (samples_dir / "manifest.json").write_text(json.dumps([t.model_dump() for t in accepted], indent=2), encoding="utf-8")
    spot_csv = export_spot_check_csv(accepted, output_dir / "spot_check_50.csv", sample_size=cfg.checks.spot_check_sample_size, seed=seed)

    stats = {
        "seed": seed,
        "target_n": n,
        "attempted": attempted,
        "accepted": len(accepted),
        "rejected": attempted - len(accepted),
        "pass_rate_pct": round((len(accepted) / max(1, attempted)) * 100.0, 2),
        "rejection_reasons": dict(rejection_reasons),
        "spot_check_csv": str(spot_csv).replace("\\", "/"),
        "pixel_checked_count": sum(1 for t in accepted if t.verification.pixel_check_applicable),
        "pixel_passed_count": sum(1 for t in accepted if t.verification.pixel_check_passed),
    }
    (output_dir / "validation_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    (output_dir / "rejection_log.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rejection_logs) + ("\n" if rejection_logs else ""),
        encoding="utf-8",
    )
    return accepted, stats


def load_tasks(samples_dir: Path) -> list[TaskRecord]:
    manifest = samples_dir / "manifest.json"
    if manifest.exists():
        return [TaskRecord.model_validate(item) for item in json.loads(manifest.read_text(encoding="utf-8"))]
    return [
        TaskRecord.model_validate_json(p.read_text(encoding="utf-8"))
        for p in sorted(samples_dir.glob("ct_*.json"))
        if not p.name.endswith(".render_spec.json")
    ]


def cmd_validate(cfg: ChartTrapConfig, samples_dir: Path, output_dir: Path) -> dict[str, Any]:
    tasks = load_tasks(samples_dir)
    if not tasks:
        raise FileNotFoundError(f"No tasks found in {samples_dir}. Run `generate` first.")

    rederive_ok = pixel_app = pixel_ok = 0
    failures: list[dict[str, Any]] = []
    for t in tasks:
        spec = RenderSpec.model_validate_json(Path(t.render_spec_path).read_text(encoding="utf-8"))
        qa = QACandidate(
            question_type=t.question_type,
            question=t.question,
            answer=t.answer,
            answer_display=t.answer_display,
            answer_type=t.answer_type,
            tolerance=t.tolerance,
            tolerance_abs_floor=t.tolerance_abs_floor,
            target_series=t.target_series,
            target_categories=t.target_categories,
            metadata=t.metadata,
        )
        rederived = rederive_answer_from_spec(spec, qa)
        r_ok = answers_match(rederived, t.answer, t.answer_type, t.tolerance, t.tolerance_abs_floor)
        if r_ok:
            rederive_ok += 1
        p_app, p_ok, _p_err, p_det = pixel_verify_chart(spec, cfg)
        if p_app:
            pixel_app += 1
            if p_ok:
                pixel_ok += 1
        if not r_ok or (p_app and not p_ok):
            failures.append({"id": t.id, "rederive_ok": r_ok, "pixel_ok": p_ok, "pixel_details": p_det})

    spot_csv = export_spot_check_csv(tasks, output_dir / "spot_check_50.csv", sample_size=cfg.checks.spot_check_sample_size, seed=cfg.seed)
    stats_path = output_dir / "validation_stats.json"
    prev_stats = json.loads(stats_path.read_text(encoding="utf-8")) if stats_path.exists() else {}
    summary = {
        **prev_stats,
        "validated_tasks": len(tasks),
        "spec_rederivation_passed": rederive_ok,
        "pixel_checked_count": pixel_app,
        "pixel_passed_count": pixel_ok,
        "validation_failures": failures,
        "spot_check_csv": str(spot_csv).replace("\\", "/"),
    }
    stats_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def cmd_eval(
    tasks: list[TaskRecord],
    models: list[str],
    cfg: ChartTrapConfig,
    output_dir: Path,
    dry_run: bool,
    limit: int | None = None,
    concurrency: int | None = None,
    append: bool = False,
) -> list[EvalPrediction]:
    if concurrency is not None and concurrency > 0:
        cfg = cfg.model_copy(update={"eval": cfg.eval.model_copy(update={"max_concurrency": concurrency})})
    target_tasks = tasks[:limit] if (limit is not None and limit > 0) else tasks
    preds = evaluate_tasks(target_tasks, models, cfg, dry_run=dry_run, use_cache=True)

    valid_preds: list[EvalPrediction] = []
    for m in models:
        m_preds = [p for p in preds if p.model == m]
        err_preds = [p for p in m_preds if str(p.raw_response).startswith("ERROR:")]
        if m_preds and len(err_preds) == len(m_preds):
            print(f"[ERROR] All {len(m_preds)} requests for '{m}' failed. First error: {err_preds[0].raw_response}")
            print(f"Skipping saving failed '{m}' rows so existing results remain intact.")
        else:
            valid_preds.extend(m_preds)

    pred_path = output_dir / "predictions.json"
    if append and pred_path.exists():
        existing = [EvalPrediction.model_validate(p) for p in json.loads(pred_path.read_text(encoding="utf-8"))]
        new_keys = {(p.model, p.task_id) for p in valid_preds}
        valid_preds = [p for p in existing if (p.model, p.task_id) not in new_keys] + valid_preds
    if valid_preds or not append:
        pred_path.write_text(json.dumps([p.model_dump() for p in valid_preds], indent=2), encoding="utf-8")
    return valid_preds


def sync_web_assets(
    samples_dir: Path,
    output_dir: Path,
    web_public_dir: Path = Path("web/public"),
) -> None:
    if not web_public_dir.parent.exists():
        return
    web_public_dir.mkdir(parents=True, exist_ok=True)
    results_src = output_dir / "results.json"
    if results_src.exists():
        shutil.copy2(results_src, web_public_dir / "results.json")

    web_samples = web_public_dir / "samples"
    web_samples.mkdir(parents=True, exist_ok=True)
    for png in samples_dir.glob("*.png"):
        shutil.copy2(png, web_samples / png.name)
