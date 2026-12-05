"use client";

import React, { useEffect, useState } from "react";
import Lenis from "lenis";
import type { ResultsPayload, TaskItem } from "@/types/charttrap";
import { ScrollProgressBar } from "./MotionPrimitives";
import { LivingBackground } from "./LivingBackground";
import { Navbar } from "./Navbar";
import { HeroSection } from "./HeroSection";
import { ProblemAndPipeline } from "./ProblemAndPipeline";
import { KnobsAndMarquee } from "./KnobsAndMarquee";
import { SamplesAndPlayground } from "./SamplesAndPlayground";
import { ResultsAndFailures } from "./ResultsAndFailures";
import { ValidationFaqFooter } from "./ValidationFaqFooter";
import { TaskModal } from "./TaskModal";

export function ChartTrapClient({ results }: { results: ResultsPayload }) {
  const [selectedTask, setSelectedTask] = useState<TaskItem | null>(null);

  useEffect(() => {
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (prefersReduced) return;
    const lenis = new Lenis({ duration: 1.05, smoothWheel: true });
    let rafId = 0;
    const raf = (time: number) => {
      lenis.raf(time);
      rafId = requestAnimationFrame(raf);
    };
    rafId = requestAnimationFrame(raf);
    return () => {
      cancelAnimationFrame(rafId);
      lenis.destroy();
    };
  }, []);

  return (
    <div className="relative min-h-screen text-ink">
      <LivingBackground />
      <ScrollProgressBar />
      <Navbar />
      <main>
        <HeroSection results={results} />
        <ProblemAndPipeline />
        <KnobsAndMarquee tasks={results.tasks} onSelectTask={setSelectedTask} />
        <SamplesAndPlayground tasks={results.tasks} onSelectTask={setSelectedTask} />
        <ResultsAndFailures results={results} onSelectTask={setSelectedTask} />
        <ValidationFaqFooter results={results} />
      </main>
      <TaskModal task={selectedTask} onClose={() => setSelectedTask(null)} />
    </div>
  );
}
