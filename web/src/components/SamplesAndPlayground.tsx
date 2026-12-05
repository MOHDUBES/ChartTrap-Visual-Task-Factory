"use client";

import React, { useMemo, useState } from "react";
import Image from "next/image";
import { Search } from "lucide-react";
import type { TaskItem } from "@/types/charttrap";
import { resolveSampleImageSrc } from "@/lib/format";
import { PlaygroundPanel } from "./PlaygroundPanel";

export function SamplesAndPlayground({
  tasks,
  onSelectTask,
}: {
  tasks: TaskItem[];
  onSelectTask: (t: TaskItem) => void;
}) {
  const [chartFilter, setChartFilter] = useState<string>("all");
  const [qFilter, setQFilter] = useState<string>("all");
  const [tierFilter, setTierFilter] = useState<string>("all");
  const [pageSize, setPageSize] = useState<number>(12);

  const chartTypes = useMemo(
    () => ["all", ...Array.from(new Set(tasks.map((t) => t.chart_type))).sort()],
    [tasks]
  );
  const qTypes = useMemo(
    () => ["all", ...Array.from(new Set(tasks.map((t) => t.question_type))).sort()],
    [tasks]
  );

  const filtered = useMemo(
    () =>
      tasks.filter((t) => {
        if (chartFilter !== "all" && t.chart_type !== chartFilter) return false;
        if (qFilter !== "all" && t.question_type !== qFilter) return false;
        if (tierFilter !== "all" && t.knobs.difficulty_tier !== tierFilter) return false;
        return true;
      }),
    [tasks, chartFilter, qFilter, tierFilter]
  );

  return (
    <>
      <section id="samples" className="border-b border-border py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">
                04 · Verified Task Gallery
              </p>
              <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
                Inspect every chart, trap, and model prediction.
              </h2>
            </div>
            <div className="text-xs font-mono text-muted">
              Showing {Math.min(pageSize, filtered.length)} of {filtered.length} matching tasks
            </div>
          </div>

          <div className="mt-8 flex flex-wrap items-center gap-3 rounded-2xl border border-border bg-surface p-4">
            <Search className="h-4 w-4 text-muted" aria-hidden="true" />
            <label className="text-xs text-muted">
              Chart:
              <select
                value={chartFilter}
                onChange={(e) => setChartFilter(e.target.value)}
                className="ml-2 rounded-lg border border-border bg-surface2 px-2.5 py-1.5 text-xs text-ink"
              >
                {chartTypes.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-muted">
              Question:
              <select
                value={qFilter}
                onChange={(e) => setQFilter(e.target.value)}
                className="ml-2 rounded-lg border border-border bg-surface2 px-2.5 py-1.5 text-xs text-ink"
              >
                {qTypes.map((q) => (
                  <option key={q} value={q}>
                    {q}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-muted">
              Difficulty:
              <select
                value={tierFilter}
                onChange={(e) => setTierFilter(e.target.value)}
                className="ml-2 rounded-lg border border-border bg-surface2 px-2.5 py-1.5 text-xs text-ink"
              >
                <option value="all">all</option>
                <option value="easy">easy</option>
                <option value="medium">medium</option>
                <option value="hard">hard</option>
              </select>
            </label>
          </div>

          <div className="mt-8 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {filtered.slice(0, pageSize).map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => onSelectTask(t)}
                className="group flex flex-col rounded-2xl border border-border bg-surface p-4 text-left transition-all hover:-translate-y-0.5 hover:border-accent"
              >
                <span className="relative block overflow-hidden rounded-xl border border-border bg-white">
                  <Image
                    src={resolveSampleImageSrc(t.image_path)}
                    alt={`${t.chart_type} task ${t.id}`}
                    width={1000}
                    height={650}
                    className="h-48 w-full object-contain transition-transform duration-300 group-hover:scale-[1.02]"
                    loading="lazy"
                  />
                </span>
                <span className="mt-3 flex flex-wrap items-center justify-between gap-1 text-xs font-mono">
                  <span className="font-semibold text-accent">{t.id}</span>
                  <span className="rounded-full bg-surface2 px-2.5 py-0.5 text-muted">
                    {t.chart_type} · {t.question_type}
                  </span>
                </span>
                <span className="mt-2.5 line-clamp-2 block text-[15px] font-semibold leading-snug text-ink">
                  {t.question}
                </span>
                <span className="mt-auto flex items-center justify-between border-t border-border/70 pt-3 text-xs">
                  <span className="font-mono text-muted">
                    Gold: <strong className="text-ink">{t.answer_display}</strong>
                  </span>
                  <span className="rounded-full border border-border px-2.5 py-0.5 text-[11px] font-mono uppercase text-muted">
                    {t.knobs.difficulty_tier}
                  </span>
                </span>
              </button>
            ))}
          </div>

          {filtered.length > pageSize && (
            <div className="mt-8 text-center">
              <button
                type="button"
                onClick={() => setPageSize((s) => s + 12)}
                className="rounded-full border border-border bg-surface px-6 py-2.5 text-xs font-semibold text-ink hover:border-accent"
              >
                Load 12 More Tasks ({filtered.length - pageSize} remaining)
              </button>
            </div>
          )}
        </div>
      </section>

      <PlaygroundPanel tasks={tasks} />
    </>
  );
}
