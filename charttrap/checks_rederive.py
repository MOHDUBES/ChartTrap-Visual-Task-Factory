from __future__ import annotations

import math

from .schemas import ChartType, QACandidate, QuestionType, RenderSpec


def _pie_rederive(spec: RenderSpec, qa: QACandidate) -> float | str | list[str] | None:
    slices = spec.pie_slices
    if not slices:
        return None
    qt, meta = qa.question_type, qa.metadata
    if qt == QuestionType.VALUE_READ:
        return round(slices[int(meta["cat_idx"])].percentage, 2)
    if qt == QuestionType.ARGMAX:
        return max(slices, key=lambda s: s.percentage).label
    if qt == QuestionType.ARGMIN:
        return min(slices, key=lambda s: s.percentage).label
    if qt == QuestionType.DIFFERENCE:
        c1, c2 = int(meta["cat_idx_1"]), int(meta["cat_idx_2"])
        return round(slices[c1].percentage - slices[c2].percentage, 2)
    if qt == QuestionType.RATIO:
        c1, c2 = int(meta["cat_idx_1"]), int(meta["cat_idx_2"])
        return round(slices[c1].percentage / slices[c2].percentage, 3)
    if qt == QuestionType.RANK_ORDER:
        return [s.label for s in sorted(slices, key=lambda s: s.percentage, reverse=True)]
    if qt == QuestionType.COUNT_ABOVE_THRESHOLD:
        thresh = float(meta["threshold"])
        return float(sum(1 for s in slices if s.percentage > thresh))
    return None


def _scatter_rederive(spec: RenderSpec, qa: QACandidate) -> float | str | None:
    ss_list = spec.series_specs
    qt, meta = qa.question_type, qa.metadata
    if qt in (QuestionType.ARGMAX, QuestionType.ARGMIN):
        means = {ss.name: sum(ss.values) / len(ss.values) for ss in ss_list}
        return max(means, key=means.get) if qt == QuestionType.ARGMAX else min(means, key=means.get)
    if qt == QuestionType.COUNT_ABOVE_THRESHOLD:
        thresh = float(meta["threshold"])
        return float(sum(1 for v in ss_list[int(meta["series_idx"])].values if v > thresh))
    if qt == QuestionType.TREND_DIRECTION:
        ss = ss_list[int(meta["series_idx"])]
        xs, ys = ss.x_values or [], ss.values
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=False))
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        r = num / den if den > 0 else 0.0
        return "positive" if r >= 0.45 else ("negative" if r <= -0.45 else "weak")
    return None


def rederive_answer_from_spec(spec: RenderSpec, qa: QACandidate) -> float | str | list[str] | None:
    """Recompute the expected QA answer purely from RenderSpec as an independent path."""
    if spec.chart_type == ChartType.PIE_DONUT:
        return _pie_rederive(spec, qa)
    if spec.chart_type == ChartType.SCATTER:
        return _scatter_rederive(spec, qa)

    ss_list = spec.series_specs
    cats = spec.categories
    qt, meta = qa.question_type, qa.metadata

    if qt == QuestionType.STACKED_SEGMENT_VALUE:
        return round(ss_list[int(meta["series_idx"])].values[int(meta["cat_idx"])], 2)

    if qt == QuestionType.VALUE_READ:
        if meta.get("mode") == "stacked_total":
            ci = int(meta["cat_idx"])
            return round(sum(ss.values[ci] for ss in ss_list), 2)
        return round(ss_list[int(meta["series_idx"])].values[int(meta["cat_idx"])], 2)

    if qt in (QuestionType.ARGMAX, QuestionType.ARGMIN):
        is_max = qt == QuestionType.ARGMAX
        if meta.get("mode") == "stacked_total":
            vals = [sum(ss.values[i] for ss in ss_list) for i in range(len(cats))]
        else:
            vals = ss_list[int(meta["series_idx"])].values
        idx = max(range(len(cats)), key=vals.__getitem__) if is_max else min(range(len(cats)), key=vals.__getitem__)
        return cats[idx]

    if qt == QuestionType.DIFFERENCE:
        vals = ss_list[int(meta["series_idx"])].values
        return round(vals[int(meta["cat_idx_1"])] - vals[int(meta["cat_idx_2"])], 2)

    if qt == QuestionType.RATIO:
        vals = ss_list[int(meta["series_idx"])].values
        return round(vals[int(meta["cat_idx_1"])] / vals[int(meta["cat_idx_2"])], 3)

    if qt == QuestionType.PERCENT_CHANGE:
        vals = ss_list[int(meta["series_idx"])].values
        v1, v2 = vals[int(meta["cat_idx_1"])], vals[int(meta["cat_idx_2"])]
        return round(((v2 - v1) / v1) * 100.0, 2)

    if qt == QuestionType.TREND_DIRECTION:
        vals = ss_list[int(meta["series_idx"])].values
        diffs = [vals[i] - vals[i - 1] for i in range(1, len(vals))]
        span = max(vals) - min(vals)
        net = vals[-1] - vals[0]
        if span == 0:
            return "flat"
        if net > 0.15 * span and sum(1 for d in diffs if d > 0) >= len(diffs) - 1:
            return "increasing"
        if net < -0.15 * span and sum(1 for d in diffs if d < 0) >= len(diffs) - 1:
            return "decreasing"
        return "volatile"

    if qt == QuestionType.CROSSING_POINT:
        va = ss_list[int(meta["series_a_idx"])].values
        vb = ss_list[int(meta["series_b_idx"])].values
        for i in range(1, len(cats)):
            if va[i - 1] < vb[i - 1] and va[i] > vb[i]:
                return cats[i]
        return None

    if qt == QuestionType.RANK_ORDER:
        if meta.get("mode") == "rank_series":
            ci = int(meta["cat_idx"])
            return [ss_list[i].name for i in sorted(range(len(ss_list)), key=lambda i: ss_list[i].values[ci], reverse=True)]
        vals = ss_list[int(meta.get("series_idx", 0))].values
        return [cats[i] for i in sorted(range(len(cats)), key=vals.__getitem__, reverse=True)]

    if qt == QuestionType.COUNT_ABOVE_THRESHOLD:
        thresh = float(meta["threshold"])
        if meta.get("mode") == "stacked_count":
            vals = [sum(ss.values[i] for ss in ss_list) for i in range(len(cats))]
        else:
            vals = ss_list[int(meta["series_idx"])].values
        return float(sum(1 for v in vals if v > thresh))

    return None
