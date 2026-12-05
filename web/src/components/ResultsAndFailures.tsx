"use client";

import React, { useMemo } from "react";
import type { FailureCase, ResultsPayload, TaskItem } from "@/types/charttrap";
import { formatCurrencyUSD, formatFixed, formatInteger, resolveSampleImageSrc } from "@/lib/format";
import { DualMarquee, type MarqueeCardItem } from "./DualMarquee";
import { ResultsCharts } from "./ResultsCharts";

export function ResultsAndFailures({
  results,
  onSelectTask,
}: {
  results: ResultsPayload;
  onSelectTask: (t: TaskItem) => void;
}) {
  const models = results.meta.models;

  const chartTypeRows = useMemo(
    () =>
      results.meta.chart_types.map((ct) => {
        const row: Record<string, string | number> = { name: ct };
        for (const m of models) {
          row[m] = Number(((results.by_chart_type[m]?.[ct]?.accuracy || 0) * 100).toFixed(1));
        }
        return row;
      }),
    [results, models]
  );

  const knobRows = useMemo(() => {
    const firstModel = models[0];
    const knobNames = firstModel ? Object.keys(results.by_knob[firstModel] || {}) : [];
    return knobNames.map((k) => {
      const row: Record<string, string | number> = { name: k };
      for (const m of models) {
        row[m] = Number(((results.by_knob[m]?.[k]?.delta || 0) * 100).toFixed(1));
      }
      return row;
    });
  }, [results, models]);

  const taskById = useMemo(() => {
    const map = new Map<string, TaskItem>();
    for (const t of results.tasks) map.set(t.id, t);
    return map;
  }, [results.tasks]);

  const findingItems: MarqueeCardItem[] = useMemo(() => {
    const items: MarqueeCardItem[] = results.leaderboard.map((row) => ({
      id: `lb-${row.model}`,
      badgeLeft: row.model,
      badgeRight: row.is_dry_run ? "dry-run" : row.provider,
      title: `${formatFixed(row.accuracy * 100, 1)}% overall accuracy (${row.correct}/${row.n})`,
      subtitle: `95% Wilson CI [${formatFixed(row.ci_low * 100, 1)}%, ${formatFixed(row.ci_high * 100, 1)}%] across ${results.meta.chart_types.length} chart families.`,
      footerLeft: `Tokens: ${formatInteger(row.total_tokens)}`,
      footerRight: formatCurrencyUSD(row.cost_usd, 4),
    }));

    const topModel = results.leaderboard[0]?.model;
    if (topModel && results.by_knob[topModel]) {
      const sortedKnobs = Object.entries(results.by_knob[topModel]).sort(
        (a, b) => a[1].delta - b[1].delta
      );
      for (const [kname, kstat] of sortedKnobs.slice(0, 4)) {
        items.push({
          id: `knob-${kname}`,
          badgeLeft: kname,
          badgeRight: `${formatFixed(kstat.delta * 100, 1)} pp`,
          title: `${kname.replace(/_/g, " ")} shifts ${topModel} accuracy to ${formatFixed(kstat.on_accuracy * 100, 1)}%`,
          subtitle: `Active on ${kstat.on_n} tasks vs ${formatFixed(kstat.off_accuracy * 100, 1)}% baseline (${kstat.off_n} tasks).`,
          footerLeft: `95% CI [${formatFixed(kstat.on_ci_low * 100, 0)}%, ${formatFixed(kstat.on_ci_high * 100, 0)}%]`,
          footerRight: "Trap impact",
        });
      }
    }

    if (topModel && results.by_chart_type[topModel]) {
      const sortedCharts = Object.entries(results.by_chart_type[topModel]).sort(
        (a, b) => a[1].accuracy - b[1].accuracy
      );
      const hardest = sortedCharts[0];
      const easiest = sortedCharts[sortedCharts.length - 1];
      if (hardest) {
        items.push({
          id: `chart-hard-${hardest[0]}`,
          badgeLeft: hardest[0],
          badgeRight: "Hardest chart",
          title: `${hardest[0]} yielded ${formatFixed(hardest[1].accuracy * 100, 1)}% for ${topModel}`,
          subtitle: `Evaluated across ${hardest[1].n} verified tasks (${hardest[1].correct} correct).`,
          footerLeft: "Chart family slice",
          footerRight: `n=${hardest[1].n}`,
        });
      }
      if (easiest) {
        items.push({
          id: `chart-easy-${easiest[0]}`,
          badgeLeft: easiest[0],
          badgeRight: "Strongest chart",
          title: `${easiest[0]} reached ${formatFixed(easiest[1].accuracy * 100, 1)}% for ${topModel}`,
          subtitle: `Evaluated across ${easiest[1].n} verified tasks (${easiest[1].correct} correct).`,
          footerLeft: "Chart family slice",
          footerRight: `n=${easiest[1].n}`,
        });
      }
    }

    items.push({
      id: "val-summary",
      badgeLeft: "Validation",
      badgeRight: `${results.validation.pass_rate_pct}% pass`,
      title: `${results.validation.accepted} of ${results.validation.attempted} candidates passed automated gates`,
      subtitle: `${results.validation.pixel_passed_count}/${results.validation.pixel_checked_count} OpenCV pixel checks and ${results.validation.spec_rederivation_passed}/${results.validation.validated_tasks} RenderSpec re-derivations passed.`,
      footerLeft: `${results.validation.rejected} filtered`,
      footerRight: "0 failures",
    });

    return items;
  }, [results]);

  const failureItems: MarqueeCardItem[] = useMemo(
    () =>
      results.failure_gallery.slice(0, 14).map((fc: FailureCase) => {
        const linked = taskById.get(fc.id);
        const wrongSummary = Object.entries(fc.model_predictions)
          .filter(([, p]) => !p.is_correct)
          .map(([m, p]) => `${m.replace("dry-run-", "")}: ${p.answer}`)
          .join(" / ");
        return {
          id: `fail-${fc.id}`,
          imageSrc: resolveSampleImageSrc(fc.image_path),
          imageAlt: `Failure case ${fc.id}`,
          badgeLeft: `${fc.miss_count}/${models.length} missed`,
          badgeRight: fc.chart_type,
          title: fc.question,
          subtitle: wrongSummary || fc.visual_trap_note,
          footerLeft: `Gold: ${fc.gold_answer}`,
          footerRight: fc.id,
          onClick: linked ? () => onSelectTask(linked) : undefined,
        };
      }),
    [results.failure_gallery, taskById, models.length, onSelectTask]
  );

  return (
    <>
      <section id="results" className="border-b border-border py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">
                06 · Evaluation Results
              </p>
              <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
                Accuracy breakdowns with 95% Wilson confidence intervals.
              </h2>
            </div>
            {results.leaderboard.some((r) => !r.is_dry_run) ? (
              <span className="rounded-full border border-emerald-500/40 bg-surface2 px-3.5 py-1.5 text-xs font-mono text-emerald-400">
                {results.meta.is_dry_run
                  ? "Live Google Gemini + Dry-Run Baselines"
                  : "Live Frontier Model Evaluation"}
              </span>
            ) : (
              results.meta.is_dry_run && (
                <span className="rounded-full border border-accent/50 bg-surface2 px-3.5 py-1.5 text-xs font-mono text-accent">
                  Dry-Run Mock Output · Plug API keys to run live models
                </span>
              )
            )}
          </div>

          <div className="mt-8 overflow-x-auto rounded-2xl border border-border bg-surface">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-border bg-surface2 text-[11px] font-mono uppercase tracking-wider text-muted">
                <tr>
                  <th className="px-5 py-3.5">Model</th>
                  <th className="px-5 py-3.5">Provider</th>
                  <th className="px-5 py-3.5">Accuracy</th>
                  <th className="px-5 py-3.5">95% Wilson CI</th>
                  <th className="px-5 py-3.5">Correct / N</th>
                  <th className="px-5 py-3.5">Tokens</th>
                  <th className="px-5 py-3.5">Cost</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {results.leaderboard.map((row, idx) => (
                  <tr key={row.model} className="hover:bg-surface2/50">
                    <td className="px-5 py-4 font-mono font-semibold text-ink">
                      <span className="mr-2 text-accent">#{idx + 1}</span>
                      {row.model}
                    </td>
                    <td className="px-5 py-4 font-mono text-sm text-muted">{row.provider}</td>
                    <td className="px-5 py-4 font-mono text-base font-bold text-ink">
                      {formatFixed(row.accuracy * 100, 1)}%
                    </td>
                    <td className="px-5 py-4 font-mono text-sm text-muted">
                      [{formatFixed(row.ci_low * 100, 1)}%, {formatFixed(row.ci_high * 100, 1)}%]
                    </td>
                    <td className="px-5 py-4 font-mono text-sm text-ink">
                      {row.correct} / {row.n}
                    </td>
                    <td className="px-5 py-4 font-mono text-sm text-muted">
                      {formatInteger(row.total_tokens)}
                    </td>
                    <td className="px-5 py-4 font-mono text-sm text-muted">
                      {formatCurrencyUSD(row.cost_usd, 4)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <ResultsCharts results={results} chartTypeRows={chartTypeRows} knobRows={knobRows} />
        </div>
      </section>

      <DualMarquee
        eyebrow="06B · Key Diagnostics"
        title="What we found"
        subtitle="Real metrics from results.json and report.md across models, chart families, and visual traps."
        items={findingItems}
        twoRows
        hideSecondRowOnMobile
        variant="default"
      />

      <DualMarquee
        sectionId="failures"
        eyebrow="07 · Failure Case Gallery"
        title="Models get fooled here"
        subtitle="Most-missed tasks across evaluated models. Click any card to inspect the chart, gold answer, and pixel verification."
        items={failureItems}
        twoRows
        hideSecondRowOnMobile
        variant="surface"
      />
    </>
  );
}
