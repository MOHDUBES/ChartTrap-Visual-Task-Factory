from __future__ import annotations

import random

from .config import ChartTrapConfig
from .qa_builders import (
    build_crossing_qa,
    build_diff_or_ratio_or_pct_qa,
    build_extrema_qa,
    build_stacked_segment_qa,
    build_value_read_qa,
)
from .qa_builders_extra import (
    build_scatter_qa,
    build_trend_rank_or_count_qa,
    find_crossing,
)
from .schemas import ChartDataset, ChartType, QACandidate, QuestionType

SUPPORTED_QUESTIONS: dict[ChartType, list[QuestionType]] = {
    ChartType.BAR: [
        QuestionType.VALUE_READ,
        QuestionType.ARGMAX,
        QuestionType.ARGMIN,
        QuestionType.DIFFERENCE,
        QuestionType.RATIO,
        QuestionType.PERCENT_CHANGE,
        QuestionType.RANK_ORDER,
        QuestionType.COUNT_ABOVE_THRESHOLD,
    ],
    ChartType.GROUPED_BAR: [
        QuestionType.VALUE_READ,
        QuestionType.ARGMAX,
        QuestionType.ARGMIN,
        QuestionType.DIFFERENCE,
        QuestionType.RATIO,
        QuestionType.RANK_ORDER,
        QuestionType.COUNT_ABOVE_THRESHOLD,
    ],
    ChartType.STACKED_BAR: [
        QuestionType.STACKED_SEGMENT_VALUE,
        QuestionType.VALUE_READ,
        QuestionType.ARGMAX,
        QuestionType.DIFFERENCE,
        QuestionType.COUNT_ABOVE_THRESHOLD,
    ],
    ChartType.LINE: [
        QuestionType.VALUE_READ,
        QuestionType.ARGMAX,
        QuestionType.ARGMIN,
        QuestionType.DIFFERENCE,
        QuestionType.PERCENT_CHANGE,
        QuestionType.TREND_DIRECTION,
        QuestionType.COUNT_ABOVE_THRESHOLD,
    ],
    ChartType.MULTI_LINE: [
        QuestionType.VALUE_READ,
        QuestionType.ARGMAX,
        QuestionType.ARGMIN,
        QuestionType.DIFFERENCE,
        QuestionType.RATIO,
        QuestionType.PERCENT_CHANGE,
        QuestionType.TREND_DIRECTION,
        QuestionType.CROSSING_POINT,
        QuestionType.RANK_ORDER,
        QuestionType.COUNT_ABOVE_THRESHOLD,
    ],
    ChartType.DUAL_AXIS: [
        QuestionType.VALUE_READ,
        QuestionType.ARGMAX,
        QuestionType.ARGMIN,
        QuestionType.DIFFERENCE,
        QuestionType.PERCENT_CHANGE,
        QuestionType.TREND_DIRECTION,
    ],
    ChartType.PIE_DONUT: [
        QuestionType.VALUE_READ,
        QuestionType.ARGMAX,
        QuestionType.ARGMIN,
        QuestionType.DIFFERENCE,
        QuestionType.RATIO,
        QuestionType.RANK_ORDER,
        QuestionType.COUNT_ABOVE_THRESHOLD,
    ],
    ChartType.SCATTER: [
        QuestionType.ARGMAX,
        QuestionType.ARGMIN,
        QuestionType.COUNT_ABOVE_THRESHOLD,
        QuestionType.TREND_DIRECTION,
    ],
}


def _has_any_crossing(dataset: ChartDataset) -> bool:
    for i in range(len(dataset.series)):
        for j in range(len(dataset.series)):
            if i != j and find_crossing(dataset.series[i].values, dataset.series[j].values, dataset.categories):
                return True
    return False


def generate_qa_candidate(
    dataset: ChartDataset,
    cfg: ChartTrapConfig,
    seed: int,
    preferred_qtype: QuestionType | None = None,
) -> QACandidate:
    rng = random.Random(seed + 77)
    ct = dataset.chart_type
    allowed = list(SUPPORTED_QUESTIONS[ct])

    if QuestionType.CROSSING_POINT in allowed and len(dataset.series) >= 2 and not _has_any_crossing(dataset):
        allowed = [q for q in allowed if q != QuestionType.CROSSING_POINT]

    qtype = preferred_qtype if (preferred_qtype is not None and preferred_qtype in allowed) else rng.choice(allowed)
    rel_tol = cfg.checks.numeric_tolerance_rel
    abs_floor = cfg.checks.numeric_tolerance_abs_floor

    if ct == ChartType.SCATTER:
        return build_scatter_qa(dataset, qtype, rng)
    if qtype == QuestionType.CROSSING_POINT:
        return build_crossing_qa(dataset, rng)
    if qtype == QuestionType.STACKED_SEGMENT_VALUE:
        return build_stacked_segment_qa(dataset, rng, rel_tol, abs_floor)
    if qtype == QuestionType.VALUE_READ:
        return build_value_read_qa(dataset, rng, rel_tol, abs_floor)
    if qtype in (QuestionType.ARGMAX, QuestionType.ARGMIN):
        return build_extrema_qa(dataset, qtype, rng)
    if qtype in (QuestionType.DIFFERENCE, QuestionType.RATIO, QuestionType.PERCENT_CHANGE):
        return build_diff_or_ratio_or_pct_qa(dataset, qtype, rng, rel_tol, abs_floor)
    return build_trend_rank_or_count_qa(dataset, qtype, rng)
