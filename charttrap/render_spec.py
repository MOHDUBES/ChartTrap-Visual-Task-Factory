from __future__ import annotations

import io
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from .config import ChartTrapConfig
from .schemas import (
    ChartDataset,
    ChartType,
    DifficultyKnobs,
    PieSliceSpec,
    SeriesRenderSpec,
)


def disp_to_top_px(x_disp: float, y_disp: float, height_px: int) -> tuple[float, float]:
    return (round(float(x_disp), 2), round(float(height_px - y_disp), 2))


def bbox_disp_to_top_px(bbox, height_px: int) -> tuple[float, float, float, float]:
    return (
        round(float(bbox.x0), 2),
        round(float(height_px - bbox.y1), 2),
        round(float(bbox.x1), 2),
        round(float(height_px - bbox.y0), 2),
    )


def apply_degradation(img_path: Path, seed: int, cfg: ChartTrapConfig) -> None:
    rng = random.Random(seed + 99173)
    np_rng = np.random.default_rng(seed + 99173)
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        rgb = rgb.filter(ImageFilter.GaussianBlur(radius=rng.uniform(0.45, cfg.render.blur_radius_max)))

        arr = np.asarray(rgb, dtype=np.float32)
        sigma = rng.uniform(2.5, cfg.render.noise_sigma_max)
        noisy = np.clip(arr + np_rng.normal(0.0, sigma, size=arr.shape).astype(np.float32), 0, 255).astype(np.uint8)
        rgb = Image.fromarray(noisy, mode="RGB")

        buf = io.BytesIO()
        rgb.save(buf, format="JPEG", quality=rng.randint(cfg.render.jpeg_quality_min, cfg.render.jpeg_quality_max))
        buf.seek(0)
        with Image.open(buf) as degraded:
            degraded.convert("RGB").save(img_path, format="PNG")


def _extract_axis_ticks(target_ax, height_px: int) -> tuple[list[float], list[float], tuple[float, float]]:
    lim = (float(target_ax.get_ylim()[0]), float(target_ax.get_ylim()[1]))
    ticks = [float(y) for y in target_ax.get_yticks() if lim[0] - 1e-6 <= float(y) <= lim[1] + 1e-6]
    positions = [round(float(height_px - target_ax.transData.transform((0.0, yt))[1]), 2) for yt in ticks]
    return ticks, positions, lim


def extract_cartesian_spec(
    ax,
    ax2,
    renderer,
    dataset: ChartDataset,
    knobs: DifficultyKnobs,
    palette: list[str],
    x_idx: np.ndarray,
    bar_patches_by_series: list[list],
    height_px: int,
):
    ct = dataset.chart_type
    label_bboxes_px: list[tuple[float, float, float, float]] = []
    for lbl in ax.get_xticklabels():
        if lbl.get_text():
            label_bboxes_px.append(bbox_disp_to_top_px(lbl.get_window_extent(renderer=renderer), height_px))

    x_tick_positions_px = [
        round(float(ax.transData.transform((float(xt), ax.get_ylim()[0]))[0]), 2) for xt in ax.get_xticks()
    ]
    y_ticks, y_tick_px, y_lim = _extract_axis_ticks(ax, height_px)

    y2_ticks = y2_tick_px = y2_lim = None
    if ax2 is not None:
        y2_ticks, y2_tick_px, y2_lim = _extract_axis_ticks(ax2, height_px)

    series_specs: list[SeriesRenderSpec] = []
    for s_i, s in enumerate(dataset.series):
        target_ax = ax2 if (ax2 is not None and s.axis == "right") else ax
        color_hex = palette[5] if (ct == ChartType.DUAL_AXIS and s_i == 1 and knobs.similar_palette) else palette[s_i % len(palette)]
        pts: list[tuple[float, float]] = []
        boxes: list[tuple[float, float, float, float]] = []

        if ct in (ChartType.BAR, ChartType.GROUPED_BAR, ChartType.STACKED_BAR):
            for patch in bar_patches_by_series[s_i]:
                x0_d, y0_d = patch.get_x(), patch.get_y()
                x1_d, y1_d = x0_d + patch.get_width(), y0_d + patch.get_height()
                p0 = target_ax.transData.transform((x0_d, y0_d))
                p1 = target_ax.transData.transform((x1_d, y1_d))
                box = (
                    round(float(p0[0]), 2),
                    round(float(height_px - p1[1]), 2),
                    round(float(p1[0]), 2),
                    round(float(height_px - p0[1]), 2),
                )
                boxes.append(box)
                pts.append((round((box[0] + box[2]) / 2.0, 2), box[1]))
        elif ct == ChartType.SCATTER:
            for xv, yv in zip(s.x_values or [], s.values, strict=False):
                px, py = target_ax.transData.transform((xv, yv))
                pts.append(disp_to_top_px(px, py, height_px))
        else:
            for xi, yv in zip(x_idx, s.values, strict=False):
                px, py = target_ax.transData.transform((float(xi), yv))
                pts.append(disp_to_top_px(px, py, height_px))

        series_specs.append(
            SeriesRenderSpec(
                name=s.name,
                color_hex=color_hex,
                axis=s.axis,
                values=list(s.values),
                x_values=list(s.x_values) if s.x_values is not None else None,
                pixel_points=pts,
                bar_boxes_px=boxes,
            )
        )

    return label_bboxes_px, x_tick_positions_px, y_ticks, y_tick_px, y_lim, y2_ticks, y2_tick_px, y2_lim, series_specs


def extract_pie_spec(ax, dataset: ChartDataset, palette: list[str], height_px: int):
    vals = dataset.series[0].values
    total = sum(vals)
    cur_angle = 90.0
    cx_d, cy_d = ax.transData.transform((0.0, 0.0))
    rx_d, _ = ax.transData.transform((1.0, 0.0))
    radius_px = round(abs(float(rx_d - cx_d)), 2)
    center_px = disp_to_top_px(cx_d, cy_d, height_px)

    pie_slices: list[PieSliceSpec] = []
    for i, (cat, v) in enumerate(zip(dataset.categories, vals, strict=False)):
        pct = (v / total) * 100.0
        end_angle = cur_angle - (v / total) * 360.0
        pie_slices.append(
            PieSliceSpec(
                label=cat,
                value=v,
                percentage=round(pct, 2),
                start_angle_deg=round(cur_angle, 2),
                end_angle_deg=round(end_angle, 2),
                color_hex=palette[i % len(palette)],
                center_px=center_px,
                radius_px=radius_px,
                inner_radius_px=round(radius_px * 0.56, 2) if dataset.is_donut else 0.0,
            )
        )
        cur_angle = end_angle

    series_specs = [SeriesRenderSpec(name=dataset.series[0].name, color_hex=palette[0], values=list(vals))]
    return pie_slices, series_specs
