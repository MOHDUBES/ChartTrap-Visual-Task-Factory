from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analysis import run_analysis
from .config import load_config
from .pipeline import cmd_eval, cmd_generate, cmd_validate, load_tasks, sync_web_assets
from .schemas import EvalPrediction

__all__ = ["build_parser", "cmd_eval", "cmd_generate", "cmd_validate", "load_tasks", "main", "sync_web_assets"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="charttrap", description="ChartTrap Visual Task Factory CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--config", type=str, default=None, help="Path to YAML config file")
        p.add_argument("--samples-dir", type=str, default=None, help="Directory for generated sample tasks")
        p.add_argument("--output-dir", type=str, default=None, help="Directory for evaluation outputs")

    p_gen = sub.add_parser("generate", help="Generate and verify synthetic chart tasks")
    add_common(p_gen)
    p_gen.add_argument("--n", type=int, default=None, help="Number of verified tasks to generate")
    p_gen.add_argument("--seed", type=int, default=None, help="Random seed")

    p_val = sub.add_parser("validate", help="Independently validate generated tasks & export spot-check CSV")
    add_common(p_val)

    p_eval = sub.add_parser("eval", help="Run model evaluation on generated tasks")
    add_common(p_eval)
    p_eval.add_argument("--models", nargs="+", default=None, help="Model identifiers to evaluate")
    p_eval.add_argument("--dry-run", action="store_true", help="Use deterministic offline mock models")
    p_eval.add_argument("--limit", type=int, default=None, help="Evaluate only the first N tasks")
    p_eval.add_argument("--concurrency", type=int, default=None, help="Max concurrent API requests")
    p_eval.add_argument("--append", action="store_true", help="Merge new predictions with existing predictions.json")

    p_ana = sub.add_parser("analyze", help="Analyze predictions and generate results.json, figures, report.md")
    add_common(p_ana)

    p_all = sub.add_parser("all", help="Run generate -> validate -> eval -> analyze end-to-end")
    add_common(p_all)
    p_all.add_argument("--n", type=int, default=None, help="Number of verified tasks to generate")
    p_all.add_argument("--seed", type=int, default=None, help="Random seed")
    p_all.add_argument("--models", nargs="+", default=None, help="Model identifiers to evaluate")
    p_all.add_argument("--dry-run", action="store_true", help="Use deterministic offline mock models")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config)

    samples_dir = Path(args.samples_dir or cfg.samples_dir)
    output_dir = Path(args.output_dir or cfg.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.command == "generate":
        n = args.n if args.n is not None else cfg.num_tasks
        seed = args.seed if args.seed is not None else cfg.seed
        tasks, stats = cmd_generate(n, seed, cfg, samples_dir, output_dir)
        print(f"Generated {len(tasks)} verified tasks ({stats['attempted']} attempted, pass rate {stats['pass_rate_pct']}%).")
        return 0

    if args.command == "validate":
        summary = cmd_validate(cfg, samples_dir, output_dir)
        print(
            f"Validated {summary['validated_tasks']} tasks: "
            f"spec_rederivation={summary['spec_rederivation_passed']}/{summary['validated_tasks']}, "
            f"pixel_check={summary['pixel_passed_count']}/{summary['pixel_checked_count']}."
        )
        return 0

    if args.command == "eval":
        tasks = load_tasks(samples_dir)
        models = args.models or cfg.eval.default_models
        preds = cmd_eval(
            tasks,
            models,
            cfg,
            output_dir,
            dry_run=args.dry_run,
            limit=args.limit,
            concurrency=args.concurrency,
            append=args.append,
        )
        print(f"Evaluated {len(tasks[:args.limit] if args.limit else tasks)} tasks across {len(models)} model(s) -> {len(preds)} predictions.")
        return 0

    if args.command == "analyze":
        tasks = load_tasks(samples_dir)
        preds_raw = json.loads((output_dir / "predictions.json").read_text(encoding="utf-8"))
        preds = [EvalPrediction.model_validate(p) for p in preds_raw]
        v_stats_path = output_dir / "validation_stats.json"
        v_stats = json.loads(v_stats_path.read_text(encoding="utf-8")) if v_stats_path.exists() else {}
        res = run_analysis(tasks, preds, v_stats, output_dir=output_dir)
        sync_web_assets(samples_dir, output_dir)
        print(f"Analysis complete: {output_dir / 'results.json'} ({len(res['leaderboard'])} models).")
        return 0

    if args.command == "all":
        n = args.n if args.n is not None else cfg.num_tasks
        seed = args.seed if args.seed is not None else cfg.seed
        models = args.models or cfg.eval.default_models
        tasks, stats = cmd_generate(n, seed, cfg, samples_dir, output_dir)
        val_summary = cmd_validate(cfg, samples_dir, output_dir)
        preds = cmd_eval(tasks, models, cfg, output_dir, dry_run=args.dry_run)
        res = run_analysis(tasks, preds, val_summary, output_dir=output_dir)
        sync_web_assets(samples_dir, output_dir)
        print(
            f"[ALL COMPLETE] {len(tasks)} tasks | pass_rate={stats['pass_rate_pct']}% | "
            f"pixel_ok={val_summary['pixel_passed_count']}/{val_summary['pixel_checked_count']} | "
            f"models={len(res['leaderboard'])}"
        )
        return 0

    return 1
