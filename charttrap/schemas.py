from __future__ import annotations

from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class ChartType(str, Enum):
    BAR = "bar"
    GROUPED_BAR = "grouped_bar"
    STACKED_BAR = "stacked_bar"
    LINE = "line"
    MULTI_LINE = "multi_line"
    DUAL_AXIS = "dual_axis"
    PIE_DONUT = "pie_donut"
    SCATTER = "scatter"


class QuestionType(str, Enum):
    VALUE_READ = "value_read"
    ARGMAX = "argmax"
    ARGMIN = "argmin"
    DIFFERENCE = "difference"
    RATIO = "ratio"
    PERCENT_CHANGE = "percent_change"
    TREND_DIRECTION = "trend_direction"
    CROSSING_POINT = "crossing_point"
    RANK_ORDER = "rank_order"
    COUNT_ABOVE_THRESHOLD = "count_above_threshold"
    STACKED_SEGMENT_VALUE = "stacked_segment_value"


class AnswerType(str, Enum):
    NUMERIC = "numeric"
    STRING = "string"
    RANK_LIST = "rank_list"


class DifficultyKnobs(BaseModel):
    truncated_y_axis: bool = False
    log_scale: bool = False
    dual_axis: bool = False
    rotated_labels: bool = False
    similar_palette: bool = False
    far_legend: bool = False
    gridlines_on: bool = True
    data_labels_on: bool = False
    noise_blur_jpeg: bool = False
    small_font: bool = False
    num_series: int = 1
    difficulty_score: float = 0.0
    difficulty_tier: Literal["easy", "medium", "hard"] = "easy"

    def active_trap_names(self) -> list[str]:
        traps: list[str] = []
        if self.truncated_y_axis:
            traps.append("truncated_y_axis")
        if self.log_scale:
            traps.append("log_scale")
        if self.dual_axis:
            traps.append("dual_axis")
        if self.rotated_labels:
            traps.append("rotated_labels")
        if self.similar_palette:
            traps.append("similar_palette")
        if self.far_legend:
            traps.append("far_legend")
        if not self.gridlines_on:
            traps.append("no_gridlines")
        if not self.data_labels_on:
            traps.append("no_data_labels")
        if self.noise_blur_jpeg:
            traps.append("noise_blur_jpeg")
        if self.small_font:
            traps.append("small_font")
        if self.num_series >= 5:
            traps.append("many_series")
        return traps


class SeriesData(BaseModel):
    name: str
    values: list[float]
    x_values: list[float] | None = None
    axis: Literal["left", "right"] = "left"
    unit: str = ""


class ChartDataset(BaseModel):
    dataset_id: str
    seed: int
    domain: Literal["finance", "sales", "health"]
    title: str
    subtitle: str
    x_label: str
    y_label: str
    y2_label: str | None = None
    unit: str
    y2_unit: str | None = None
    categories: list[str]
    series: list[SeriesData]
    chart_type: ChartType
    is_donut: bool = False


class SeriesRenderSpec(BaseModel):
    name: str
    color_hex: str
    axis: Literal["left", "right"] = "left"
    values: list[float]
    x_values: list[float] | None = None
    pixel_points: list[tuple[float, float]] = Field(default_factory=list)
    bar_boxes_px: list[tuple[float, float, float, float]] = Field(default_factory=list)


class PieSliceSpec(BaseModel):
    label: str
    value: float
    percentage: float
    start_angle_deg: float
    end_angle_deg: float
    color_hex: str
    center_px: tuple[float, float]
    radius_px: float
    inner_radius_px: float = 0.0


class RenderSpec(BaseModel):
    task_id: str
    chart_type: ChartType
    is_donut: bool = False
    image_path: str
    width_px: int
    height_px: int
    dpi: int
    plot_bbox_px: tuple[float, float, float, float]
    categories: list[str]
    x_tick_labels: list[str] = Field(default_factory=list)
    x_tick_positions_px: list[float] = Field(default_factory=list)
    y_ticks: list[float] = Field(default_factory=list)
    y_tick_positions_px: list[float] = Field(default_factory=list)
    y_lim: tuple[float, float] = (0.0, 1.0)
    y_scale: Literal["linear", "log"] = "linear"
    y2_ticks: list[float] | None = None
    y2_tick_positions_px: list[float] | None = None
    y2_lim: tuple[float, float] | None = None
    series_specs: list[SeriesRenderSpec] = Field(default_factory=list)
    pie_slices: list[PieSliceSpec] = Field(default_factory=list)
    data_labels_drawn: bool = False
    legend_bbox_px: tuple[float, float, float, float] | None = None
    label_bboxes_px: list[tuple[float, float, float, float]] = Field(default_factory=list)
    font_size_pt: float = 10.0
    knobs: DifficultyKnobs


class QACandidate(BaseModel):
    question_type: QuestionType
    question: str
    answer: float | str | list[str]
    answer_display: str
    answer_type: AnswerType
    tolerance: float
    tolerance_abs_floor: float
    target_series: list[str] = Field(default_factory=list)
    target_categories: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class VerificationRecord(BaseModel):
    sufficiency_passed: bool
    sufficiency_reasons: list[str] = Field(default_factory=list)
    ambiguity_passed: bool
    ambiguity_reasons: list[str] = Field(default_factory=list)
    spec_rederivation_passed: bool = False
    spec_rederivation_value: float | str | list[str] | None = None
    pixel_check_applicable: bool = False
    pixel_check_passed: bool | None = None
    pixel_check_measured_error_rel: float | None = None
    pixel_check_details: str = ""


class TaskRecord(BaseModel):
    id: str
    seed: int
    image_path: str
    render_spec_path: str
    domain: Literal["finance", "sales", "health"]
    chart_type: ChartType
    question_type: QuestionType
    question: str
    answer: float | str | list[str]
    answer_display: str
    answer_type: AnswerType
    tolerance: float
    tolerance_abs_floor: float
    target_series: list[str] = Field(default_factory=list)
    target_categories: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    knobs: DifficultyKnobs
    verification: VerificationRecord
    visual_trap_note: str


class EvalPrediction(BaseModel):
    task_id: str
    model: str
    provider: str
    raw_response: str
    parsed_answer: float | str | list[str] | None = None
    is_correct: bool
    parse_error: str | None = None
    latency_ms: float
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    cached: bool = False
    is_dry_run: bool = False
