"use client";

import React, { useMemo } from "react";
import { RevealCard } from "./MotionPrimitives";
import { Carousel3D, type Carousel3DItem } from "./Carousel3D";

const PROBLEM_CARDS = [
  {
    eyebrow: "01 · FINANCE & TREASURY",
    title: "Truncated Axes Distort Risk",
    body: "A non-zero y-axis makes a 6% revenue dip look like a 60% collapse. Multimodal models routinely estimate bar area visually instead of calibrating against axis tick numbers.",
  },
  {
    eyebrow: "02 · HEALTH & OPERATIONS",
    title: "Dual Axes & Stacked Segments",
    body: "Reading a secondary percentage axis or subtracting the baseline of a middle stacked segment trips up vision-language models, causing inverted clinical or staffing conclusions.",
  },
  {
    eyebrow: "03 · BENCHMARK INTEGRITY",
    title: "Zero Model-Derived Ground Truth",
    body: "Instead of scraping noisy web charts or asking an LLM to label images, ChartTrap computes every answer directly from the deterministic Pydantic data JSON and verifies pixels with OpenCV.",
  },
];

const PIPELINE_STEPS = [
  {
    step: "01",
    name: "data_gen",
    title: "Seeded Data Synthesis",
    desc: "Deterministic Pydantic datasets across finance, sales, and health domains.",
  },
  {
    step: "02",
    name: "render",
    title: "Matplotlib + Knobs",
    desc: "Renders 8 chart types with 11 configurable visual traps and saves render_spec.json.",
  },
  {
    step: "03",
    name: "qa_gen",
    title: "Template QA & Tolerance",
    desc: "Generates 11 question types with exact or ±2% numeric tolerance rules.",
  },
  {
    step: "04",
    name: "sufficiency_check",
    title: "Visual Resolvability Gate",
    desc: "Rejects crowded ticks, blank renders, label overlaps, or sub-pixel tolerance bands.",
  },
  {
    step: "05",
    name: "ambiguity_filter",
    title: "Near-Tie Rejection",
    desc: "Filters top-2 gaps ≤ 3%, borderline thresholds, and overlapping marks.",
  },
  {
    step: "06",
    name: "independent_validation",
    title: "Spec + OpenCV Pixel Check",
    desc: "Re-derives answers from RenderSpec, measures PNG bar/marker pixels, exports 50-sample CSV.",
  },
  {
    step: "07",
    name: "eval",
    title: "Async Multi-Provider Eval",
    desc: "Anthropic, OpenAI, Google, and dry-run adapters with retry, caching, and cost logs.",
  },
  {
    step: "08",
    name: "analysis",
    title: "Wilson CIs & Failure Gallery",
    desc: "Computes confidence intervals per chart, question, and knob; exports results.json & figures.",
  },
];

export function ProblemAndPipeline() {
  const pipelineItems: Carousel3DItem[] = useMemo(
    () =>
      PIPELINE_STEPS.map((st) => ({
        id: st.step,
        badge: st.step,
        tag: st.name,
        title: st.title,
        description: st.desc,
      })),
    []
  );

  return (
    <>
      <section id="problem" className="border-b border-border py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">
              01 · Why ChartTrap Matters
            </p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl lg:text-[2.65rem] lg:leading-[1.12]">
              A misread chart is a wrong business decision.
            </h2>
            <p className="mt-3 text-base sm:text-lg leading-relaxed text-muted">
              Enterprise dashboards pack multiple series, non-linear scales, and compressed
              typography. ChartTrap stress-tests visual reasoning with provably answerable tasks.
            </p>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-3">
            {PROBLEM_CARDS.map((card, i) => (
              <RevealCard key={card.eyebrow} delay={i * 0.08}>
                <div className="text-xs font-mono uppercase tracking-[0.16em] text-accent">
                  {card.eyebrow}
                </div>
                <h3 className="mt-3 text-xl font-bold tracking-tight text-ink">{card.title}</h3>
                <p className="mt-3 text-[15px] leading-relaxed text-muted">{card.body}</p>
              </RevealCard>
            ))}
          </div>
        </div>
      </section>

      <section id="pipeline" className="border-b border-border py-20 bg-surface/35 overflow-x-clip">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">
              02 · Automated Pipeline
            </p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
              Eight deterministic stages from seed to insight.
            </h2>
          </div>

          <div className="mt-10">
            <Carousel3D
              items={pipelineItems}
              ariaLabel="ChartTrap 8-stage automated pipeline 3D carousel"
              autoRotateSeconds={26}
            />
          </div>
        </div>
      </section>
    </>
  );
}
