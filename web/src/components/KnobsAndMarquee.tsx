"use client";

import React, { useMemo, useState } from "react";
import Image from "next/image";
import type { TaskItem } from "@/types/charttrap";
import { formatInteger, resolveSampleImageSrc } from "@/lib/format";
import { KNOB_CATEGORIES, KNOB_DEFS, type KnobCategory } from "@/lib/knobDefs";
import { Carousel3D, type Carousel3DItem } from "./Carousel3D";
import { DualMarquee, type MarqueeCardItem } from "./DualMarquee";

export function KnobsAndMarquee({
  tasks,
  onSelectTask,
}: {
  tasks: TaskItem[];
  onSelectTask: (t: TaskItem) => void;
}) {
  const [activeCat, setActiveCat] = useState<KnobCategory>("All");
  const [selectedKnobId, setSelectedKnobId] = useState<string>("truncated_y_axis");

  const filteredKnobs = useMemo(
    () => (activeCat === "All" ? KNOB_DEFS : KNOB_DEFS.filter((k) => k.category === activeCat)),
    [activeCat]
  );

  const selectedKnob = useMemo(
    () => filteredKnobs.find((k) => k.id === selectedKnobId) || filteredKnobs[0] || KNOB_DEFS[0],
    [filteredKnobs, selectedKnobId]
  );

  const knobCarouselItems: Carousel3DItem[] = useMemo(
    () =>
      filteredKnobs.map((k, idx) => {
        const count = tasks.filter(k.match).length;
        return {
          id: k.id,
          badge: `0${idx + 1}`.slice(-2),
          tag: `${k.category} · ${formatInteger(count)} tasks`,
          title: k.title,
          description: k.description,
        };
      }),
    [filteredKnobs, tasks]
  );

  const baselineTask = useMemo(() => {
    return (
      tasks.find((t) => t.knobs.difficulty_tier === "easy" && !selectedKnob.match(t)) ||
      tasks.find((t) => !selectedKnob.match(t)) ||
      tasks[0]
    );
  }, [tasks, selectedKnob]);

  const trapTask = useMemo(() => {
    return (
      tasks.find((t) => selectedKnob.match(t) && t.chart_type === baselineTask?.chart_type) ||
      tasks.find((t) => selectedKnob.match(t)) ||
      tasks[1] ||
      tasks[0]
    );
  }, [tasks, selectedKnob, baselineTask]);

  const sampleMarqueeItems: MarqueeCardItem[] = useMemo(
    () =>
      tasks.slice(0, 16).map((t) => ({
        id: t.id,
        imageSrc: resolveSampleImageSrc(t.image_path),
        imageAlt: `${t.chart_type} sample ${t.id}`,
        badgeLeft: t.chart_type,
        badgeRight: t.question_type,
        title: t.question,
        footerLeft: `Gold: ${t.answer_display}`,
        footerRight: `${t.id} · ${t.knobs.difficulty_tier}`,
        onClick: () => onSelectTask(t),
      })),
    [tasks, onSelectTask]
  );

  return (
    <>
      <section id="knobs" className="border-b border-border py-20 overflow-x-clip">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
            <div className="max-w-2xl">
              <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">
                03 · Difficulty Knobs
              </p>
              <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
                Eleven controlled visual traps, logged per task.
              </h2>
            </div>

            <div
              role="tablist"
              aria-label="Filter difficulty knobs"
              className="flex flex-wrap gap-2"
            >
              {KNOB_CATEGORIES.map((cat) => (
                <button
                  key={cat}
                  role="tab"
                  aria-selected={activeCat === cat}
                  type="button"
                  onClick={() => {
                    setActiveCat(cat);
                    const nextList =
                      cat === "All" ? KNOB_DEFS : KNOB_DEFS.filter((k) => k.category === cat);
                    if (nextList.length > 0 && !nextList.some((k) => k.id === selectedKnobId)) {
                      setSelectedKnobId(nextList[0].id);
                    }
                  }}
                  className={`rounded-full px-4 py-1.5 text-xs font-semibold transition-all ${
                    activeCat === cat
                      ? "bg-accent text-accentInk"
                      : "border border-border bg-surface text-muted hover:text-ink"
                  }`}
                >
                  {cat}
                </button>
              ))}
            </div>
          </div>

          <div className="mt-10">
            <Carousel3D
              items={knobCarouselItems}
              selectedId={selectedKnob.id}
              onSelectItem={(item) => setSelectedKnobId(item.id)}
              ariaLabel="Difficulty knobs 3D carousel"
              autoRotateSeconds={28}
            />
          </div>

          {/* Before / After visual comparison */}
          {baselineTask && trapTask && (
            <div className="mt-10 rounded-3xl border border-border bg-surface p-6">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-5">
                <div>
                  <span className="text-xs font-mono uppercase tracking-wider text-accent">
                    Before vs. After Trap Comparison
                  </span>
                  <h3 className="mt-0.5 text-xl font-bold text-ink">
                    Clean Baseline vs. {selectedKnob.title}
                  </h3>
                </div>
                <span className="text-xs font-mono text-muted">
                  Click any chart to inspect ground truth &amp; model outputs
                </span>
              </div>

              <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
                <div
                  onClick={() => onSelectTask(baselineTask)}
                  className="cursor-pointer rounded-2xl border border-border bg-bg/40 p-4 hover:border-accent transition-colors"
                >
                  <div className="mb-2 flex items-center justify-between text-xs font-mono">
                    <span className="rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-emerald-400">
                      BASELINE · {baselineTask.id}
                    </span>
                    <span className="text-muted">{baselineTask.chart_type}</span>
                  </div>
                  <Image
                    src={resolveSampleImageSrc(baselineTask.image_path)}
                    alt={`Baseline chart ${baselineTask.id}`}
                    width={1000}
                    height={650}
                    className="h-auto w-full rounded-xl bg-white"
                    loading="lazy"
                  />
                  <p className="mt-2.5 text-sm leading-relaxed text-muted line-clamp-2">
                    {baselineTask.visual_trap_note}
                  </p>
                </div>

                <div
                  onClick={() => onSelectTask(trapTask)}
                  className="cursor-pointer rounded-2xl border border-accent/50 bg-bg/40 p-4 hover:border-accent transition-colors"
                >
                  <div className="mb-2 flex items-center justify-between text-xs font-mono">
                    <span className="rounded-full bg-accent text-accentInk px-2.5 py-0.5 font-semibold">
                      TRAP ACTIVE · {trapTask.id}
                    </span>
                    <span className="text-muted">{trapTask.chart_type}</span>
                  </div>
                  <Image
                    src={resolveSampleImageSrc(trapTask.image_path)}
                    alt={`Trap-active chart ${trapTask.id}`}
                    width={1000}
                    height={650}
                    className="h-auto w-full rounded-xl bg-white"
                    loading="lazy"
                  />
                  <p className="mt-2.5 text-sm leading-relaxed text-muted line-clamp-2">
                    {trapTask.visual_trap_note}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </section>

      {/* Two-row opposite-direction sample charts marquee */}
      <DualMarquee
        eyebrow="Live Sample Stream"
        title="Two-way showcase across all 8 chart types"
        subtitle="Row 1 scrolls left and Row 2 scrolls right. Hover any row to pause, or click any chart to inspect its ground-truth verification."
        items={sampleMarqueeItems}
        twoRows
        hideSecondRowOnMobile
      />
    </>
  );
}
