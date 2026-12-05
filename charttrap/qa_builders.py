from __future__ import annotations

import random

from .qa_builders_extra import find_crossing
from .schemas import AnswerType, ChartDataset, ChartType, QACandidate, QuestionType


def build_crossing_qa(dataset: ChartDataset, rng: random.Random) -> QACandidate:
    cats, series = dataset.categories, dataset.series
    pairs = []
    for i in range(len(series)):
        for j in range(len(series)):
            if i == j:
                continue
            hit = find_crossing(series[i].values, series[j].values, cats)
            if hit is not None:
                pairs.append((i, j, hit[0], hit[1]))
    si, sj, c_idx, c_cat = rng.choice(pairs)
    sa, sb = series[si], series[sj]
    return QACandidate(
        question_type=QuestionType.CROSSING_POINT,
        question=(
            f"In '{dataset.title}', in which {dataset.x_label.lower()} does '{sa.name}' overtake '{sb.name}'? "
            f"Answer with the exact {dataset.x_label.lower()} label."
        ),
        answer=c_cat,
        answer_display=c_cat,
        answer_type=AnswerType.STRING,
        tolerance=0.0,
        tolerance_abs_floor=0.0,
        target_series=[sa.name, sb.name],
        target_categories=[c_cat],
        metadata={"series_a_idx": si, "series_b_idx": sj, "cat_idx": c_idx},
    )


def build_stacked_segment_qa(dataset: ChartDataset, rng: random.Random, rel_tol: float, abs_floor: float) -> QACandidate:
    cats, series = dataset.categories, dataset.series
    # Prefer upper stacked segments to test cumulative subtraction rather than zero-baseline reading.
    si = rng.randint(1, len(series) - 1) if len(series) > 1 else 0
    ci = rng.randrange(len(cats))
    val = round(series[si].values[ci], 2)
    return QACandidate(
        question_type=QuestionType.STACKED_SEGMENT_VALUE,
        question=(
            f"In the stacked bar chart '{dataset.title}', what is the individual value "
            f"(segment height, not cumulative total) of '{series[si].name}' in '{cats[ci]}'? "
            f"Answer with a number ({dataset.unit})."
        ),
        answer=val,
        answer_display=f"{val}",
        answer_type=AnswerType.NUMERIC,
        tolerance=rel_tol,
        tolerance_abs_floor=abs_floor,
        target_series=[series[si].name],
        target_categories=[cats[ci]],
        metadata={"series_idx": si, "cat_idx": ci, "mode": "segment"},
    )


def build_value_read_qa(dataset: ChartDataset, rng: random.Random, rel_tol: float, abs_floor: float) -> QACandidate:
    ct, cats, series = dataset.chart_type, dataset.categories, dataset.series
    if ct == ChartType.STACKED_BAR:
        ci = rng.randrange(len(cats))
        total = round(sum(s.values[ci] for s in series), 2)
        return QACandidate(
            question_type=QuestionType.VALUE_READ,
            question=(
                f"In '{dataset.title}', what is the total combined {dataset.y_label.lower()} across all series "
                f"for '{cats[ci]}'? Answer with a number ({dataset.unit})."
            ),
            answer=total,
            answer_display=f"{total}",
            answer_type=AnswerType.NUMERIC,
            tolerance=rel_tol,
            tolerance_abs_floor=abs_floor,
            target_series=[s.name for s in series],
            target_categories=[cats[ci]],
            metadata={"cat_idx": ci, "mode": "stacked_total"},
        )

    si, ci = rng.randrange(len(series)), rng.randrange(len(cats))
    s = series[si]
    val = round(s.values[ci], 2)
    unit = s.unit or dataset.unit
    if ct == ChartType.PIE_DONUT:
        q = f"In '{dataset.title}', what percentage share does '{cats[ci]}' represent? Answer with a number (without the % sign)."
    elif len(series) == 1:
        q = f"In '{dataset.title}', what is the {dataset.y_label.lower()} for '{cats[ci]}'? Answer with a number ({unit})."
    else:
        axis_hint = f" (plotted on the {s.axis} y-axis)" if ct == ChartType.DUAL_AXIS else ""
        q = f"In '{dataset.title}', what is the value for '{s.name}' in '{cats[ci]}'{axis_hint}? Answer with a number ({unit})."
    return QACandidate(
        question_type=QuestionType.VALUE_READ,
        question=q,
        answer=val,
        answer_display=f"{val}",
        answer_type=AnswerType.NUMERIC,
        tolerance=rel_tol,
        tolerance_abs_floor=abs_floor,
        target_series=[s.name],
        target_categories=[cats[ci]],
        metadata={"series_idx": si, "cat_idx": ci, "axis": s.axis},
    )


