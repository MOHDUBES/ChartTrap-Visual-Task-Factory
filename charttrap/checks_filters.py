from __future__ import annotations

import math
from pathlib import Path

import cv2
import numpy as np

from .config import ChartTrapConfig
from .schemas import (
    AnswerType,
    ChartDataset,
    ChartType,
    QACandidate,
    QuestionType,
    RenderSpec,
)


def _box_overlap_ratio(
    a: tuple[float, float, float, float],
    b: tuple[float, float, float, float],
) -> float:
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    ix0, iy0 = max(ax0, bx0), max(ay0, by0)
    ix1, iy1 = min(ax1, bx1), min(ay1, by1)
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    area_a = max(1e-6, (ax1 - ax0) * (ay1 - ay0))
    area_b = max(1e-6, (bx1 - bx0) * (by1 - by0))
    return inter / min(area_a, area_b)


def _has_overlapping_boxes(boxes: list[tuple[float, float, float, float]], threshold: float) -> bool:
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if _box_overlap_ratio(boxes[i], boxes[j]) > threshold:
                return True
    return False


def _min_tick_gap(positions: list[float]) -> float:
    sorted_pos = sorted(positions)
    return min(sorted_pos[i + 1] - sorted_pos[i] for i in range(len(sorted_pos) - 1))


