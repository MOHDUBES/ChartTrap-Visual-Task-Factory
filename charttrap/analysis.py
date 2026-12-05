from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

from .analysis_report import generate_figures, write_markdown_report
from .schemas import EvalPrediction, TaskRecord


def wilson_ci(k: int, n: int, z: float = 1.95996) -> tuple[float, float, float]:
    """Return (accuracy, ci_low, ci_high) using a 95% Wilson score interval."""
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return round(p, 4), round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)


def _group_stats(
    preds: list[EvalPrediction],
    task_map: dict[str, TaskRecord],
    key_fn,
) -> dict[str, dict[str, Any]]:
    buckets: dict[str, list[EvalPrediction]] = defaultdict(list)
    for p in preds:
        k = key_fn(task_map[p.task_id])
        if k is not None:
            buckets[k].append(p)
    out: dict[str, dict[str, Any]] = {}
    for k, items in sorted(buckets.items()):
        n = len(items)
        hits = sum(1 for it in items if it.is_correct)
        acc, lo, hi = wilson_ci(hits, n)
        out[k] = {"n": n, "correct": hits, "accuracy": acc, "ci_low": lo, "ci_high": hi}
    return out


KNOB_EXTRACTORS: list[tuple[str, Any]] = [
    ("truncated_y_axis", lambda t: t.knobs.truncated_y_axis),
    ("log_scale", lambda t: t.knobs.log_scale),
    ("dual_axis", lambda t: t.knobs.dual_axis),
    ("rotated_labels", lambda t: t.knobs.rotated_labels),
    ("similar_palette", lambda t: t.knobs.similar_palette),
    ("far_legend", lambda t: t.knobs.far_legend),
    ("no_gridlines", lambda t: not t.knobs.gridlines_on),
    ("no_data_labels", lambda t: not t.knobs.data_labels_on),
    ("noise_blur_jpeg", lambda t: t.knobs.noise_blur_jpeg),
    ("small_font", lambda t: t.knobs.small_font),
    ("many_series", lambda t: t.knobs.num_series >= 5),
]


def _serialize_model_preds(tp: dict[str, EvalPrediction], models: list[str]) -> dict[str, Any]:
    return {
        m: {
            "answer": str(tp[m].parsed_answer) if tp[m].parsed_answer is not None else tp[m].raw_response,
            "is_correct": tp[m].is_correct,
        }
        for m in models
        if m in tp
    }


