from __future__ import annotations

import math
import random

from .schemas import AnswerType, ChartDataset, QACandidate, QuestionType


def find_crossing(vals_a: list[float], vals_b: list[float], categories: list[str]) -> tuple[int, str] | None:
    """Return index & category where series A overtakes series B cleanly once."""
    crossings = [
        (i, categories[i])
        for i in range(1, len(categories))
        if vals_a[i - 1] < vals_b[i - 1] and vals_a[i] > vals_b[i]
    ]
    return crossings[0] if len(crossings) == 1 else None


def compute_trend(vals: list[float]) -> str:
    diffs = [vals[i] - vals[i - 1] for i in range(1, len(vals))]
    pos = sum(1 for d in diffs if d > 0)
    neg = sum(1 for d in diffs if d < 0)
    net = vals[-1] - vals[0]
    span = max(vals) - min(vals)
    if span == 0:
        return "flat"
    if net > 0.15 * span and pos >= len(diffs) - 1:
        return "increasing"
    if net < -0.15 * span and neg >= len(diffs) - 1:
        return "decreasing"
    return "volatile"


def compute_pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=False))
    den_x = math.sqrt(sum((x - mx) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (den_x * den_y) if den_x > 0 and den_y > 0 else 0.0


def build_trend_rank_or_count_qa(dataset: ChartDataset, qtype: QuestionType, rng: random.Random) -> QACandidate:
    ct, cats, series = dataset.chart_type, dataset.categories, dataset.series

    if qtype == QuestionType.TREND_DIRECTION:
        si = rng.randrange(len(series))
        s = series[si]
        trend = compute_trend(s.values)
        target_desc = "" if len(series) == 1 else f" for '{s.name}'"
        return QACandidate(
            question_type=qtype,
            question=(
                f"In '{dataset.title}', what is the overall trend direction{target_desc} from '{cats[0]}' to '{cats[-1]}'? "
                f"Answer with exactly one of: increasing, decreasing, volatile."
            ),
            answer=trend,
            answer_display=trend,
            answer_type=AnswerType.STRING,
            tolerance=0.0,
            tolerance_abs_floor=0.0,
            target_series=[s.name],
            target_categories=[cats[0], cats[-1]],
            metadata={"series_idx": si, "axis": s.axis},
        )

    if qtype == QuestionType.RANK_ORDER:
        if len(series) >= 2 and ct.value in ("grouped_bar", "multi_line"):
            ci = rng.randrange(len(cats))
            ranked = [series[i].name for i in sorted(range(len(series)), key=lambda i: series[i].values[ci], reverse=True)]
            return QACandidate(
                question_type=qtype,
                question=f"In '{dataset.title}', rank the series in '{cats[ci]}' from highest to lowest. Answer as a comma-separated list of series names.",
                answer=ranked,
                answer_display=" > ".join(ranked),
                answer_type=AnswerType.RANK_LIST,
                tolerance=0.0,
                tolerance_abs_floor=0.0,
                target_series=ranked,
                target_categories=[cats[ci]],
                metadata={"mode": "rank_series", "cat_idx": ci},
            )
        s = series[0]
        ranked = [cats[i] for i in sorted(range(len(cats)), key=s.values.__getitem__, reverse=True)]
        return QACandidate(
            question_type=qtype,
            question=f"In '{dataset.title}', rank all {dataset.x_label.lower()}s by '{s.name}' from highest to lowest. Answer as a comma-separated list.",
            answer=ranked,
            answer_display=" > ".join(ranked),
            answer_type=AnswerType.RANK_LIST,
            tolerance=0.0,
            tolerance_abs_floor=0.0,
            target_series=[s.name],
            target_categories=ranked,
            metadata={"mode": "rank_categories", "series_idx": 0},
        )

    if ct.value == "stacked_bar":
        totals = [sum(s.values[i] for s in series) for i in range(len(cats))]
        threshold = round(sorted(totals)[len(totals) // 2], 0)
        count = sum(1 for v in totals if v > threshold)
        return QACandidate(
            question_type=qtype,
            question=f"In '{dataset.title}', how many {dataset.x_label.lower()}s have a total combined {dataset.y_label.lower()} strictly greater than {threshold}? Answer with an integer.",
            answer=float(count),
            answer_display=str(count),
            answer_type=AnswerType.NUMERIC,
            tolerance=0.0,
            tolerance_abs_floor=0.0,
            target_series=[s.name for s in series],
            target_categories=list(cats),
            metadata={"mode": "stacked_count", "threshold": threshold},
        )

    si = rng.randrange(len(series))
    s = series[si]
    sorted_v = sorted(s.values)
    raw_thresh = (sorted_v[len(sorted_v) // 2 - 1] + sorted_v[len(sorted_v) // 2]) / 2.0
    threshold = round(raw_thresh, 0) if raw_thresh > 15 else round(raw_thresh, 1)
    count = sum(1 for v in s.values if v > threshold)
    target_desc = "" if len(series) == 1 else f" in '{s.name}'"
    return QACandidate(
        question_type=qtype,
        question=f"In '{dataset.title}', how many data points{target_desc} are strictly greater than {threshold} {s.unit or dataset.unit}? Answer with an integer.",
        answer=float(count),
        answer_display=str(count),
        answer_type=AnswerType.NUMERIC,
        tolerance=0.0,
        tolerance_abs_floor=0.0,
        target_series=[s.name],
        target_categories=list(cats),
        metadata={"series_idx": si, "threshold": threshold},
    )


def build_scatter_qa(dataset: ChartDataset, qtype: QuestionType, rng: random.Random) -> QACandidate:
    series = dataset.series
    if qtype in (QuestionType.ARGMAX, QuestionType.ARGMIN):
        is_max = qtype == QuestionType.ARGMAX
        means = [sum(s.values) / len(s.values) for s in series]
        best_idx = max(range(len(series)), key=means.__getitem__) if is_max else min(range(len(series)), key=means.__getitem__)
        ans = series[best_idx].name
        return QACandidate(
            question_type=qtype,
            question=f"In the scatter plot '{dataset.title}', which series has the {'highest' if is_max else 'lowest'} average {dataset.y_label.lower()}? Answer with the exact series name.",
            answer=ans,
            answer_display=ans,
            answer_type=AnswerType.STRING,
            tolerance=0.0,
            tolerance_abs_floor=0.0,
            target_series=[s.name for s in series],
            target_categories=[],
            metadata={"mode": "scatter_mean_extrema", "extrema": "max" if is_max else "min"},
        )

    if qtype == QuestionType.TREND_DIRECTION:
        si = rng.randrange(len(series))
        s = series[si]
        r = compute_pearson(s.x_values or [], s.values)
        ans = "positive" if r >= 0.45 else ("negative" if r <= -0.45 else "weak")
        return QACandidate(
            question_type=qtype,
            question=f"In the scatter plot '{dataset.title}', what is the correlation direction for '{s.name}' between {dataset.x_label} and {dataset.y_label}? Answer with exactly one of: positive, negative, weak.",
            answer=ans,
            answer_display=ans,
            answer_type=AnswerType.STRING,
            tolerance=0.0,
            tolerance_abs_floor=0.0,
            target_series=[s.name],
            target_categories=[],
            metadata={"series_idx": si, "pearson_r": round(r, 3)},
        )

    si = rng.randrange(len(series))
    s = series[si]
    sorted_v = sorted(s.values)
    threshold = round((sorted_v[len(sorted_v) // 2 - 1] + sorted_v[len(sorted_v) // 2]) / 2.0, 0)
    count = sum(1 for v in s.values if v > threshold)
    return QACandidate(
        question_type=QuestionType.COUNT_ABOVE_THRESHOLD,
        question=f"In the scatter plot '{dataset.title}', how many points belonging to '{s.name}' have {dataset.y_label.lower()} strictly greater than {threshold} {dataset.unit}? Answer with an integer.",
        answer=float(count),
        answer_display=str(count),
        answer_type=AnswerType.NUMERIC,
        tolerance=0.0,
        tolerance_abs_floor=0.0,
        target_series=[s.name],
        target_categories=[],
        metadata={"series_idx": si, "threshold": threshold},
    )
