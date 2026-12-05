from __future__ import annotations

import matplotlib.ticker as mticker
import numpy as np

from .schemas import ChartDataset, ChartType, DifficultyKnobs

DISTINCT_PALETTE = [
    "#2563EB",
    "#DC2626",
    "#059669",
    "#D97706",
    "#7C3AED",
    "#0891B2",
    "#DB2777",
    "#4B5563",
]

SIMILAR_PALETTES = [
    ["#1E3A8A", "#1D4ED8", "#2563EB", "#3B82F6", "#0284C7", "#0EA5E9", "#0891B2", "#0D9488"],
    ["#7F1D1D", "#991B1B", "#B91C1C", "#DC2626", "#EA580C", "#D97706", "#CA8A04", "#E11D48"],
]

MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]


def draw_series(ax, dataset: ChartDataset, knobs: DifficultyKnobs, palette: list[str], x_idx: np.ndarray, base_font: float, tick_font: float):
    bar_patches_by_series: list[list] = [[] for _ in dataset.series]
    leg = None
    ax2 = None
    ct = dataset.chart_type

    if ct == ChartType.PIE_DONUT:
        vals = dataset.series[0].values
        colors = [palette[i % len(palette)] for i in range(len(vals))]
        wedgeprops = {"edgecolor": "#FFFFFF", "linewidth": 1.6}
        if dataset.is_donut:
            wedgeprops["width"] = 0.44
        wedges, _, _ = ax.pie(
            vals,
            labels=None if knobs.far_legend else dataset.categories,
            autopct=("%1.1f%%" if knobs.data_labels_on else ""),
            startangle=90,
            counterclock=False,
            colors=colors,
            wedgeprops=wedgeprops,
            pctdistance=0.76 if dataset.is_donut else 0.65,
            textprops={"fontsize": tick_font, "color": "#0F172A"},
        )
        ax.axis("equal")
        if knobs.far_legend:
            leg = ax.legend(
                wedges,
                dataset.categories,
                title=dataset.x_label,
                loc="center left",
                bbox_to_anchor=(1.02, 0.5),
                fontsize=tick_font,
                frameon=True,
            )
        return ax2, leg, bar_patches_by_series

    if ct == ChartType.BAR:
        bars = ax.bar(x_idx, dataset.series[0].values, width=0.56, color=palette[0], edgecolor="#0F172A", linewidth=0.4, zorder=3)
        bar_patches_by_series[0] = list(bars)
    elif ct == ChartType.GROUPED_BAR:
        n_s = len(dataset.series)
        bar_w = 0.78 / n_s
        for s_i, s in enumerate(dataset.series):
            offset = (s_i - (n_s - 1) / 2.0) * bar_w
            bars = ax.bar(
                x_idx + offset,
                s.values,
                width=bar_w * 0.92,
                color=palette[s_i % len(palette)],
                label=s.name,
                edgecolor="#0F172A",
                linewidth=0.3,
                zorder=3,
            )
            bar_patches_by_series[s_i] = list(bars)
    elif ct == ChartType.STACKED_BAR:
        bottom = np.zeros(len(dataset.categories), dtype=float)
        for s_i, s in enumerate(dataset.series):
            arr = np.array(s.values, dtype=float)
            bars = ax.bar(
                x_idx,
                arr,
                bottom=bottom,
                width=0.56,
                color=palette[s_i % len(palette)],
                label=s.name,
                edgecolor="#FFFFFF",
                linewidth=0.7,
                zorder=3,
            )
            bar_patches_by_series[s_i] = list(bars)
            bottom = bottom + arr
    elif ct in (ChartType.LINE, ChartType.MULTI_LINE):
        for s_i, s in enumerate(dataset.series):
            ax.plot(
                x_idx,
                s.values,
                color=palette[s_i % len(palette)],
                marker=MARKERS[s_i % len(MARKERS)],
                markersize=5.5 if not knobs.small_font else 4.2,
                linewidth=2.0,
                label=s.name,
                zorder=4,
            )
    elif ct == ChartType.DUAL_AXIS:
        s1, s2 = dataset.series[0], dataset.series[1]
        c1 = palette[0]
        c2 = palette[1] if not knobs.similar_palette else palette[5]
        ax.plot(x_idx, s1.values, color=c1, marker="o", markersize=5.5, linewidth=2.2, label=f"{s1.name} (Left)", zorder=4)
        ax.set_ylabel(f"{dataset.y_label} ({dataset.unit})", color=c1, fontsize=base_font, fontweight="bold")
        ax.tick_params(axis="y", labelcolor=c1, labelsize=tick_font)

        ax2 = ax.twinx()
        ax2.plot(x_idx, s2.values, color=c2, marker="s", linestyle="--", markersize=5.2, linewidth=2.0, label=f"{s2.name} (Right)", zorder=4)
        ax2.set_ylabel(f"{dataset.y2_label} ({dataset.y2_unit})", color=c2, fontsize=base_font, fontweight="bold")
        ax2.tick_params(axis="y", labelcolor=c2, labelsize=tick_font)
        ax2.spines["top"].set_visible(False)
    elif ct == ChartType.SCATTER:
        for s_i, s in enumerate(dataset.series):
            ax.scatter(
                s.x_values,
                s.values,
                color=palette[s_i % len(palette)],
                marker=MARKERS[s_i % len(MARKERS)],
                s=46 if not knobs.small_font else 32,
                alpha=0.88,
                edgecolors="#0F172A",
                linewidths=0.4,
                label=s.name,
                zorder=4,
            )

    if ct != ChartType.SCATTER:
        ax.set_xticks(x_idx)
        ax.set_xticklabels(dataset.categories)
    return ax2, leg, bar_patches_by_series


