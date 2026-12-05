from __future__ import annotations

import random
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .config import ChartTrapConfig
from .render_draw import DISTINCT_PALETTE, SIMILAR_PALETTES, configure_axes, draw_series
from .render_spec import (
    apply_degradation,
    bbox_disp_to_top_px,
    extract_cartesian_spec,
    extract_pie_spec,
)
from .schemas import ChartDataset, ChartType, DifficultyKnobs, PieSliceSpec, RenderSpec


def render_chart(
    dataset: ChartDataset,
    knobs: DifficultyKnobs,
    output_image_path: str | Path,
    output_spec_path: str | Path,
    cfg: ChartTrapConfig,
) -> RenderSpec:
    img_path = Path(output_image_path)
    spec_path = Path(output_spec_path)
    img_path.parent.mkdir(parents=True, exist_ok=True)
    spec_path.parent.mkdir(parents=True, exist_ok=True)

    rng = random.Random(dataset.seed + 31)
    width_px, height_px, dpi = cfg.render.width_px, cfg.render.height_px, cfg.render.dpi

    base_font = 7.5 if knobs.small_font else 10.0
    title_font = 10.5 if knobs.small_font else 13.0
    tick_font = 7.0 if knobs.small_font else 9.0
    palette = rng.choice(SIMILAR_PALETTES) if knobs.similar_palette else DISTINCT_PALETTE

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": base_font,
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
        }
    )

    fig, ax = plt.subplots(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    ct = dataset.chart_type
    x_idx = np.arange(len(dataset.categories), dtype=float)
    ax2, leg, bar_patches = draw_series(ax, dataset, knobs, palette, x_idx, base_font, tick_font)

    if ct != ChartType.PIE_DONUT:
        leg = configure_axes(ax, ax2, dataset, knobs, x_idx, bar_patches, base_font, tick_font)

    fig.suptitle(dataset.title, fontsize=title_font, fontweight="bold", color="#0F172A", y=0.96)
    ax.set_title(dataset.subtitle, fontsize=max(7.0, base_font - 1.0), color="#475569", pad=10)

    if knobs.far_legend and ct == ChartType.PIE_DONUT:
        fig.subplots_adjust(left=0.06, right=0.68, top=0.84, bottom=0.10)
    else:
        bottom = 0.28 if knobs.far_legend else (0.22 if knobs.rotated_labels else 0.15)
        right = 0.88 if ct == ChartType.DUAL_AXIS else 0.96
        fig.subplots_adjust(left=0.10, right=right, top=0.84, bottom=bottom)

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    plot_bbox = bbox_disp_to_top_px(ax.get_window_extent(renderer=renderer), height_px)
    x_tick_labels = [t.get_text() for t in ax.get_xticklabels()]

    pie_slices: list[PieSliceSpec] = []
    if ct != ChartType.PIE_DONUT:
        (
            label_bboxes_px,
            x_tick_positions_px,
            y_ticks,
            y_tick_px,
            y_lim,
            y2_ticks,
            y2_tick_px,
            y2_lim,
            series_specs,
        ) = extract_cartesian_spec(ax, ax2, renderer, dataset, knobs, palette, x_idx, bar_patches, height_px)
    else:
        label_bboxes_px, x_tick_positions_px = [], []
        y_ticks, y_tick_px, y_lim = [], [], (0.0, 100.0)
        y2_ticks = y2_tick_px = y2_lim = None
        pie_slices, series_specs = extract_pie_spec(ax, dataset, palette, height_px)

    legend_bbox_px = bbox_disp_to_top_px(leg.get_window_extent(renderer=renderer), height_px) if leg is not None else None

    fig.savefig(img_path, dpi=dpi, facecolor=fig.get_facecolor())
    plt.close(fig)

    if knobs.noise_blur_jpeg:
        apply_degradation(img_path, dataset.seed, cfg)

    spec = RenderSpec(
        task_id=dataset.dataset_id,
        chart_type=ct,
        is_donut=dataset.is_donut,
        image_path=str(img_path).replace("\\", "/"),
        width_px=width_px,
        height_px=height_px,
        dpi=dpi,
        plot_bbox_px=plot_bbox,
        categories=list(dataset.categories),
        x_tick_labels=x_tick_labels,
        x_tick_positions_px=x_tick_positions_px,
        y_ticks=y_ticks,
        y_tick_positions_px=y_tick_px,
        y_lim=y_lim,
        y_scale="log" if knobs.log_scale else "linear",
        y2_ticks=y2_ticks,
        y2_tick_positions_px=y2_tick_px,
        y2_lim=y2_lim,
        series_specs=series_specs,
        pie_slices=pie_slices,
        data_labels_drawn=knobs.data_labels_on,
        legend_bbox_px=legend_bbox_px,
        label_bboxes_px=label_bboxes_px,
        font_size_pt=base_font,
        knobs=knobs,
    )
    spec_path.write_text(spec.model_dump_json(indent=2), encoding="utf-8")
    return spec
