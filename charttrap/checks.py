from __future__ import annotations

import csv
import math
import random
from pathlib import Path

from .checks_filters import ambiguity_filter, sufficiency_check
from .checks_pixel import pixel_verify_chart
from .checks_rederive import rederive_answer_from_spec
from .config import ChartTrapConfig
from .schemas import (
    AnswerType,
    ChartDataset,
    QACandidate,
    RenderSpec,
    TaskRecord,
    VerificationRecord,
)

__all__ = [
    "ambiguity_filter",
    "answers_match",
    "export_spot_check_csv",
    "pixel_verify_chart",
    "rederive_answer_from_spec",
    "sufficiency_check",
    "validate_task",
]


def answers_match(
    predicted: float | str | list[str] | None,
    gold: float | str | list[str],
    answer_type: AnswerType,
    rel_tol: float,
    abs_floor: float,
) -> bool:
    if predicted is None:
        return False
    if answer_type == AnswerType.NUMERIC:
        try:
            p, g = float(predicted), float(gold)
        except (TypeError, ValueError):
            return False
        if math.isnan(p) or math.isinf(p):
            return False
        return abs(p - g) <= max(abs(g) * rel_tol, abs_floor)
    if answer_type == AnswerType.STRING:
        return str(predicted).strip().lower() == str(gold).strip().lower()
    if answer_type == AnswerType.RANK_LIST:
        if not isinstance(predicted, list) or not isinstance(gold, list):
            return False
        return [str(x).strip().lower() for x in predicted] == [str(x).strip().lower() for x in gold]
    return False


def validate_task(
    dataset: ChartDataset,
    spec: RenderSpec,
    qa: QACandidate,
    cfg: ChartTrapConfig,
) -> VerificationRecord:
    suff_ok, suff_reasons = sufficiency_check(dataset, spec, qa, cfg)
    amb_ok, amb_reasons = ambiguity_filter(dataset, spec, qa, cfg)

    rederived = rederive_answer_from_spec(spec, qa)
    rederive_ok = answers_match(rederived, qa.answer, qa.answer_type, qa.tolerance, qa.tolerance_abs_floor)
    pix_app, pix_ok, pix_err, pix_details = pixel_verify_chart(spec, cfg)

    return VerificationRecord(
        sufficiency_passed=suff_ok,
        sufficiency_reasons=suff_reasons,
        ambiguity_passed=amb_ok,
        ambiguity_reasons=amb_reasons,
        spec_rederivation_passed=rederive_ok,
        spec_rederivation_value=rederived,
        pixel_check_applicable=pix_app,
        pixel_check_passed=pix_ok,
        pixel_check_measured_error_rel=pix_err,
        pixel_check_details=pix_details,
    )


def export_spot_check_csv(
    tasks: list[TaskRecord],
    csv_path: str | Path,
    sample_size: int = 50,
    seed: int = 42,
) -> Path:
    out_path = Path(csv_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    chosen = random.Random(seed).sample(tasks, min(sample_size, len(tasks)))
    headers = [
        "id",
        "image_path",
        "chart_type",
        "question_type",
        "difficulty_tier",
        "active_traps",
        "question",
        "gold_answer",
        "answer_type",
        "tolerance",
        "human_verified_ok",
        "human_answer",
        "visual_trap_note",
        "reviewer_notes",
    ]
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for t in chosen:
            writer.writerow(
                [
                    t.id,
                    t.image_path,
                    t.chart_type.value,
                    t.question_type.value,
                    t.knobs.difficulty_tier,
                    "|".join(t.knobs.active_trap_names()),
                    t.question,
                    t.answer_display,
                    t.answer_type.value,
                    t.tolerance,
                    "",
                    "",
                    t.visual_trap_note,
                    "",
                ]
            )
    return out_path