def run_analysis(
    tasks: list[TaskRecord],
    predictions: list[EvalPrediction],
    validation_stats: dict[str, Any],
    output_dir: str | Path = "outputs",
) -> dict[str, Any]:
    out_dir = Path(output_dir)
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    task_map = {t.id: t for t in tasks}
    models = sorted({p.model for p in predictions})
    is_dry_run = any(p.is_dry_run for p in predictions)

    preds_by_model: dict[str, list[EvalPrediction]] = defaultdict(list)
    preds_by_task: dict[str, dict[str, EvalPrediction]] = defaultdict(dict)
    for p in predictions:
        preds_by_model[p.model].append(p)
        preds_by_task[p.task_id][p.model] = p

    leaderboard: list[dict[str, Any]] = []
    by_chart_type: dict[str, dict[str, Any]] = {}
    by_question_type: dict[str, dict[str, Any]] = {}
    by_knob: dict[str, dict[str, Any]] = {}
    by_tier: dict[str, dict[str, Any]] = {}

    for m in models:
        mp = preds_by_model[m]
        n = len(mp)
        hits = sum(1 for p in mp if p.is_correct)
        acc, lo, hi = wilson_ci(hits, n)
        leaderboard.append(
            {
                "model": m,
                "provider": mp[0].provider if mp else "unknown",
                "is_dry_run": mp[0].is_dry_run if mp else False,
                "n": n,
                "correct": hits,
                "accuracy": acc,
                "ci_low": lo,
                "ci_high": hi,
                "avg_latency_ms": round(sum(p.latency_ms for p in mp) / max(1, n), 1),
                "total_tokens": sum(p.input_tokens + p.output_tokens for p in mp),
                "cost_usd": round(sum(p.cost_usd for p in mp), 4),
            }
        )
        by_chart_type[m] = _group_stats(mp, task_map, lambda t: t.chart_type.value)
        by_question_type[m] = _group_stats(mp, task_map, lambda t: t.question_type.value)
        by_tier[m] = _group_stats(mp, task_map, lambda t: t.knobs.difficulty_tier)

        knob_stats: dict[str, Any] = {}
        for kname, pred_fn in KNOB_EXTRACTORS:
            on_items = [p for p in mp if pred_fn(task_map[p.task_id])]
            off_items = [p for p in mp if not pred_fn(task_map[p.task_id])]
            on_acc, on_lo, on_hi = wilson_ci(sum(1 for p in on_items if p.is_correct), len(on_items))
            off_acc, _off_lo, _off_hi = wilson_ci(sum(1 for p in off_items if p.is_correct), len(off_items))
            knob_stats[kname] = {
                "on_n": len(on_items),
                "on_accuracy": on_acc,
                "on_ci_low": on_lo,
                "on_ci_high": on_hi,
                "off_n": len(off_items),
                "off_accuracy": off_acc,
                "delta": round(on_acc - off_acc, 4),
            }
        by_knob[m] = knob_stats

    leaderboard.sort(key=lambda r: r["accuracy"], reverse=True)

    scored_tasks = sorted(
        (
            (misses, t.knobs.difficulty_score, t)
            for t in tasks
            if (misses := sum(1 for p in preds_by_task.get(t.id, {}).values() if not p.is_correct)) > 0
        ),
        key=lambda x: (x[0], x[1]),
        reverse=True,
    )

    failure_gallery = [
        {
            "id": t.id,
            "image_path": t.image_path,
            "chart_type": t.chart_type.value,
            "question_type": t.question_type.value,
            "question": t.question,
            "gold_answer": t.answer_display,
            "difficulty_tier": t.knobs.difficulty_tier,
            "active_traps": t.knobs.active_trap_names(),
            "visual_trap_note": t.visual_trap_note,
            "miss_count": misses,
            "model_predictions": _serialize_model_preds(preds_by_task.get(t.id, {}), models),
        }
        for misses, _, t in scored_tasks[:24]
    ]

    tasks_with_preds = [
        {
            "id": t.id,
            "image_path": t.image_path,
            "domain": t.domain,
            "chart_type": t.chart_type.value,
            "question_type": t.question_type.value,
            "question": t.question,
            "answer": t.answer,
            "answer_display": t.answer_display,
            "answer_type": t.answer_type.value,
            "tolerance": t.tolerance,
            "knobs": t.knobs.model_dump(),
            "active_traps": t.knobs.active_trap_names(),
            "visual_trap_note": t.visual_trap_note,
            "verification": t.verification.model_dump(),
            "model_predictions": _serialize_model_preds(preds_by_task.get(t.id, {}), models),
        }
        for t in tasks
    ]

    results: dict[str, Any] = {
        "meta": {
            "total_tasks": len(tasks),
            "models": models,
            "is_dry_run": is_dry_run,
            "chart_types": sorted({t.chart_type.value for t in tasks}),
            "question_types": sorted({t.question_type.value for t in tasks}),
        },
        "validation": validation_stats,
        "leaderboard": leaderboard,
        "by_chart_type": by_chart_type,
        "by_question_type": by_question_type,
        "by_knob": by_knob,
        "by_tier": by_tier,
        "failure_gallery": failure_gallery,
        "tasks": tasks_with_preds,
    }

    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    generate_figures(results, fig_dir, [k for k, _ in KNOB_EXTRACTORS])
    write_markdown_report(results, out_dir / "report.md")
    return results
