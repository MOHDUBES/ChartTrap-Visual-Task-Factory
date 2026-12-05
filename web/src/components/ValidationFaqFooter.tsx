"use client";

import React, { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ChevronDown, FileCheck2, FlaskConical, ShieldCheck } from "lucide-react";
import type { ResultsPayload } from "@/types/charttrap";

const FAQS = [
  {
    q: "How do you guarantee ground-truth answers don't come from a model?",
    a: "Every answer is computed directly from the seeded Pydantic data JSON before rendering, then independently re-derived from render_spec.json via a second code path and verified directly on the PNG pixels with OpenCV + NumPy axis calibration.",
  },
  {
    q: "How does the OpenCV pixel check catch bad renders?",
    a: "For bar, grouped bar, stacked bar, line, multi-line, and dual-axis charts, pixel_verify_chart fits an empirical linear/log regression from pixel tick positions to numeric tick values, locates colored marks in the PNG image, and verifies the measured value agrees with ground truth within tolerance.",
  },
  {
    q: "Can I run ChartTrap without API keys?",
    a: "Yes. Task generation, validation, OpenCV verification, and --dry-run evaluation run 100% offline with zero network or API keys. Adding ANTHROPIC_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY unlocks live frontier evaluation.",
  },
  {
    q: "What happens if a candidate chart is unreadable or a near-tie?",
    a: "The sufficiency_check and ambiguity_filter reject it automatically and log the exact reason to outputs/rejection_log.jsonl. Typical rejection causes include near-ties within 3%, values within 2.5% of thresholds, or sub-pixel tolerance bands without gridlines/labels.",
  },
];

export function ValidationFaqFooter({ results }: { results: ResultsPayload }) {
  const [openIdx, setOpenIdx] = useState<number | null>(0);
  const v = results.validation;
  const reasons = Object.entries(v.rejection_reasons || {}).sort((a, b) => b[1] - a[1]);

  return (
    <>
      <section id="validation" className="border-b border-border py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">
              08 · Validation Evidence
            </p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
              Automated gates, pixel checks, and mutation proofs.
            </h2>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-5 md:grid-cols-3">
            <div className="rounded-2xl border border-border bg-surface p-6">
              <div className="flex items-center gap-2 text-xs font-mono uppercase text-accent">
                <ShieldCheck className="h-4 w-4" />
                <span>Candidate Filtering</span>
              </div>
              <div className="mt-3 text-3xl font-bold tracking-tight text-ink">
                {v.accepted} / {v.attempted}
              </div>
              <p className="mt-1.5 text-sm leading-relaxed text-muted">
                Accepted verified tasks ({v.pass_rate_pct}% pass rate; {v.rejected} automatically
                rejected).
              </p>
            </div>

            <div className="rounded-2xl border border-border bg-surface p-6">
              <div className="flex items-center gap-2 text-xs font-mono uppercase text-accent">
                <FlaskConical className="h-4 w-4" />
                <span>Dual Verification</span>
              </div>
              <div className="mt-3 text-3xl font-bold tracking-tight text-ink">
                {v.pixel_passed_count} / {v.pixel_checked_count}
              </div>
              <p className="mt-1.5 text-sm leading-relaxed text-muted">
                OpenCV pixel-verified bar/line charts + {v.spec_rederivation_passed}/
                {v.validated_tasks} RenderSpec re-derivations.
              </p>
            </div>

            <div className="rounded-2xl border border-border bg-surface p-6">
              <div className="flex items-center gap-2 text-xs font-mono uppercase text-accent">
                <FileCheck2 className="h-4 w-4" />
                <span>Audit &amp; Mutation Suite</span>
              </div>
              <div className="mt-3 text-3xl font-bold tracking-tight text-ink">16 / 16 Tests</div>
              <p className="mt-1.5 text-sm leading-relaxed text-muted">
                Includes 6 mutation tests (corrupted answers, painted-over bars, blank PNGs, crowded
                ticks, near-ties) + 50-sample spot-check CSV.
              </p>
            </div>
          </div>

          <div className="mt-8 rounded-3xl border border-border bg-surface p-6">
            <h3 className="text-lg font-bold text-ink">Automated Rejection Breakdown</h3>
            <p className="text-sm text-muted mb-4">
              Every rejected candidate is logged in outputs/rejection_log.jsonl
            </p>
            <div className="space-y-3">
              {reasons.slice(0, 8).map(([reason, count]) => {
                const maxVal = reasons[0]?.[1] || 1;
                const pct = Math.max(6, Math.round((count / maxVal) * 100));
                return (
                  <div key={reason} className="space-y-1">
                    <div className="flex justify-between text-xs sm:text-sm font-mono">
                      <span className="text-ink">{reason}</span>
                      <span className="text-accent font-semibold">{count}</span>
                    </div>
                    <div className="h-2 w-full rounded-full bg-surface2 overflow-hidden">
                      <div className="h-full rounded-full bg-accent" style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Accordion */}
      <section id="faq" className="py-20 bg-surface/35">
        <div className="mx-auto max-w-4xl px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">09 · FAQ</p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
              Methodology &amp; Reproducibility
            </h2>
          </div>

          <div className="mt-10 space-y-3">
            {FAQS.map((item, idx) => {
              const isOpen = openIdx === idx;
              return (
                <div
                  key={item.q}
                  className="rounded-2xl border border-border bg-surface overflow-hidden"
                >
                  <button
                    type="button"
                    aria-expanded={isOpen}
                    onClick={() => setOpenIdx(isOpen ? null : idx)}
                    className="flex w-full items-center justify-between px-6 py-4 text-left text-base font-semibold text-ink hover:bg-surface2/50"
                  >
                    <span>{item.q}</span>
                    <ChevronDown
                      className={`h-4 w-4 text-muted transition-transform ${isOpen ? "rotate-180 text-accent" : ""}`}
                    />
                  </button>
                  <AnimatePresence initial={false}>
                    {isOpen && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.25 }}
                        className="overflow-hidden"
                      >
                        <div className="border-t border-border px-6 py-4 text-sm leading-relaxed text-muted">
                          {item.a}
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      <footer className="border-t border-border py-8 text-center text-xs text-muted">
        ChartTrap · Built by <span className="font-medium text-ink">MOHD UBES</span>
      </footer>
    </>
  );
}
