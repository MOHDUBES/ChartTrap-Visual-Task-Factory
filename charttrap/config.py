from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class KnobsConfig(BaseModel):
    truncated_y_axis_prob: float = 0.35
    log_scale_prob: float = 0.15
    dual_axis_prob: float = 0.15
    rotated_labels_prob: float = 0.30
    similar_palette_prob: float = 0.30
    far_legend_prob: float = 0.30
    gridlines_on_prob: float = 0.65
    data_labels_on_prob: float = 0.35
    noise_blur_jpeg_prob: float = 0.25
    small_font_prob: float = 0.25
    min_series: int = 2
    max_series: int = 8


class RenderConfig(BaseModel):
    width_px: int = 1000
    height_px: int = 650
    dpi: int = 120
    jpeg_quality_min: int = 42
    jpeg_quality_max: int = 72
    blur_radius_max: float = 1.1
    noise_sigma_max: float = 7.0


class ChecksConfig(BaseModel):
    numeric_tolerance_rel: float = 0.02
    numeric_tolerance_abs_floor: float = 0.5
    near_tie_rel_threshold: float = 0.03
    min_pixel_step_per_tick: float = 12.0
    min_value_pixel_resolution: float = 2.0
    pixel_check_tolerance_rel: float = 0.06
    spot_check_sample_size: int = 50


class EvalConfig(BaseModel):
    max_concurrency: int = 5
    max_retries: int = 3
    timeout_seconds: float = 45.0
    cache_path: str = "outputs/eval_cache.json"
    default_models: list[str] = Field(
        default_factory=lambda: ["dry-run-strong", "dry-run-mid", "dry-run-weak"]
    )


class ChartTrapConfig(BaseModel):
    seed: int = 42
    num_tasks: int = 300
    oversample_factor: float = 1.8
    output_dir: str = "outputs"
    samples_dir: str = "samples"
    chart_types: list[str] = Field(
        default_factory=lambda: [
            "bar",
            "grouped_bar",
            "stacked_bar",
            "line",
            "multi_line",
            "dual_axis",
            "pie_donut",
            "scatter",
        ]
    )
    question_types: list[str] = Field(
        default_factory=lambda: [
            "value_read",
            "argmax",
            "argmin",
            "difference",
            "ratio",
            "percent_change",
            "trend_direction",
            "crossing_point",
            "rank_order",
            "count_above_threshold",
            "stacked_segment_value",
        ]
    )
    knobs: KnobsConfig = Field(default_factory=KnobsConfig)
    render: RenderConfig = Field(default_factory=RenderConfig)
    checks: ChecksConfig = Field(default_factory=ChecksConfig)
    eval: EvalConfig = Field(default_factory=EvalConfig)


def load_config(path: str | Path | None = None) -> ChartTrapConfig:
    if path is None:
        default_path = Path("configs/default.yaml")
        if default_path.exists():
            path = default_path
        else:
            return ChartTrapConfig()
    data: dict[str, Any] = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    return ChartTrapConfig.model_validate(data)
