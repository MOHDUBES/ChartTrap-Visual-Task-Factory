from __future__ import annotations

import json
from pathlib import Path

import pytest

from charttrap.analysis import run_analysis, wilson_ci
from charttrap.checks import answers_match
from charttrap.cli import cmd_eval, cmd_generate, cmd_validate
from charttrap.config import load_config
from charttrap.eval import (
    GoogleAdapter,
    create_adapter,
    evaluate_tasks,
    parse_model_answer,
)
from charttrap.schemas import AnswerType


def test_parse_model_answer_and_tolerance() -> None:
    v, err = parse_model_answer('{"answer": "$1,250.5"}', AnswerType.NUMERIC)
    assert err is None
    assert v == 1250.5
    assert answers_match(1270.0, 1250.5, AnswerType.NUMERIC, 0.02, 0.5) is True
    assert answers_match(1310.0, 1250.5, AnswerType.NUMERIC, 0.02, 0.5) is False

    r, err2 = parse_model_answer("A > B > C", AnswerType.RANK_LIST)
    assert err2 is None
    assert r == ["A", "B", "C"]
    assert answers_match(r, ["a", "b", "c"], AnswerType.RANK_LIST, 0.0, 0.0) is True

    s, err3 = parse_model_answer("<answer>Q3 '24</answer>", AnswerType.STRING)
    assert err3 is None
    assert s == "Q3 '24"


def test_missing_api_keys_raise_env_error(monkeypatch: pytest.MonkeyPatch) -> None:
    cfg = load_config()
    for var in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(var, raising=False)

    with pytest.raises(EnvironmentError):
        create_adapter("claude-3-5-sonnet-20241022", cfg)
    with pytest.raises(EnvironmentError):
        create_adapter("gpt-4o", cfg)
    with pytest.raises(EnvironmentError):
        create_adapter("gemini-2.5-flash", cfg)


def test_wilson_ci_bounds() -> None:
    acc, lo, hi = wilson_ci(80, 100)
    assert acc == 0.8
    assert 0.70 < lo < acc < hi < 0.90


def test_end_to_end_dry_run_and_analysis(tmp_path: Path) -> None:
    cfg = load_config()
    cfg.eval.cache_path = str(tmp_path / "eval_cache.json")
    samples_dir = tmp_path / "samples"
    out_dir = tmp_path / "outputs"

    tasks, stats = cmd_generate(8, 42, cfg, samples_dir, out_dir)
    assert len(tasks) == 8
    assert stats["accepted"] == 8

    val_summary = cmd_validate(cfg, samples_dir, out_dir)
    assert val_summary["spec_rederivation_passed"] == 8

    preds = evaluate_tasks(tasks, ["dry-run-strong", "dry-run-weak"], cfg, dry_run=True, use_cache=True)
    assert len(preds) == 16
    assert all(p.is_dry_run for p in preds)

    # Verify cache hit on second run
    preds_cached = evaluate_tasks(tasks, ["dry-run-strong"], cfg, dry_run=True, use_cache=True)
    assert all(p.cached for p in preds_cached)

    run_analysis(tasks, preds, val_summary, output_dir=out_dir)
    assert (out_dir / "results.json").exists()
    assert (out_dir / "report.md").exists()
    assert (out_dir / "figures" / "accuracy_by_chart_type.png").exists()
    assert (out_dir / "figures" / "accuracy_by_knob.png").exists()
    assert (out_dir / "figures" / "model_comparison_heatmap.png").exists()

    loaded = json.loads((out_dir / "results.json").read_text(encoding="utf-8"))
    assert loaded["meta"]["total_tasks"] == 8
    assert len(loaded["leaderboard"]) == 2


def test_google_adapter_and_eval_limit_append(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    cfg = load_config()
    adapter = create_adapter("gemini-2.5-flash", cfg)
    assert isinstance(adapter, GoogleAdapter)
    assert adapter.api_key == "test-key-not-real"

    cfg.eval.cache_path = str(tmp_path / "cache.json")
    samples_dir = tmp_path / "samples"
    out_dir = tmp_path / "outputs"
    tasks, _ = cmd_generate(4, 99, cfg, samples_dir, out_dir)

    p1 = cmd_eval(tasks, ["dry-run-strong"], cfg, out_dir, dry_run=True, limit=2, append=False)
    assert len(p1) == 2

    p2 = cmd_eval(tasks, ["dry-run-mid"], cfg, out_dir, dry_run=True, limit=2, append=True)
    assert len(p2) == 4
    assert {p.model for p in p2} == {"dry-run-strong", "dry-run-mid"}
