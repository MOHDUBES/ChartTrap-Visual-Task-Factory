from __future__ import annotations

import math
from collections.abc import Callable

import cv2
import numpy as np

from .config import ChartTrapConfig
from .schemas import ChartType, RenderSpec


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _fit_px_to_data_mapper(
    tick_vals: list[float],
    tick_px: list[float],
    y_scale: str,
) -> Callable[[float], float]:
    px_arr = np.array(tick_px, dtype=float)
    val_arr = (
        np.log10(np.maximum(np.array(tick_vals, dtype=float), 1e-6))
        if y_scale == "log"
        else np.array(tick_vals, dtype=float)
    )
    slope, intercept = np.polyfit(px_arr, val_arr, 1)

    def px_to_val(py: float) -> float:
        mapped = float(slope * py + intercept)
        return float(10.0**mapped) if y_scale == "log" else mapped

    return px_to_val


def _measure_bar_errors(
    spec: RenderSpec,
    img_rgb: np.ndarray,
    all_series_rgbs: np.ndarray,
    left_mapper: Callable[[float], float],
    y_min_px: int,
    y_max_px: int,
    color_dist_thresh: float,
) -> tuple[list[float], str | None]:
    errors: list[float] = []
    ct = spec.chart_type
    for s_idx, ss in enumerate(spec.series_specs):
        target_rgb = all_series_rgbs[s_idx]
        for (x0, y0, x1, y1), expected_val in zip(ss.bar_boxes_px, ss.values, strict=False):
            cx = round((x0 + x1) / 2.0)
            half_w = max(1, int((x1 - x0) * 0.22))
            x_slice = slice(max(0, cx - half_w), min(img_rgb.shape[1], cx + half_w + 1))
            col_patch = img_rgb[y_min_px : y_max_px + 1, x_slice, :]
            row_rgb = np.median(col_patch, axis=1)
            dists_target = np.linalg.norm(row_rgb - target_rgb, axis=1)

            if ct == ChartType.STACKED_BAR and len(all_series_rgbs) > 1:
                all_dists = np.stack([np.linalg.norm(row_rgb - c_rgb, axis=1) for c_rgb in all_series_rgbs], axis=1)
                row_matches = (np.argmin(all_dists, axis=1) == s_idx) & (dists_target <= color_dist_thresh)
            else:
                row_matches = dists_target <= color_dist_thresh

            ys_matched = np.where(row_matches)[0]
            if len(ys_matched) == 0:
                return [], f"Failed to detect colored bar pixels for '{ss.name}'"

            exp_mid = ((y0 + y1) / 2.0) - y_min_px
            splits = np.where(np.diff(ys_matched) > 3)[0] + 1
            clusters = np.split(ys_matched, splits)
            best_cluster = min(clusters, key=lambda c: abs(float(np.mean(c)) - exp_mid))
            detected_top_px = float(y_min_px + int(best_cluster[0]))
            detected_bot_px = float(y_min_px + int(best_cluster[-1]))

            if ct == ChartType.STACKED_BAR:
                measured_val = max(0.0, left_mapper(detected_top_px) - left_mapper(detected_bot_px))
            else:
                measured_val = left_mapper(detected_top_px)

            errors.append(abs(measured_val - expected_val) / max(abs(expected_val), 5.0))
    return errors, None


