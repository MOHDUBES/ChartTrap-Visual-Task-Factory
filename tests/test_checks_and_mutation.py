from __future__ import annotations

import csv
import random
from pathlib import Path

import cv2
import numpy as np

from charttrap.checks import (
    ambiguity_filter,
    export_spot_check_csv,
    pixel_verify_chart,
    sufficiency_check,
    validate_task,
)
from charttrap.config import load_config
from charttrap.data_gen import generate_dataset, sample_knobs
from charttrap.qa_gen import generate_qa_candidate
from charttrap.render import render_chart
from charttrap.schemas import ChartType, QuestionType, TaskRecord


def _make_clean_bar_task(tmp_path: Path, seed: int = 9001):
    cfg = load_config()
    knobs = sample_knobs(
        random.Random(seed),
        ChartType.BAR,
        cfg,
        force_knobs={
            "truncated_y_axis": False,
            "log_scale": False,
            "noise_blur_jpeg": False,
            "gridlines_on": True,
            "data_labels_on": True,
        },
    )
    ds = generate_dataset("mut_bar", seed, ChartType.BAR, knobs)
    # Ensure distinct, non-tied values
    ds.series[0].values = [40.0, 85.0, 120.0, 62.0, 155.0, 98.0, 140.0][: len(ds.categories)]
    qa = generate_qa_candidate(ds, cfg, seed, preferred_qtype=QuestionType.VALUE_READ)
    img_path = tmp_path / "mut_bar.png"
    spec_path = tmp_path / "mut_bar.render_spec.json"
    spec = render_chart(ds, knobs, img_path, spec_path, cfg)
    return cfg, ds, spec, qa


def test_clean_bar_passes_all_validators(tmp_path: Path) -> None:
    cfg, ds, spec, qa = _make_clean_bar_task(tmp_path)
    ver = validate_task(ds, spec, qa, cfg)
    assert ver.sufficiency_passed is True
    assert ver.ambiguity_passed is True
    assert ver.spec_rederivation_passed is True
    assert ver.pixel_check_applicable is True
    assert ver.pixel_check_passed is True


def test_mutation_corrupted_answer_caught_by_rederivation(tmp_path: Path) -> None:
    cfg, ds, spec, qa = _make_clean_bar_task(tmp_path)
    bad_qa = qa.model_copy(update={"answer": float(qa.answer) * 1.25})
    ver = validate_task(ds, spec, bad_qa, cfg)
    assert ver.spec_rederivation_passed is False


def test_mutation_corrupted_bar_image_caught_by_pixel_check(tmp_path: Path) -> None:
    cfg, _ds, spec, _qa = _make_clean_bar_task(tmp_path)
    # Deliberately paint white over the top 45% of the first bar in the PNG
    img = cv2.imread(spec.image_path)
    assert img is not None
    x0, y0, x1, y1 = spec.series_specs[0].bar_boxes_px[0]
    cut_y = int(y0 + 0.45 * (y1 - y0))
    img[max(0, int(y0) - 2) : cut_y, int(x0) - 2 : int(x1) + 2] = 255
    cv2.imwrite(spec.image_path, img)

    app, passed, _err, _ = pixel_verify_chart(spec, cfg)
    assert app is True
    assert passed is False


def test_mutation_blank_image_caught_by_sufficiency(tmp_path: Path) -> None:
    cfg, ds, spec, qa = _make_clean_bar_task(tmp_path)
    blank = np.full((spec.height_px, spec.width_px, 3), 255, dtype=np.uint8)
    cv2.imwrite(spec.image_path, blank)
    ok, reasons = sufficiency_check(ds, spec, qa, cfg)
    assert ok is False
    assert any("blank" in r.lower() for r in reasons)


def test_mutation_crowded_ticks_caught_by_sufficiency(tmp_path: Path) -> None:
    cfg, ds, spec, qa = _make_clean_bar_task(tmp_path)
    bad_spec = spec.model_copy(update={"y_tick_positions_px": [100.0, 103.0, 106.0]})
    ok, reasons = sufficiency_check(ds, bad_spec, qa, cfg)
    assert ok is False
    assert any("crowded" in r.lower() for r in reasons)


def test_mutation_near_tie_caught_by_ambiguity_filter(tmp_path: Path) -> None:
    cfg, ds, spec, _ = _make_clean_bar_task(tmp_path)
    # Corrupt dataset so top-2 values are within 1%
    ds_tie = ds.model_copy(deep=True)
    ds_tie.series[0].values = [100.0, 99.5, 40.0, 30.0, 20.0, 15.0, 10.0][: len(ds.categories)]
    qa_argmax = generate_qa_candidate(ds_tie, cfg, 42, preferred_qtype=QuestionType.ARGMAX)
    ok, reasons = ambiguity_filter(ds_tie, spec, qa_argmax, cfg)
    assert ok is False
    assert any("near-tie" in r.lower() for r in reasons)


def test_mutation_pie_without_labels_value_read_caught(tmp_path: Path) -> None:
    cfg = load_config()
    knobs = sample_knobs(
        random.Random(11),
        ChartType.PIE_DONUT,
        cfg,
        force_knobs={"data_labels_on": False},
    )
    ds = generate_dataset("mut_pie", 11, ChartType.PIE_DONUT, knobs)
    qa = generate_qa_candidate(ds, cfg, 11, preferred_qtype=QuestionType.VALUE_READ)
    spec = render_chart(ds, knobs, tmp_path / "pie.png", tmp_path / "pie.spec.json", cfg)
    ok, reasons = sufficiency_check(ds, spec, qa, cfg)
    assert ok is False
    assert any("data labels" in r.lower() for r in reasons)


def test_spot_check_csv_export(tmp_path: Path) -> None:
    cfg, ds, spec, qa = _make_clean_bar_task(tmp_path)
    ver = validate_task(ds, spec, qa, cfg)
    task = TaskRecord(
        id="ct_0001",
        seed=9001,
        image_path=spec.image_path,
        render_spec_path=str(tmp_path / "mut_bar.render_spec.json"),
        domain=ds.domain,
        chart_type=ds.chart_type,
        question_type=qa.question_type,
        question=qa.question,
        answer=qa.answer,
        answer_display=qa.answer_display,
        answer_type=qa.answer_type,
        tolerance=qa.tolerance,
        tolerance_abs_floor=qa.tolerance_abs_floor,
        target_series=qa.target_series,
        target_categories=qa.target_categories,
        metadata=qa.metadata,
        knobs=spec.knobs,
        verification=ver,
        visual_trap_note="Test note",
    )
    out_csv = export_spot_check_csv([task], tmp_path / "spot.csv", sample_size=10, seed=42)
    rows = list(csv.DictReader(out_csv.open("r", encoding="utf-8")))
    assert len(rows) == 1
    assert rows[0]["id"] == "ct_0001"
    assert "human_verified_ok" in rows[0]