def sufficiency_check(
    dataset: ChartDataset,
    spec: RenderSpec,
    qa: QACandidate,
    cfg: ChartTrapConfig,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    img_path = Path(spec.image_path)
    if not img_path.exists():
        return False, ["Rendered image file missing"]

    img = cv2.imread(str(img_path))
    if img is None or img.shape[1] != spec.width_px or img.shape[0] != spec.height_px:
        return False, ["Image dimensions do not match RenderSpec"]

    if float(np.std(img)) < 3.0:
        reasons.append("Rendered image appears blank or constant")

    ct = spec.chart_type
    if ct == ChartType.PIE_DONUT:
        if not spec.pie_slices:
            reasons.append("No pie slices recorded in RenderSpec")
        else:
            for sl in spec.pie_slices:
                sweep = abs(sl.start_angle_deg - sl.end_angle_deg)
                if sweep < 8.0:
                    reasons.append(f"Pie slice '{sl.label}' too narrow ({sweep:.1f} deg)")
            if qa.question_type == QuestionType.VALUE_READ and not spec.data_labels_drawn:
                reasons.append("Pie/donut exact percentage value_read requires data labels on")
        return len(reasons) == 0, reasons

    if len(spec.y_tick_positions_px) < 2:
        reasons.append("Fewer than 2 visible y-axis ticks")
    else:
        min_step = _min_tick_gap(spec.y_tick_positions_px)
        if min_step < cfg.checks.min_pixel_step_per_tick:
            reasons.append(f"Y-axis ticks too crowded ({min_step:.1f} px < {cfg.checks.min_pixel_step_per_tick})")

    if ct == ChartType.DUAL_AXIS:
        if not spec.y2_tick_positions_px or len(spec.y2_tick_positions_px) < 2:
            reasons.append("Fewer than 2 visible secondary y2-axis ticks")
        else:
            min_s2 = _min_tick_gap(spec.y2_tick_positions_px)
            if min_s2 < cfg.checks.min_pixel_step_per_tick:
                reasons.append(f"Secondary y2 ticks too crowded ({min_s2:.1f} px)")

    if ct != ChartType.SCATTER and (
        len(spec.x_tick_labels) != len(dataset.categories)
        or any(not lbl.strip() for lbl in spec.x_tick_labels)
    ):
        reasons.append("Missing or mismatched x-axis tick labels")

    if _has_overlapping_boxes(spec.label_bboxes_px, 0.25):
        reasons.append("Overlapping x-axis tick labels detected")

    # Require enough pixel resolution when numeric readings rely on axis ticks instead of data labels
    if (
        qa.answer_type == AnswerType.NUMERIC
        and not spec.data_labels_drawn
        and qa.question_type
        in (QuestionType.VALUE_READ, QuestionType.DIFFERENCE, QuestionType.RATIO, QuestionType.STACKED_SEGMENT_VALUE)
    ):
        plot_h = abs(spec.plot_bbox_px[3] - spec.plot_bbox_px[1])
        y0, y1 = spec.y_lim
        if spec.y_scale == "linear" and y1 > y0 and isinstance(qa.answer, (int, float)) and abs(float(qa.answer)) > 0:
            px_per_unit = plot_h / (y1 - y0)
            tol_units = max(abs(float(qa.answer)) * qa.tolerance, qa.tolerance_abs_floor)
            if tol_units * px_per_unit < cfg.checks.min_value_pixel_resolution and not spec.knobs.gridlines_on:
                reasons.append("Value tolerance band smaller than pixel resolution without gridlines/labels")

    if qa.question_type == QuestionType.STACKED_SEGMENT_VALUE and "series_idx" in qa.metadata and "cat_idx" in qa.metadata:
        si, ci = int(qa.metadata["series_idx"]), int(qa.metadata["cat_idx"])
        if si < len(spec.series_specs) and ci < len(spec.series_specs[si].bar_boxes_px):
            box = spec.series_specs[si].bar_boxes_px[ci]
            seg_h_px = abs(box[3] - box[1])
            if seg_h_px < 10.0:
                reasons.append(f"Stacked segment too thin ({seg_h_px:.1f} px < 10 px)")

    return len(reasons) == 0, reasons


def ambiguity_filter(
    dataset: ChartDataset,
    spec: RenderSpec,
    qa: QACandidate,
    cfg: ChartTrapConfig,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    near_tie_rel = cfg.checks.near_tie_rel_threshold
    ct, qt = dataset.chart_type, qa.question_type

    if qt in (QuestionType.ARGMAX, QuestionType.ARGMIN):
        if ct == ChartType.STACKED_BAR:
            vals = [sum(s.values[i] for s in dataset.series) for i in range(len(dataset.categories))]
            thresh, label = near_tie_rel, "stacked totals"
        elif ct == ChartType.SCATTER:
            vals = [sum(s.values) / len(s.values) for s in dataset.series]
            thresh, label = max(near_tie_rel, 0.05), "scatter series means"
        else:
            vals = dataset.series[int(qa.metadata.get("series_idx", 0))].values
            thresh, label = near_tie_rel, "top/bottom two values"

        sorted_vals = sorted(vals, reverse=(qt == QuestionType.ARGMAX))
        if len(sorted_vals) >= 2:
            gap = abs(sorted_vals[0] - sorted_vals[1]) / max(abs(sorted_vals[0]), 1.0)
            if gap <= thresh:
                reasons.append(f"Near-tie in {label} ({gap:.3f} <= {thresh})")
            if ct == ChartType.PIE_DONUT and abs(sorted_vals[0] - sorted_vals[1]) < 2.5:
                reasons.append("Pie/donut slices too close in percentage (<2.5 pp)")

    elif qt == QuestionType.RANK_ORDER:
        if qa.metadata.get("mode") == "rank_series":
            ci = int(qa.metadata["cat_idx"])
            vals = sorted((s.values[ci] for s in dataset.series), reverse=True)
        else:
            vals = sorted(dataset.series[int(qa.metadata.get("series_idx", 0))].values, reverse=True)
        for i in range(len(vals) - 1):
            gap = abs(vals[i] - vals[i + 1]) / max(abs(vals[i]), 1.0)
            if gap <= near_tie_rel:
                reasons.append(f"Rank order near-tie at position {i} ({gap:.3f} <= {near_tie_rel})")
                break

    elif qt == QuestionType.COUNT_ABOVE_THRESHOLD:
        thresh = float(qa.metadata["threshold"])
        if qa.metadata.get("mode") == "stacked_count":
            vals = [sum(s.values[i] for s in dataset.series) for i in range(len(dataset.categories))]
        else:
            vals = dataset.series[int(qa.metadata.get("series_idx", 0))].values
        for v in vals:
            if abs(v - thresh) / max(abs(thresh), 1.0) <= 0.025:
                reasons.append(f"Value {v} too close to threshold {thresh}")
                break

    elif qt == QuestionType.CROSSING_POINT:
        sa = dataset.series[int(qa.metadata["series_a_idx"])].values
        sb = dataset.series[int(qa.metadata["series_b_idx"])].values
        c_idx = int(qa.metadata["cat_idx"])
        all_v = sa + sb
        span = max(all_v) - min(all_v)
        if abs(sb[c_idx - 1] - sa[c_idx - 1]) < 0.04 * span or abs(sa[c_idx] - sb[c_idx]) < 0.04 * span:
            reasons.append("Crossing point gap too small to resolve visually")

    elif qt == QuestionType.TREND_DIRECTION:
        if ct == ChartType.SCATTER:
            r = abs(float(qa.metadata.get("pearson_r", 0.0)))
            if 0.30 <= r <= 0.48:
                reasons.append(f"Borderline scatter correlation r={r:.2f}")
        else:
            vals = dataset.series[int(qa.metadata.get("series_idx", 0))].values
            diffs = [vals[i] - vals[i - 1] for i in range(1, len(vals))]
            span = max(vals) - min(vals)
            if span < 5.0:
                reasons.append("Series span too flat for trend direction")
            elif qa.answer == "volatile" and (max(diffs) < 0.08 * span or min(diffs) > -0.08 * span):
                reasons.append("Volatile trend lacks clear up-and-down swings")

    if ct in (ChartType.GROUPED_BAR, ChartType.BAR):
        all_boxes = [box for ss in spec.series_specs for box in ss.bar_boxes_px]
        if _has_overlapping_boxes(all_boxes, 0.05):
            reasons.append("Overlapping bar geometry detected")

    if (
        ct == ChartType.MULTI_LINE
        and spec.knobs.similar_palette
        and "cat_idx" in qa.metadata
        and "series_idx" in qa.metadata
    ):
        si, ci = int(qa.metadata["series_idx"]), int(qa.metadata["cat_idx"])
        if si < len(spec.series_specs) and ci < len(spec.series_specs[si].pixel_points):
            px_target = spec.series_specs[si].pixel_points[ci]
            for other_i, other_s in enumerate(spec.series_specs):
                if other_i != si and ci < len(other_s.pixel_points):
                    op = other_s.pixel_points[ci]
                    if math.hypot(px_target[0] - op[0], px_target[1] - op[1]) < 6.0:
                        reasons.append("Multi-line markers overlap within 6 px under similar palette")
                        break

    return len(reasons) == 0, reasons
