from __future__ import annotations

import random
from typing import Literal

from .config import ChartTrapConfig
from .domains import DOMAIN_TEMPLATES, TIME_CATEGORIES_M, TIME_CATEGORIES_Q
from .schemas import ChartDataset, ChartType, DifficultyKnobs, SeriesData

__all__ = ["DOMAIN_TEMPLATES", "compute_difficulty_score", "generate_dataset", "sample_knobs"]


def compute_difficulty_score(knobs: DifficultyKnobs) -> tuple[float, Literal["easy", "medium", "hard"]]:
    weights = [
        (knobs.truncated_y_axis, 0.14),
        (knobs.log_scale, 0.16),
        (knobs.dual_axis, 0.15),
        (knobs.rotated_labels, 0.07),
        (knobs.similar_palette, 0.12),
        (knobs.far_legend, 0.08),
        (not knobs.gridlines_on, 0.10),
        (not knobs.data_labels_on, 0.10),
        (knobs.noise_blur_jpeg, 0.12),
        (knobs.small_font, 0.08),
        (knobs.num_series >= 5, 0.10),
    ]
    score = round(min(1.0, sum(w for flag, w in weights if flag) / 0.85), 3)
    tier: Literal["easy", "medium", "hard"] = "easy" if score < 0.34 else ("medium" if score < 0.67 else "hard")
    return score, tier


def sample_knobs(
    rng: random.Random,
    chart_type: ChartType,
    cfg: ChartTrapConfig,
    force_knobs: dict | None = None,
) -> DifficultyKnobs:
    kc = cfg.knobs
    is_single = chart_type in (ChartType.BAR, ChartType.LINE)
    is_pie = chart_type == ChartType.PIE_DONUT
    is_dual = chart_type == ChartType.DUAL_AXIS

    if is_single or is_pie:
        num_series = 1
    elif is_dual:
        num_series = 2
    else:
        num_series = rng.randint(kc.min_series, kc.max_series)

    scale_eligible = chart_type in (ChartType.BAR, ChartType.GROUPED_BAR, ChartType.LINE, ChartType.MULTI_LINE, ChartType.SCATTER)
    truncated = rng.random() < kc.truncated_y_axis_prob if scale_eligible else False
    log_scale = rng.random() < kc.log_scale_prob if scale_eligible else False
    # Truncated axis and log scale conflict visually, so keep only log_scale when both trigger.
    if log_scale:
        truncated = False

    data_labels_on = rng.random() < kc.data_labels_on_prob
    if chart_type == ChartType.SCATTER:
        data_labels_on = False
    if num_series >= 6 and chart_type in (ChartType.MULTI_LINE, ChartType.GROUPED_BAR):
        data_labels_on = False

    knobs = DifficultyKnobs(
        truncated_y_axis=truncated,
        log_scale=log_scale,
        dual_axis=is_dual,
        rotated_labels=(rng.random() < kc.rotated_labels_prob) if not is_pie else False,
        similar_palette=(rng.random() < kc.similar_palette_prob) if (num_series >= 2 or is_pie) else False,
        far_legend=(rng.random() < kc.far_legend_prob) if (num_series >= 2 or is_pie) else False,
        gridlines_on=(rng.random() < kc.gridlines_on_prob) if not is_pie else False,
        data_labels_on=data_labels_on,
        noise_blur_jpeg=rng.random() < kc.noise_blur_jpeg_prob,
        small_font=rng.random() < kc.small_font_prob,
        num_series=num_series,
    )
    if force_knobs:
        for k, v in force_knobs.items():
            if hasattr(knobs, k):
                setattr(knobs, k, v)
    knobs.difficulty_score, knobs.difficulty_tier = compute_difficulty_score(knobs)
    return knobs


def _round_val(val: float, log_scale: bool) -> float:
    return (round(val, 1) if val < 100 else round(val, 0)) if log_scale else round(val, 1)


def _generate_line_series(rng: random.Random, idx: int, n_cats: int, num_series: int, existing: list[SeriesData]) -> list[float]:
    if idx == 0 and num_series >= 2 and rng.random() < 0.65:
        start, step = rng.uniform(40.0, 75.0), rng.uniform(8.0, 16.0)
        return [round(max(15.0, start + i * step + rng.uniform(-3.0, 3.0)), 1) for i in range(n_cats)]
    if idx == 1 and num_series >= 2 and len(existing) == 1:
        cross_idx = rng.randint(1, max(1, n_cats - 2))
        s0 = existing[0].values
        if s0[-1] > s0[0]:
            return [round(max(12.0, s0[i] + (cross_idx - i + 0.4) * rng.uniform(9.0, 15.0)), 1) for i in range(n_cats)]
        return [round(rng.uniform(30.0, 180.0), 1) for _ in range(n_cats)]

    cur, drift = rng.uniform(45.0, 130.0), rng.uniform(-10.0, 14.0)
    vals: list[float] = []
    for _ in range(n_cats):
        cur = max(15.0, cur + drift + rng.uniform(-8.0, 8.0))
        vals.append(round(cur, 1))
    return vals


