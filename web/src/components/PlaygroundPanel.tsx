"use client";

import React, { useState } from "react";
import Image from "next/image";
import { CheckCircle2, Dices, XCircle } from "lucide-react";
import type { TaskItem } from "@/types/charttrap";
import { resolveSampleImageSrc } from "@/lib/format";

function checkUserAnswer(userRaw: string, task: TaskItem): boolean {
  const trimmed = userRaw.trim();
  if (!trimmed) return false;
  if (task.answer_type === "numeric") {
    const cleaned = Number(trimmed.replace(/[$%,]/g, ""));
    const gold = Number(task.answer);
    if (Number.isNaN(cleaned) || Number.isNaN(gold)) return false;
    const allowed = task.tolerance > 0 ? Math.max(Math.abs(gold) * task.tolerance, 0.5) : 0;
    return Math.abs(cleaned - gold) <= allowed;
  }
  if (task.answer_type === "rank_list") {
    const sep = trimmed.includes(">") ? ">" : ",";
    const parts = trimmed
      .split(sep)
      .map((s) => s.trim().toLowerCase())
      .filter(Boolean);
    const goldList = Array.isArray(task.answer)
      ? task.answer.map((s) => String(s).trim().toLowerCase())
      : [];
    return parts.length === goldList.length && parts.every((v, i) => v === goldList[i]);
  }
  return trimmed.toLowerCase() === String(task.answer).trim().toLowerCase();
}

export function PlaygroundPanel({ tasks }: { tasks: TaskItem[] }) {
  const [playIdx, setPlayIdx] = useState<number>(0);
  const [userInput, setUserInput] = useState<string>("");
  const [submitted, setSubmitted] = useState<boolean>(false);

  const playTask = tasks[playIdx % Math.max(1, tasks.length)];
  if (!playTask) return null;

  const userRight = submitted ? checkUserAnswer(userInput, playTask) : false;

  const nextRandomTask = () => {
    if (tasks.length <= 1) return;
    const next = Math.floor(Math.random() * tasks.length);
    setPlayIdx(next === playIdx ? (playIdx + 1) % tasks.length : next);
    setUserInput("");
    setSubmitted(false);
  };

  return (
    <section id="playground" className="border-b border-border bg-surface/35 py-20">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">
              05 · Interactive Playground
            </p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-ink sm:text-4xl">
              Can you beat the models?
            </h2>
          </div>
          <button
            type="button"
            onClick={nextRandomTask}
            className="inline-flex items-center gap-2 rounded-full bg-accent px-5 py-2.5 text-xs font-semibold text-accentInk hover:opacity-95"
          >
            <Dices className="h-4 w-4" aria-hidden="true" />
            <span>Next Random Task</span>
          </button>
        </div>

        <div className="mt-8 grid grid-cols-1 gap-8 rounded-3xl border border-border bg-surface p-6 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <Image
              src={resolveSampleImageSrc(playTask.image_path)}
              alt={`Playground task ${playTask.id}`}
              width={1000}
              height={650}
              className="h-auto w-full rounded-2xl border border-border bg-white"
            />
          </div>
          <div className="flex flex-col justify-between space-y-5 lg:col-span-5">
            <div>
              <div className="flex flex-wrap gap-2 text-[11px] font-mono">
                <span className="rounded-full bg-surface2 px-2.5 py-0.5 text-accent">
                  {playTask.id}
                </span>
                <span className="rounded-full border border-border px-2.5 py-0.5 text-muted">
                  {playTask.chart_type}
                </span>
                <span className="rounded-full border border-border px-2.5 py-0.5 text-muted">
                  {playTask.knobs.difficulty_tier}
                </span>
              </div>
              <h3 className="mt-3 text-xl font-bold leading-snug text-ink">{playTask.question}</h3>

              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  setSubmitted(true);
                }}
                className="mt-5 space-y-3"
              >
                <label className="block text-sm font-mono text-muted">
                  Your Answer (
                  {playTask.answer_type === "numeric" ? "numeric +-2%" : playTask.answer_type}):
                  <input
                    type="text"
                    value={userInput}
                    onChange={(e) => setUserInput(e.target.value)}
                    placeholder={
                      playTask.answer_type === "numeric"
                        ? "e.g. 124.5"
                        : playTask.answer_type === "rank_list"
                          ? "e.g. A, B, C"
                          : "Enter exact label"
                    }
                    className="mt-2 w-full rounded-xl border border-border bg-bg/60 px-4 py-3 text-base text-ink focus:border-accent focus:outline-none"
                  />
                </label>
                <div className="flex gap-2.5">
                  <button
                    type="submit"
                    className="rounded-full bg-accent px-5 py-2.5 text-sm font-semibold text-accentInk"
                  >
                    Check Answer
                  </button>
                  <button
                    type="button"
                    onClick={() => setSubmitted(true)}
                    className="rounded-full border border-border px-5 py-2.5 text-sm font-semibold text-muted hover:text-ink"
                  >
                    Reveal Gold
                  </button>
                </div>
              </form>
            </div>

            {submitted && (
              <div className="space-y-3 rounded-2xl border border-border bg-surface2 p-4">
                {userInput.trim() && (
                  <div className="flex items-center gap-2 text-sm font-semibold">
                    {userRight ? (
                      <>
                        <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                        <span className="text-emerald-400">Your answer is within tolerance!</span>
                      </>
                    ) : (
                      <>
                        <XCircle className="h-4 w-4 text-rose-400" />
                        <span className="text-rose-400">
                          Not quite - see gold &amp; models below.
                        </span>
                      </>
                    )}
                  </div>
                )}
                <div className="text-xs font-mono text-muted">
                  Verified Gold:{" "}
                  <strong className="text-base text-accent">{playTask.answer_display}</strong>
                </div>
                <div className="space-y-1.5 border-t border-border pt-2">
                  {Object.entries(playTask.model_predictions).map(([m, p]) => (
                    <div
                      key={m}
                      className="flex items-center justify-between gap-3 text-xs font-mono"
                    >
                      <span className="shrink-0 text-ink">{m}</span>
                      <span
                        className={`max-w-[62%] truncate text-right ${
                          p.is_correct ? "text-emerald-400" : "text-rose-400"
                        }`}
                      >
                        {p.answer} ({p.is_correct ? "pass" : "miss"})
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
