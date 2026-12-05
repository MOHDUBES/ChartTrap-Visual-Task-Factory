from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def generate_figures(results: dict[str, Any], fig_dir: Path, knob_names: list[str]) -> None:
    models = results["meta"]["models"]
    if not models:
        return

    chart_types = results["meta"]["chart_types"]
    x = np.arange(len(chart_types))
    w = 0.78 / max(1, len(models))
    colors = ["#2563EB", "#D97706", "#DC2626", "#059669"]

    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=130)
    for i, m in enumerate(models):
        accs = [results["by_chart_type"][m].get(ct, {}).get("accuracy", 0.0) * 100.0 for ct in chart_types]
        ax.bar(x + (i - (len(models) - 1) / 2.0) * w, accs, width=w * 0.9, label=m, color=colors[i % len(colors)])
    ax.set_xticks(x)
    ax.set_xticklabels(chart_types, rotation=25, ha="right")
    ax.set_ylim(0, 105)
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("ChartTrap Accuracy by Chart Type" + (" (Dry-Run Mock)" if results["meta"]["is_dry_run"] else ""))
    ax.yaxis.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "accuracy_by_chart_type.png", dpi=130)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=130)
    xk = np.arange(len(knob_names))
    for i, m in enumerate(models):
        deltas = [results["by_knob"][m][k]["delta"] * 100.0 for k in knob_names]
        ax.bar(xk + (i - (len(models) - 1) / 2.0) * w, deltas, width=w * 0.9, label=m, color=colors[i % len(colors)])
    ax.axhline(0.0, color="#0F172A", linewidth=0.9)
    ax.set_xticks(xk)
    ax.set_xticklabels(knob_names, rotation=32, ha="right")
    ax.set_ylabel("Accuracy Delta (pp: Active - Inactive)")
    ax.set_title("Difficulty Knob Impact on Model Accuracy")
    ax.yaxis.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "accuracy_by_knob.png", dpi=130)
    plt.close(fig)

    qtypes = results["meta"]["question_types"]
    mat = np.zeros((len(models), len(qtypes)), dtype=float)
    for r_i, m in enumerate(models):
        for c_i, qt in enumerate(qtypes):
            mat[r_i, c_i] = results["by_question_type"][m].get(qt, {}).get("accuracy", 0.0) * 100.0
    fig, ax = plt.subplots(figsize=(12, 3.6 + 0.6 * len(models)), dpi=130)
    im = ax.imshow(mat, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(np.arange(len(qtypes)))
    ax.set_xticklabels(qtypes, rotation=30, ha="right")
    ax.set_yticks(np.arange(len(models)))
    ax.set_yticklabels(models)
    for r_i in range(len(models)):
        for c_i in range(len(qtypes)):
            val = mat[r_i, c_i]
            ax.text(c_i, r_i, f"{val:.0f}%", ha="center", va="center", color="#FFFFFF" if val > 55 else "#0F172A", fontsize=8)
    fig.colorbar(im, ax=ax, label="Accuracy (%)")
    ax.set_title("Accuracy Heatmap: Model vs. Question Type")
    fig.tight_layout()
    fig.savefig(fig_dir / "model_comparison_heatmap.png", dpi=130)
    plt.close(fig)


def write_markdown_report(results: dict[str, Any], report_path: Path) -> None:
    dry_note = " (**Includes Dry-Run Baselines**)" if results["meta"]["is_dry_run"] else ""
    pass_rate = results["validation"].get("pass_rate_pct", 0)
    accepted = results["validation"].get("accepted", 0)
    attempted = results["validation"].get("attempted", 0)

    lines = [
        f"# ChartTrap Evaluation Report{dry_note}",
        "",
        f"- **Total Verified Tasks**: {results['meta']['total_tasks']}",
        f"- **Models Evaluated**: {', '.join(results['meta']['models'])}",
        f"- **Validation Pass Rate**: {pass_rate}% ({accepted}/{attempted} candidates)",
        "",
        "## Leaderboard (with 95% Wilson CI)",
        "",
        "| Model | Provider | Accuracy | 95% CI | Correct / N | Avg Latency (ms) | Cost (USD) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in results["leaderboard"]:
        lines.append(
            f"| {row['model']} | {row['provider']} | {row['accuracy'] * 100:.1f}% | "
            f"[{row['ci_low'] * 100:.1f}%, {row['ci_high'] * 100:.1f}%] | "
            f"{row['correct']}/{row['n']} | {row['avg_latency_ms']} | ${row['cost_usd']:.4f} |"
        )

    lines += ["", "## Accuracy by Chart Type", ""]
    cts, models = results["meta"]["chart_types"], results["meta"]["models"]
    lines.append("| Chart Type | " + " | ".join(models) + " |")
    lines.append("|---|" + "|".join(["---:"] * len(models)) + "|")
    for ct in cts:
        cells = [
            f"{st['accuracy'] * 100:.1f}% (n={st['n']})" if (st := results["by_chart_type"][m].get(ct)) else "—"
            for m in models
        ]
        lines.append(f"| {ct} | " + " | ".join(cells) + " |")

    lines += ["", "## Validation Rejection Breakdown", ""]
    rej = results["validation"].get("rejection_reasons", {})
    if rej:
        for reason, cnt in sorted(rej.items(), key=lambda kv: kv[1], reverse=True):
            lines.append(f"- `{reason}`: {cnt}")
    else:
        lines.append("- No rejections recorded.")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