def configure_axes(
    ax,
    ax2,
    dataset: ChartDataset,
    knobs: DifficultyKnobs,
    x_idx: np.ndarray,
    bar_patches_by_series: list[list],
    base_font: float,
    tick_font: float,
):
    ct = dataset.chart_type
    ax.spines["top"].set_visible(False)
    if ct != ChartType.DUAL_AXIS:
        ax.spines["right"].set_visible(False)
        ax.set_ylabel(f"{dataset.y_label} ({dataset.unit})", fontsize=base_font, labelpad=6)
    ax.set_xlabel(dataset.x_label, fontsize=base_font, labelpad=6)

    if knobs.log_scale:
        ax.set_yscale("log")
        all_vals = [v for s in dataset.series for v in s.values if v > 0]
        ax.set_ylim(max(1.0, min(all_vals) * 0.65), max(all_vals) * 1.55)
        ax.yaxis.set_major_locator(mticker.LogLocator(base=10.0, subs=(1.0, 2.0, 5.0), numticks=10))
        ax.yaxis.set_major_formatter(mticker.ScalarFormatter())
        ax.yaxis.set_minor_formatter(mticker.NullFormatter())
    elif ct == ChartType.STACKED_BAR:
        totals = [sum(s.values[i] for s in dataset.series) for i in range(len(dataset.categories))]
        ax.set_ylim(0.0, max(totals) * 1.18)
    elif ct == ChartType.DUAL_AXIS and ax2 is not None:
        s1_vals, s2_vals = dataset.series[0].values, dataset.series[1].values
        if knobs.truncated_y_axis:
            span1 = max(s1_vals) - min(s1_vals)
            ax.set_ylim(max(0.0, min(s1_vals) - 0.18 * max(span1, 5.0)), max(s1_vals) + 0.18 * max(span1, 5.0))
        else:
            ax.set_ylim(0.0, max(s1_vals) * 1.18)
        ax2.set_ylim(0.0, max(s2_vals) * 1.22)
    else:
        all_vals = [v for s in dataset.series for v in s.values]
        vmin, vmax = min(all_vals), max(all_vals)
        span = max(vmax - vmin, 5.0)
        if knobs.truncated_y_axis:
            ax.set_ylim(max(1.0, vmin - 0.20 * span), vmax + 0.16 * span)
        else:
            ax.set_ylim(0.0, vmax * 1.18)

    if knobs.gridlines_on:
        ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#94A3B8", zorder=0)
        if ct == ChartType.SCATTER:
            ax.xaxis.grid(True, linestyle="--", alpha=0.35, color="#CBD5E1", zorder=0)
    else:
        ax.grid(False)

    ax.tick_params(axis="both", labelsize=tick_font)
    if knobs.rotated_labels and ct != ChartType.SCATTER:
        for tick_lbl in ax.get_xticklabels():
            tick_lbl.set_rotation(40)
            tick_lbl.set_horizontalalignment("right")

    if knobs.data_labels_on:
        _annotate_values(ax, dataset, x_idx, bar_patches_by_series, tick_font)

    if len(dataset.series) > 1 or ct == ChartType.DUAL_AXIS:
        if ct == ChartType.DUAL_AXIS and ax2 is not None:
            h1, l1 = ax.get_legend_handles_labels()
            h2, l2 = ax2.get_legend_handles_labels()
            handles, labels = h1 + h2, l1 + l2
        else:
            handles, labels = ax.get_legend_handles_labels()
        if knobs.far_legend:
            return ax.legend(
                handles,
                labels,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.22 if knobs.rotated_labels else -0.16),
                ncol=min(4, len(labels)),
                fontsize=tick_font,
                frameon=True,
                facecolor="#F8FAFC",
                edgecolor="#CBD5E1",
            )
        return ax.legend(
            handles,
            labels,
            loc="upper right",
            fontsize=tick_font,
            frameon=True,
            facecolor="#FFFFFF",
            framealpha=0.9,
            edgecolor="#CBD5E1",
        )
    return None


def _annotate_values(ax, dataset: ChartDataset, x_idx: np.ndarray, bar_patches_by_series: list[list], tick_font: float) -> None:
    ct = dataset.chart_type
    if ct in (ChartType.BAR, ChartType.GROUPED_BAR):
        for patches in bar_patches_by_series:
            for patch in patches:
                h = patch.get_height()
                ax.annotate(
                    f"{h:.1f}" if h % 1 else f"{int(h)}",
                    xy=(patch.get_x() + patch.get_width() / 2.0, h),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=max(6.0, tick_font - 1.2),
                    color="#0F172A",
                )
    elif ct == ChartType.STACKED_BAR:
        for patches in bar_patches_by_series:
            for patch in patches:
                h = patch.get_height()
                if h > 12.0:
                    ax.text(
                        patch.get_x() + patch.get_width() / 2.0,
                        patch.get_y() + h / 2.0,
                        f"{h:.0f}",
                        ha="center",
                        va="center",
                        fontsize=max(6.0, tick_font - 1.5),
                        color="#FFFFFF",
                        fontweight="bold",
                    )
    elif ct in (ChartType.LINE, ChartType.MULTI_LINE):
        for s in dataset.series:
            for xi, yv in zip(x_idx, s.values, strict=False):
                ax.annotate(
                    f"{yv:.1f}" if yv % 1 else f"{int(yv)}",
                    xy=(xi, yv),
                    xytext=(0, 5),
                    textcoords="offset points",
                    ha="center",
                    fontsize=max(6.0, tick_font - 1.2),
                    color="#0F172A",
                )
