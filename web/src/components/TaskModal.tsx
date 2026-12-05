"use client";

import React from "react";
import Image from "next/image";
import { CheckCircle2, ShieldAlert, X, XCircle } from "lucide-react";
import type { TaskItem } from "@/types/charttrap";
import { resolveSampleImageSrc } from "@/lib/format";

export function TaskModal({ task, onClose }: { task: TaskItem | null; onClose: () => void }) {
  if (!task) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="task-modal-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-3xl border border-border bg-surface p-6 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4 border-b border-border pb-4">
          <div>
            <div className="flex flex-wrap items-center gap-2 text-xs font-mono">
              <span className="rounded-full bg-accent px-2.5 py-0.5 font-semibold text-accentInk">
                {task.id}
              </span>
              <span className="rounded-full border border-border px-2.5 py-0.5 text-muted">
                {task.chart_type}
              </span>
              <span className="rounded-full border border-border px-2.5 py-0.5 text-muted">
                {task.question_type}
              </span>
              <span className="rounded-full border border-border px-2.5 py-0.5 uppercase text-muted">
                {task.knobs.difficulty_tier}
              </span>
            </div>
            <h3 id="task-modal-title" className="mt-3 text-xl font-bold leading-snug text-ink">
              {task.question}
            </h3>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close task details"
            className="rounded-full border border-border p-2 text-muted hover:text-ink"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <Image
              src={resolveSampleImageSrc(task.image_path)}
              alt={`Chart for ${task.id}`}
              width={1000}
              height={650}
              className="h-auto w-full rounded-2xl border border-border bg-white"
            />
            <p className="mt-3 text-sm leading-relaxed text-muted">{task.visual_trap_note}</p>
          </div>

          <div className="lg:col-span-5 space-y-4">
            <div className="rounded-2xl border border-border bg-surface2 p-4">
              <div className="text-xs font-mono uppercase tracking-wider text-muted">
                Verified Gold Answer
              </div>
              <div className="mt-1 text-2xl font-bold font-mono text-accent">
                {task.answer_display}
              </div>
              <div className="mt-1 text-sm text-muted">
                Type: {task.answer_type} · Tolerance:{" "}
                {task.tolerance > 0 ? `±${(task.tolerance * 100).toFixed(0)}%` : "exact"}
              </div>
            </div>

            <div className="rounded-2xl border border-border bg-bg/40 p-4 space-y-2.5">
              <div className="text-xs font-mono uppercase tracking-wider text-muted">
                How Ground Truth Was Verified
              </div>
              <div className="text-sm text-ink flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                <span>Spec Re-derivation: {String(task.verification.spec_rederivation_value)}</span>
              </div>
              <div className="text-sm text-ink flex items-center gap-2">
                {task.verification.pixel_check_applicable ? (
                  <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                ) : (
                  <ShieldAlert className="h-4 w-4 text-muted shrink-0" />
                )}
                <span>
                  {task.verification.pixel_check_applicable
                    ? `OpenCV Pixel Check: max err ${(
                        (task.verification.pixel_check_measured_error_rel || 0) * 100
                      ).toFixed(2)}%`
                    : task.verification.pixel_check_details}
                </span>
              </div>
              <div className="text-sm text-muted">Sufficiency &amp; Ambiguity Gates: Passed</div>
            </div>

            <div className="rounded-2xl border border-border bg-bg/40 p-4 space-y-2">
              <div className="text-xs font-mono uppercase tracking-wider text-muted">
                Model Predictions
              </div>
              {Object.entries(task.model_predictions).map(([model, pred]) => (
                <div
                  key={model}
                  className="flex items-center justify-between rounded-xl border border-border bg-surface px-3.5 py-2.5 text-sm"
                >
                  <span className="font-mono text-ink">{model}</span>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-muted">{pred.answer}</span>
                    {pred.is_correct ? (
                      <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2 py-0.5 font-semibold text-emerald-400">
                        <CheckCircle2 className="h-3 w-3" /> Right
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 rounded-full bg-rose-500/15 px-2 py-0.5 font-semibold text-rose-400">
                        <XCircle className="h-3 w-3" /> Wrong
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
