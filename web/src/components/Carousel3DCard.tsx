"use client";

import React from "react";
import { ChevronLeft, ChevronRight, Pause, Play } from "lucide-react";

export interface Carousel3DItem {
  id: string;
  badge: string;
  tag: string;
  title: string;
  description: string;
}

export function Carousel3DFace({
  item,
  index,
  highlighted,
  onFocus,
  dimRef,
}: {
  item: Carousel3DItem;
  index: number;
  highlighted: boolean;
  onFocus: () => void;
  dimRef: (el: HTMLSpanElement | null) => void;
}) {
  return (
    <button
      type="button"
      onClick={onFocus}
      aria-label={`${item.badge}: ${item.title}`}
      style={{ "--i": index } as React.CSSProperties}
      className={`c3d-card ${highlighted ? "c3d-front" : ""} flex flex-col justify-between p-5 text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-accent`}
    >
      <span
        ref={dimRef}
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 rounded-[15px]"
        style={{ backgroundColor: "var(--card-dim)", opacity: 0 }}
      />

      <span className="relative z-10 flex w-full items-center justify-between gap-2">
        <span
          className={`inline-flex h-8 min-w-8 items-center justify-center rounded-full px-2.5 text-xs font-mono font-bold ${
            highlighted ? "bg-accent text-accentInk" : "bg-surface2 text-ink"
          }`}
        >
          {item.badge}
        </span>
        <span className="max-w-[175px] truncate rounded-full border border-border bg-surface2 px-2.5 py-0.5 font-mono text-xs text-muted">
          {item.tag}
        </span>
      </span>

      <span className="relative z-10 mt-3 block">
        <span className="block text-lg font-bold leading-snug tracking-tight text-ink">
          {item.title}
        </span>
        <span className="mt-2 line-clamp-3 block text-sm leading-relaxed text-muted">
          {item.description}
        </span>
      </span>

      <span className="relative z-10 mt-auto flex w-full items-center justify-between border-t border-border pt-3 text-[11px] font-mono uppercase tracking-wider text-muted">
        <span>{highlighted ? "Active stage" : "Click to focus"}</span>
        <span className="text-accent">*</span>
      </span>
    </button>
  );
}

export function Carousel3DReducedList({
  items,
  selectedId,
  activeIdx,
  ariaLabel,
  onSelectItem,
}: {
  items: Carousel3DItem[];
  selectedId?: string;
  activeIdx: number;
  ariaLabel: string;
  onSelectItem?: (item: Carousel3DItem, index: number) => void;
}) {
  return (
    <div aria-label={ariaLabel} className="space-y-3">
      {items.map((item, idx) => {
        const isSel = selectedId ? item.id === selectedId : idx === activeIdx;
        return (
          <button
            key={item.id}
            type="button"
            onClick={() => onSelectItem?.(item, idx)}
            style={{
              backgroundColor: "var(--card)",
              borderColor: isSel ? "var(--accent)" : "var(--border)",
            }}
            className="w-full rounded-2xl border p-5 text-left shadow-md focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
          >
            <span className="flex items-center justify-between gap-2">
              <span className="inline-flex h-7 items-center rounded-full bg-accent px-2.5 text-xs font-mono font-bold text-accentInk">
                {item.badge}
              </span>
              <span className="font-mono text-xs text-muted">{item.tag}</span>
            </span>
            <span className="mt-2.5 block text-base font-bold text-ink">{item.title}</span>
            <span className="mt-1 block text-xs leading-relaxed text-muted">
              {item.description}
            </span>
          </button>
        );
      })}
    </div>
  );
}

export function Carousel3DControls({
  items,
  activeIdx,
  manualPaused,
  onStep,
  onTogglePause,
}: {
  items: Carousel3DItem[];
  activeIdx: number;
  manualPaused: boolean;
  onStep: (targetIdx: number) => void;
  onTogglePause: () => void;
}) {
  return (
    <div className="mt-2 flex flex-wrap items-center justify-center gap-2.5 px-2">
      <button
        type="button"
        onClick={() => onStep(activeIdx - 1)}
        aria-label="Previous card"
        style={{ backgroundColor: "var(--card)" }}
        className="theme-btn inline-flex h-9 w-9 items-center justify-center rounded-full border border-border text-ink hover:border-accent"
      >
        <ChevronLeft className="h-4 w-4" aria-hidden="true" />
      </button>
      <div
        className="flex flex-wrap items-center justify-center gap-1.5"
        role="tablist"
        aria-label="Carousel steps"
      >
        {items.map((item, idx) => {
          const active = idx === activeIdx;
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={active}
              aria-label={`Jump to ${item.badge}: ${item.title}`}
              onClick={() => onStep(idx)}
              style={active ? undefined : { backgroundColor: "var(--card)" }}
              className={`h-8 min-w-8 rounded-full px-2.5 font-mono text-xs font-bold transition-colors ${active ? "bg-accent text-accentInk" : "border border-border text-muted hover:border-accent hover:text-ink"}`}
            >
              {item.badge}
            </button>
          );
        })}
      </div>
      <button
        type="button"
        onClick={onTogglePause}
        aria-label={manualPaused ? "Resume rotation" : "Pause rotation"}
        style={{ backgroundColor: "var(--card)" }}
        className="theme-btn inline-flex h-9 items-center gap-1.5 rounded-full border border-border px-3.5 text-xs font-mono text-muted hover:border-accent hover:text-ink"
      >
        {manualPaused ? (
          <>
            <Play className="h-3 w-3 text-accent" aria-hidden="true" />
            <span>Play</span>
          </>
        ) : (
          <>
            <Pause className="h-3 w-3 text-accent" aria-hidden="true" />
            <span>Pause</span>
          </>
        )}
      </button>
      <button
        type="button"
        onClick={() => onStep(activeIdx + 1)}
        aria-label="Next card"
        style={{ backgroundColor: "var(--card)" }}
        className="theme-btn inline-flex h-9 w-9 items-center justify-center rounded-full border border-border text-ink hover:border-accent"
      >
        <ChevronRight className="h-4 w-4" aria-hidden="true" />
      </button>
    </div>
  );
}
