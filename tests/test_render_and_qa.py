from __future__ import annotations

import random
from pathlib import Path

from charttrap.config import load_config
from charttrap.data_gen import generate_dataset, sample_knobs
from charttrap.qa_gen import SUPPORTED_QUESTIONS, generate_qa_candidate
from charttrap.render import render_chart
from charttrap.schemas import AnswerType, ChartType, QuestionType


def test_render_all_chart_types(tmp_path: Path) -> None:
    cfg = load_config()
    for i, ct in enumerate(ChartType):
        rng = random.Random(100 + i)
        knobs = sample_knobs(rng, ct, cfg)
        ds = generate_dataset(f"test_{ct.value}", 100 + i, ct, knobs)
        img_path = tmp_path / f"{ct.value}.png"
        spec_path = tmp_path / f"{ct.value}.render_spec.json"
        spec = render_chart(ds, knobs, img_path, spec_path, cfg)

        assert img_path.exists()
        assert spec_path.exists()
        assert spec.width_px == cfg.render.width_px
        assert spec.height_px == cfg.render.height_px
        assert len(spec.series_specs) == len(ds.series)


def test_qa_generation_all_question_types() -> None:
    cfg = load_config()
    seen_qtypes: set[QuestionType] = set()
    for i, ct in enumerate(ChartType):
        for qt in SUPPORTED_QUESTIONS[ct]:
            rng = random.Random(500 + i)
            knobs = sample_knobs(rng, ct, cfg)
            ds = generate_dataset(f"qa_{ct.value}", 500 + i, ct, knobs)
            qa = generate_qa_candidate(ds, cfg, 500 + i, preferred_qtype=qt)
            seen_qtypes.add(qa.question_type)
            assert qa.question
            assert qa.answer_display
            if qa.answer_type == AnswerType.NUMERIC and qt != QuestionType.COUNT_ABOVE_THRESHOLD:
                assert qa.tolerance >= 0.02
            if qa.answer_type in (AnswerType.STRING, AnswerType.RANK_LIST):
                assert qa.tolerance == 0.0

    # All 11 question types covered across chart types
    assert len(seen_qtypes) == len(QuestionType)
