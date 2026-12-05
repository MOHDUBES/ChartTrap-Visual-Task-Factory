"use client";

import React from "react";
import { motion } from "framer-motion";
import { ArrowDownRight, Play, ShieldCheck } from "lucide-react";
import type { ResultsPayload } from "@/types/charttrap";
import {
  CountUpNumber,
  MagneticButton,
  WordRevealHeadline,
  useHydratedReducedMotion,
} from "./MotionPrimitives";

export function HeroSection({ results }: { results: ResultsPayload }) {
  const reduced = useHydratedReducedMotion();
  const { meta, validation } = results;

  const bars = [42, 78, 56, 94, 68, 88];

  return (
    <section
      id="home"
      className="relative overflow-hidden border-b border-border py-16 sm:py-24 lg:py-28"
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 gap-12 lg:grid-cols-12 lg:items-center">
          <div className="lg:col-span-7">
            <WordRevealHeadline
              text="Chart Trap."
              className="text-5xl font-bold tracking-[-0.03em] text-ink sm:text-7xl lg:text-[5.75rem] lg:leading-[0.95]"
            />

            <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted sm:text-[1.35rem]">
              Synthetic charts, verified answers, real model weaknesses. An automated visual task
              factory exposing how frontier multimodal models misread truncated axes, dual scales,
              similar palettes, and dense analytics.
            </p>

            <div className="mt-8 flex flex-wrap items-center gap-4">
              <MagneticButton href="#results" variant="primary">
                <span>View Results</span>
                <ArrowDownRight className="h-4 w-4" aria-hidden="true" />
              </MagneticButton>
              <MagneticButton href="#playground" variant="secondary">
                <Play className="h-4 w-4" aria-hidden="true" />
                <span>Try a Task</span>
              </MagneticButton>
              {results.leaderboard.some((r) => !r.is_dry_run) ? (
                <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/40 bg-surface2 px-3.5 py-1.5 text-xs font-mono text-emerald-400">
                  <ShieldCheck className="h-3.5 w-3.5" aria-hidden="true" />
                  {meta.is_dry_run ? "Live Gemini + Dry-Run Baselines" : "Live Frontier Evaluation"}
                </span>
              ) : (
                meta.is_dry_run && (
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-border bg-surface2 px-3 py-1.5 text-xs font-mono text-muted">
                    <ShieldCheck className="h-3.5 w-3.5 text-accent" aria-hidden="true" />
                    Dry-Run Mock Eval Active
                  </span>
                )
              )}
            </div>

            {/* Live count-up KPIs */}
            <div className="mt-12 grid grid-cols-2 gap-4 sm:grid-cols-4">
              <div className="rounded-2xl border border-border bg-surface/90 p-4">
                <div className="text-xs font-mono uppercase tracking-wider text-muted">
                  Verified Tasks
                </div>
                <div className="mt-1.5 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
                  <CountUpNumber value={meta.total_tasks} />
                </div>
              </div>
              <div className="rounded-2xl border border-border bg-surface/90 p-4">
                <div className="text-xs font-mono uppercase tracking-wider text-muted">
                  Chart Types
                </div>
                <div className="mt-1.5 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
                  <CountUpNumber value={meta.chart_types.length} />
                </div>
              </div>
              <div className="rounded-2xl border border-border bg-surface/90 p-4">
                <div className="text-xs font-mono uppercase tracking-wider text-muted">
                  Models Tested
                </div>
                <div className="mt-1.5 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
                  <CountUpNumber value={meta.models.length} />
                </div>
              </div>
              <div className="rounded-2xl border border-border bg-surface/90 p-4">
                <div className="text-xs font-mono uppercase tracking-wider text-muted">
                  Pixel Verified
                </div>
                <div className="mt-1.5 text-3xl font-bold tracking-tight text-accent sm:text-4xl">
                  <CountUpNumber
                    value={
                      validation.pixel_checked_count > 0
                        ? (validation.pixel_passed_count / validation.pixel_checked_count) * 100
                        : 100
                    }
                    suffix="%"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Animated chart draw-in vector art */}
          <div className="lg:col-span-5">
            <div className="relative rounded-3xl border border-border bg-surface p-6 shadow-2xl">
              <div className="flex items-center justify-between text-xs font-mono text-muted mb-4">
                <span>LIVE DIAGNOSTIC PREVIEW</span>
                <span className="rounded-full bg-surface2 px-2.5 py-0.5 text-ink">
                  Spec + OpenCV Verified
                </span>
              </div>
              <svg
                viewBox="0 0 360 220"
                className="w-full h-auto"
                role="img"
                aria-label="Animated diagnostic chart showing bar heights and trend line"
              >
                {/* Truncated axis trap callout */}
                <line
                  x1="36"
                  y1="20"
                  x2="36"
                  y2="184"
                  stroke="currentColor"
                  strokeOpacity="0.35"
                  strokeWidth="1.5"
                />
                <line
                  x1="36"
                  y1="184"
                  x2="342"
                  y2="184"
                  stroke="currentColor"
                  strokeOpacity="0.35"
                  strokeWidth="1.5"
                />
                {[50, 90, 130, 170].map((y) => (
                  <line
                    key={y}
                    x1="36"
                    y1={y}
                    x2="342"
                    y2={y}
                    stroke="currentColor"
                    strokeOpacity="0.12"
                    strokeDasharray="4 4"
                  />
                ))}
                {bars.map((val, i) => {
                  const h = (val / 100) * 145;
                  const x = 56 + i * 46;
                  const y = 184 - h;
                  return (
                    <motion.rect
                      key={i}
                      x={x}
                      width="28"
                      rx="5"
                      fill="var(--accent)"
                      fillOpacity={0.22 + i * 0.12}
                      stroke="var(--accent)"
                      strokeWidth="1.5"
                      initial={reduced ? { y, height: h } : { y: 184, height: 0 }}
                      animate={{ y, height: h }}
                      transition={{
                        duration: 0.7,
                        delay: 0.15 + i * 0.08,
                        ease: [0.22, 1, 0.36, 1],
                      }}
                    />
                  );
                })}
                <motion.path
                  d="M 70 125 L 116 74 L 162 102 L 208 46 L 254 88 L 300 54"
                  fill="none"
                  stroke="var(--ink)"
                  strokeWidth="2.5"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeDasharray="420"
                  initial={{ strokeDashoffset: reduced ? 0 : 420 }}
                  animate={{ strokeDashoffset: 0 }}
                  transition={{ duration: 1.2, delay: 0.35, ease: "easeOut" }}
                />
              </svg>
              <div className="mt-4 flex items-center justify-between border-t border-border pt-3 text-xs text-muted">
                <span>Ground truth derived from JSON + RenderSpec</span>
                <span className="font-mono text-ink">±2% tol</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