def generate_dataset(
    dataset_id: str,
    seed: int,
    chart_type: ChartType,
    knobs: DifficultyKnobs,
) -> ChartDataset:
    rng = random.Random(seed)
    domain: Literal["finance", "sales", "health"] = rng.choice(["finance", "sales", "health"])
    tmpl = DOMAIN_TEMPLATES[domain]
    title, subtitle = rng.choice(tmpl["titles"]), rng.choice(tmpl["subtitles"])
    y_label, unit = rng.choice(tmpl["y_labels"])
    y2_label, y2_unit = rng.choice(tmpl["y2_labels"])

    is_time = chart_type in (ChartType.LINE, ChartType.MULTI_LINE, ChartType.DUAL_AXIS)
    is_pie = chart_type == ChartType.PIE_DONUT
    is_scatter = chart_type == ChartType.SCATTER

    if is_time:
        n_cats = rng.randint(5, 8)
        categories = (TIME_CATEGORIES_Q if rng.random() < 0.6 else TIME_CATEGORIES_M)[:n_cats]
        x_label = tmpl["x_label_time"]
    elif is_pie:
        n_cats = rng.randint(4, 6)
        cats_pool = list(tmpl["categories_cat"])
        rng.shuffle(cats_pool)
        categories, x_label = cats_pool[:n_cats], tmpl["x_label_cat"]
    elif is_scatter:
        n_cats = rng.randint(6, 10)
        categories = [f"P{i + 1}" for i in range(n_cats)]
        x_label = tmpl["x_label_scatter"]
    else:
        n_cats = rng.randint(4, 7)
        cats_pool = list(tmpl["categories_cat"])
        rng.shuffle(cats_pool)
        categories, x_label = cats_pool[:n_cats], tmpl["x_label_cat"]

    series_pool = list(tmpl["series_names"])
    rng.shuffle(series_pool)
    series_list: list[SeriesData] = []

    if is_pie:
        base_vals = [rng.uniform(12.0, 95.0) for _ in range(n_cats)]
        total = sum(base_vals)
        vals = [round((v / total) * 100.0, 1) for v in base_vals]
        vals[-1] = round(100.0 - sum(vals[:-1]), 1)
        if vals[-1] < 6.0:
            vals[0] = round(vals[0] - (8.0 - vals[-1]), 1)
            vals[-1] = 8.0
        series_list.append(SeriesData(name=y_label, values=vals, unit="%"))
        unit = "%"
    elif chart_type == ChartType.DUAL_AXIS:
        v1, v2 = rng.uniform(80.0, 180.0), rng.uniform(10.0, 28.0)
        t1 = rng.choice([-1, 1]) * rng.uniform(6.0, 15.0)
        t2 = rng.choice([-1, 1]) * rng.uniform(1.2, 3.5)
        s1_vals, s2_vals = [], []
        for _ in range(n_cats):
            v1 = max(25.0, v1 + t1 + rng.uniform(-10.0, 10.0))
            v2 = max(4.0, min(65.0, v2 + t2 + rng.uniform(-2.5, 2.5)))
            s1_vals.append(_round_val(v1, knobs.log_scale))
            s2_vals.append(round(v2, 1))
        series_list.append(SeriesData(name=f"{y_label} ({series_pool[0]})", values=s1_vals, axis="left", unit=unit))
        series_list.append(SeriesData(name=f"{y2_label} ({series_pool[1]})", values=s2_vals, axis="right", unit=y2_unit))
    elif is_scatter:
        for idx in range(knobs.num_series):
            x_vals = [round(rng.uniform(8.0, 92.0), 1) for _ in range(n_cats)]
            slope = rng.uniform(0.4, 1.4) * rng.choice([-1, 1])
            intercept = rng.uniform(35.0, 120.0)
            y_vals = []
            for xv in x_vals:
                raw = max(12.0, intercept + slope * (xv - 50.0) + rng.uniform(-16.0, 16.0))
                if knobs.log_scale:
                    raw = max(5.0, raw * (1.8 ** rng.uniform(0.0, 3.0)))
                y_vals.append(_round_val(raw, knobs.log_scale))
            series_list.append(SeriesData(name=series_pool[idx], values=y_vals, x_values=x_vals, unit=unit))
    else:
        for idx in range(knobs.num_series):
            if knobs.log_scale:
                vals = [_round_val(10.0 ** rng.uniform(0.8, 3.2), True) for _ in range(n_cats)]
            elif chart_type in (ChartType.LINE, ChartType.MULTI_LINE):
                vals = _generate_line_series(rng, idx, n_cats, knobs.num_series, series_list)
            else:
                scale_max = 180.0 if chart_type != ChartType.STACKED_BAR else 95.0
                vals = [round(rng.uniform(18.0, scale_max), 1) for _ in range(n_cats)]
            series_list.append(SeriesData(name=series_pool[idx], values=vals, unit=unit))

    return ChartDataset(
        dataset_id=dataset_id,
        seed=seed,
        domain=domain,
        title=title,
        subtitle=subtitle,
        x_label=x_label,
        y_label=y_label,
        y2_label=y2_label if chart_type == ChartType.DUAL_AXIS else None,
        unit=unit,
        y2_unit=y2_unit if chart_type == ChartType.DUAL_AXIS else None,
        categories=categories,
        series=series_list,
        chart_type=chart_type,
        is_donut=(is_pie and rng.random() < 0.5),
    )