def build_extrema_qa(dataset: ChartDataset, qtype: QuestionType, rng: random.Random) -> QACandidate:
    ct, cats, series = dataset.chart_type, dataset.categories, dataset.series
    is_max = qtype == QuestionType.ARGMAX
    word = "highest" if is_max else "lowest"
    if ct == ChartType.STACKED_BAR:
        totals = [sum(s.values[i] for s in series) for i in range(len(cats))]
        idx = max(range(len(cats)), key=totals.__getitem__) if is_max else min(range(len(cats)), key=totals.__getitem__)
        ans = cats[idx]
        return QACandidate(
            question_type=qtype,
            question=(
                f"In '{dataset.title}', which {dataset.x_label.lower()} has the {word} total combined "
                f"{dataset.y_label.lower()}? Answer with the exact label."
            ),
            answer=ans,
            answer_display=ans,
            answer_type=AnswerType.STRING,
            tolerance=0.0,
            tolerance_abs_floor=0.0,
            target_series=[s.name for s in series],
            target_categories=[ans],
            metadata={"mode": "stacked_total", "extrema": "max" if is_max else "min"},
        )

    si = rng.randrange(len(series))
    s = series[si]
    idx = max(range(len(cats)), key=s.values.__getitem__) if is_max else min(range(len(cats)), key=s.values.__getitem__)
    ans = cats[idx]
    q = (
        f"In '{dataset.title}', which {dataset.x_label.lower()} has the {word} value? Answer with the exact label."
        if len(series) == 1
        else f"In '{dataset.title}', for '{s.name}', which {dataset.x_label.lower()} has the {word} value? Answer with the exact label."
    )
    return QACandidate(
        question_type=qtype,
        question=q,
        answer=ans,
        answer_display=ans,
        answer_type=AnswerType.STRING,
        tolerance=0.0,
        tolerance_abs_floor=0.0,
        target_series=[s.name],
        target_categories=[ans],
        metadata={"series_idx": si, "extrema": "max" if is_max else "min"},
    )


def build_diff_or_ratio_or_pct_qa(
    dataset: ChartDataset,
    qtype: QuestionType,
    rng: random.Random,
    rel_tol: float,
    abs_floor: float,
) -> QACandidate:
    ct, cats, series = dataset.chart_type, dataset.categories, dataset.series
    si = rng.randrange(len(series))
    s = series[si]

    if qtype == QuestionType.DIFFERENCE:
        c1, c2 = rng.sample(range(len(cats)), 2)
        diff = round(s.values[c1] - s.values[c2], 2)
        if ct == ChartType.STACKED_BAR:
            q = (
                f"In '{dataset.title}', what is the signed difference in '{s.name}' between '{cats[c1]}' "
                f"and '{cats[c2]}' ('{cats[c1]}' minus '{cats[c2]}')? Answer with a number."
            )
            meta = {"series_idx": si, "cat_idx_1": c1, "cat_idx_2": c2, "signed": True}
        else:
            target_desc = "" if len(series) == 1 else f" for '{s.name}'"
            q = (
                f"In '{dataset.title}', what is the difference{target_desc} between '{cats[c1]}' and '{cats[c2]}' "
                f"('{cats[c1]}' minus '{cats[c2]}')? Answer with a number ({s.unit or dataset.unit})."
            )
            meta = {"series_idx": si, "cat_idx_1": c1, "cat_idx_2": c2, "axis": s.axis}
        return QACandidate(
            question_type=qtype,
            question=q,
            answer=diff,
            answer_display=f"{diff}",
            answer_type=AnswerType.NUMERIC,
            tolerance=rel_tol,
            tolerance_abs_floor=abs_floor,
            target_series=[s.name],
            target_categories=[cats[c1], cats[c2]],
            metadata=meta,
        )

    if qtype == QuestionType.RATIO:
        c1, c2 = rng.sample(range(len(cats)), 2)
        ratio = round(s.values[c1] / s.values[c2], 3)
        target_desc = "" if len(series) == 1 else f" for '{s.name}'"
        return QACandidate(
            question_type=qtype,
            question=(
                f"In '{dataset.title}', what is the ratio{target_desc} of '{cats[c1]}' to '{cats[c2]}' "
                f"('{cats[c1]}' divided by '{cats[c2]}')? Answer with a decimal number."
            ),
            answer=ratio,
            answer_display=f"{ratio:.2f}",
            answer_type=AnswerType.NUMERIC,
            tolerance=max(rel_tol, 0.03),
            tolerance_abs_floor=0.05,
            target_series=[s.name],
            target_categories=[cats[c1], cats[c2]],
            metadata={"series_idx": si, "cat_idx_1": c1, "cat_idx_2": c2},
        )

    c1, c2 = 0, len(cats) - 1
    pct = round(((s.values[c2] - s.values[c1]) / s.values[c1]) * 100.0, 2)
    target_desc = "" if len(series) == 1 else f" for '{s.name}'"
    return QACandidate(
        question_type=qtype,
        question=(
            f"In '{dataset.title}', what is the percentage change{target_desc} from '{cats[c1]}' to '{cats[c2]}'? "
            f"Answer with a number (e.g., 25.0 for +25%, -10.5 for -10.5%)."
        ),
        answer=pct,
        answer_display=f"{pct}%",
        answer_type=AnswerType.NUMERIC,
        tolerance=0.04,
        tolerance_abs_floor=1.0,
        target_series=[s.name],
        target_categories=[cats[c1], cats[c2]],
        metadata={"series_idx": si, "cat_idx_1": c1, "cat_idx_2": c2, "axis": s.axis},
    )