def _measure_line_errors(
    spec: RenderSpec,
    img_rgb: np.ndarray,
    all_series_rgbs: np.ndarray,
    left_mapper: Callable[[float], float],
    right_mapper: Callable[[float], float] | None,
    y_min_px: int,
    y_max_px: int,
    color_dist_thresh: float,
) -> tuple[list[float], str | None]:
    errors: list[float] = []
    for s_idx, ss in enumerate(spec.series_specs):
        mapper = right_mapper if (ss.axis == "right" and right_mapper is not None) else left_mapper
        target_rgb = all_series_rgbs[s_idx]
        for (px_x, px_y), expected_val in zip(ss.pixel_points, ss.values, strict=False):
            cx = round(px_x)
            x_slice = slice(max(0, cx - 3), min(img_rgb.shape[1], cx + 4))
            band_top = max(y_min_px, round(px_y) - 8)
            band_bot = min(y_max_px, round(px_y) + 8)
            patch = img_rgb[band_top : band_bot + 1, x_slice, :]
            dists = np.linalg.norm(patch - target_rgb, axis=2)

            if len(all_series_rgbs) > 1:
                all_dists = np.stack([np.linalg.norm(patch - c_rgb, axis=2) for c_rgb in all_series_rgbs], axis=2)
                mask = (np.argmin(all_dists, axis=2) == s_idx) & (dists <= color_dist_thresh)
            else:
                mask = dists <= color_dist_thresh

            ys_matched, _ = np.where(mask)
            if len(ys_matched) == 0:
                # Fall back without nearest-color isolation when lines cross at the sampled column.
                ys_matched, _ = np.where(dists <= color_dist_thresh)
            if len(ys_matched) == 0:
                return [], f"Failed to detect marker/line pixels for '{ss.name}'"

            centroid_y = float(band_top + np.mean(ys_matched))
            measured_val = mapper(centroid_y)
            errors.append(abs(measured_val - expected_val) / max(abs(expected_val), 5.0))
    return errors, None


def pixel_verify_chart(
    spec: RenderSpec,
    cfg: ChartTrapConfig,
) -> tuple[bool, bool | None, float | None, str]:
    """Verify bar/line PNG pixel coordinates against calibrated axis tick positions."""
    ct = spec.chart_type
    bar_types = (ChartType.BAR, ChartType.GROUPED_BAR, ChartType.STACKED_BAR)
    line_types = (ChartType.LINE, ChartType.MULTI_LINE, ChartType.DUAL_AXIS)
    if ct not in bar_types + line_types:
        return False, None, None, f"Pixel bar/marker check not applicable to {ct.value}"

    img_bgr = cv2.imread(str(spec.image_path))
    if img_bgr is None:
        return True, False, None, "Could not load PNG with OpenCV"
    if len(spec.y_ticks) < 2 or len(spec.y_tick_positions_px) < 2:
        return True, False, None, "Insufficient y-ticks for pixel calibration"

    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    left_mapper = _fit_px_to_data_mapper(spec.y_ticks, spec.y_tick_positions_px, spec.y_scale)
    right_mapper = (
        _fit_px_to_data_mapper(spec.y2_ticks, spec.y2_tick_positions_px, "linear")
        if ct == ChartType.DUAL_AXIS and spec.y2_ticks and spec.y2_tick_positions_px and len(spec.y2_ticks) >= 2
        else None
    )

    _, py_top, _, py_bot = spec.plot_bbox_px
    y_min_px = max(0, math.floor(py_top))
    y_max_px = min(img_rgb.shape[0] - 1, math.ceil(py_bot))
    color_dist_thresh = 105.0 if spec.knobs.noise_blur_jpeg else 70.0
    all_series_rgbs = np.array([_hex_to_rgb(s.color_hex) for s in spec.series_specs], dtype=np.float32)

    if ct in bar_types:
        errors, err_msg = _measure_bar_errors(spec, img_rgb, all_series_rgbs, left_mapper, y_min_px, y_max_px, color_dist_thresh)
    else:
        errors, err_msg = _measure_line_errors(
            spec, img_rgb, all_series_rgbs, left_mapper, right_mapper, y_min_px, y_max_px, color_dist_thresh
        )

    if err_msg is not None:
        return True, False, None, err_msg

    max_err = round(float(max(errors)) if errors else 0.0, 4)
    tol = cfg.checks.pixel_check_tolerance_rel * (1.6 if spec.knobs.noise_blur_jpeg or spec.knobs.log_scale else 1.0)
    passed = max_err <= tol
    details = f"Checked {len(errors)} elements via OpenCV pixel calibration; max_rel_error={max_err:.4f} (tol={tol:.4f})"
    return True, passed, max_err, details
