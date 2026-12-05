"use client";

import React, { useCallback, useEffect, useRef } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { X } from "lucide-react";
import { THEME_CONFIGS, type ThemeConfig, type ThemeId } from "@/lib/themes";
import { useTheme } from "./ThemeProvider";
import { useHydratedReducedMotion } from "./MotionPrimitives";

function ThemePreviewThumb({ cfg }: { cfg: ThemeConfig }) {
  const { sky, accent, mid, hill } = cfg.previewColors;
  return (
    <div
      aria-hidden="true"
      className="relative h-24 w-full overflow-hidden rounded-xl border border-black/15"
      style={{ backgroundColor: sky }}
    >
      <svg viewBox="0 0 200 96" className="h-full w-full" preserveAspectRatio="xMidYMid slice">
        {cfg.id === "classic" && (
          <>
            <circle cx="44" cy="28" r="38" fill={accent} fillOpacity="0.22" />
            <g stroke="#f4f1ea" strokeOpacity="0.14" strokeWidth="1">
              <line x1="0" y1="30" x2="200" y2="30" strokeDasharray="3 4" />
              <line x1="0" y1="60" x2="200" y2="60" strokeDasharray="3 4" />
            </g>
            <rect x="26" y="54" width="14" height="30" rx="2" fill={accent} fillOpacity="0.8" />
            <rect x="46" y="42" width="14" height="42" rx="2" fill={accent} fillOpacity="0.55" />
            <rect x="66" y="62" width="14" height="22" rx="2" fill="#f4f1ea" fillOpacity="0.35" />
            <polyline
              points="114,68 134,46 154,54 176,30"
              fill="none"
              stroke={accent}
              strokeWidth="2.5"
              strokeLinecap="round"
            />
          </>
        )}
        {cfg.id === "quest" && (
          <>
            <circle cx="164" cy="22" r="24" fill={accent} fillOpacity="0.32" />
            <path
              d="M 18 76 C 56 72, 68 44, 102 48 C 136 52, 146 28, 182 26"
              fill="none"
              stroke={hill}
              strokeWidth="2.5"
              strokeDasharray="4 4"
            />
            <circle cx="34" cy="70" r="6" fill="#fffdf6" stroke={accent} strokeWidth="2.5" />
            <circle cx="102" cy="48" r="7" fill="#fffdf6" stroke={accent} strokeWidth="2.5" />
            <circle cx="168" cy="28" r="8" fill={accent} stroke="#1f1912" strokeWidth="1.5" />
            <path d="M0 96 L0 80 Q65 68 130 82 T200 76 L200 96 Z" fill={mid} fillOpacity="0.55" />
          </>
        )}
        {cfg.id === "crimson-ronin" && (
          <>
            <circle cx="144" cy="34" r="26" fill={accent} fillOpacity="0.82" />
            <line
              x1="144"
              y1="34"
              x2="72"
              y2="6"
              stroke={accent}
              strokeOpacity="0.3"
              strokeWidth="1.2"
            />
            <line
              x1="144"
              y1="34"
              x2="54"
              y2="42"
              stroke={accent}
              strokeOpacity="0.25"
              strokeWidth="1.2"
            />
            <line
              x1="34"
              y1="68"
              x2="108"
              y2="18"
              stroke="#fca5a5"
              strokeOpacity="0.7"
              strokeWidth="1.8"
            />
            <g fill={hill}>
              <rect x="0" y="76" width="24" height="20" />
              <rect x="24" y="68" width="22" height="28" />
              <rect x="46" y="74" width="24" height="22" />
              <rect x="70" y="64" width="24" height="32" />
              <rect x="132" y="62" width="40" height="34" />
              <rect x="172" y="72" width="28" height="24" />
            </g>
            <polygon points="146,48 153,43 160,48" fill="#090608" />
            <rect x="149" y="48" width="8" height="14" fill="#090608" />
          </>
        )}
        {cfg.id === "jade-moon" && (
          <>
            <circle cx="136" cy="34" r="24" fill={accent} fillOpacity="0.72" />
            <circle cx="38" cy="24" r="1.5" fill={accent} />
            <circle cx="72" cy="18" r="1.2" fill="#eefaf7" />
            <circle cx="176" cy="20" r="1.5" fill={accent} />
            {/* Flowing jade dragon curve */}
            <path
              d="M 22 64 C 54 30, 86 72, 118 38 C 140 16, 162 42, 182 28"
              fill="none"
              stroke={mid}
              strokeWidth="4"
              strokeLinecap="round"
            />
            <circle cx="182" cy="28" r="3.5" fill={accent} />
            <path d="M0 96 L0 76 Q75 62 145 72 T200 78 L200 96 Z" fill={hill} />
          </>
        )}
      </svg>
    </div>
  );
}

export function ThemeModal({
  open,
  onClose,
  triggerRef,
}: {
  open: boolean;
  onClose: () => void;
  triggerRef: React.RefObject<HTMLButtonElement | null>;
}) {
  const { theme, setTheme } = useTheme();
  const reduced = useHydratedReducedMotion();

  const dialogRef = useRef<HTMLDivElement | null>(null);
  const closeBtnRef = useRef<HTMLButtonElement | null>(null);
  const cardRefs = useRef<Array<HTMLButtonElement | null>>([]);

  const handleClose = useCallback(() => {
    onClose();
    requestAnimationFrame(() => triggerRef.current?.focus());
  }, [onClose, triggerRef]);

  useEffect(() => {
    if (!open) return;

    const activeIdx = Math.max(
      0,
      THEME_CONFIGS.findIndex((t) => t.id === theme)
    );
    const raf = requestAnimationFrame(() => {
      cardRefs.current[activeIdx]?.focus();
    });

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        handleClose();
        return;
      }
      if (e.key === "Tab" && dialogRef.current) {
        const focusables = Array.from(
          dialogRef.current.querySelectorAll<HTMLElement>(
            'button:not([disabled]), [tabindex]:not([tabindex="-1"])'
          )
        );
        if (focusables.length === 0) return;
        const first = focusables[0];
        const last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    };

    document.addEventListener("keydown", onKeyDown);
    return () => {
      cancelAnimationFrame(raf);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [open, theme, handleClose]);

  const handleRadioKeyDown = (e: React.KeyboardEvent, idx: number) => {
    const count = THEME_CONFIGS.length;
    let nextIdx: number | null = null;
    if (e.key === "ArrowRight" || e.key === "ArrowDown") {
      nextIdx = (idx + 1) % count;
    } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
      nextIdx = (idx - 1 + count) % count;
    } else if (e.key === "Home") {
      nextIdx = 0;
    } else if (e.key === "End") {
      nextIdx = count - 1;
    }
    if (nextIdx !== null) {
      e.preventDefault();
      const targetTheme = THEME_CONFIGS[nextIdx].id;
      setTheme(targetTheme);
      cardRefs.current[nextIdx]?.focus();
    }
  };

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          key="look-and-screen-backdrop"
          initial={reduced ? { opacity: 1 } : { opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.18 }}
          onClick={handleClose}
          className="fixed inset-0 z-50 flex items-end justify-center bg-black/65 backdrop-blur-md sm:items-center sm:p-4"
        >
          <motion.div
            ref={dialogRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby="look-and-screen-title"
            onClick={(e) => e.stopPropagation()}
            initial={reduced ? false : { opacity: 0, scale: 0.94, y: 16 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={reduced ? { opacity: 0 } : { opacity: 0, scale: 0.95, y: 12 }}
            transition={{ type: "spring", stiffness: 380, damping: 28 }}
            className="w-full max-w-2xl border border-border bg-surface/95 p-5 sm:p-7 text-ink shadow-2xl backdrop-blur-xl max-sm:rounded-t-3xl max-sm:max-h-[88vh] max-sm:overflow-y-auto sm:rounded-3xl"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="text-[11px] font-mono font-semibold uppercase tracking-[0.22em] text-rose-500">
                  — DISPLAY
                </div>
                <h2
                  id="look-and-screen-title"
                  className="mt-1 text-2xl font-bold tracking-tight text-ink sm:text-3xl"
                >
                  Look and screen
                </h2>
              </div>

              <button
                ref={closeBtnRef}
                type="button"
                onClick={handleClose}
                aria-label="Close display settings"
                className="inline-flex h-9 w-9 items-center justify-center rounded-full border border-border bg-surface2 text-ink hover:border-accent focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
              >
                <X className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>

            <div
              role="radiogroup"
              aria-label="Display themes"
              className="mt-6 grid grid-cols-1 gap-4 min-[420px]:grid-cols-2"
            >
              {THEME_CONFIGS.map((cfg, idx) => {
                const active = theme === cfg.id;
                return (
                  <motion.button
                    key={cfg.id}
                    ref={(el) => {
                      cardRefs.current[idx] = el;
                    }}
                    type="button"
                    role="radio"
                    aria-checked={active}
                    onClick={() => setTheme(cfg.id as ThemeId)}
                    onKeyDown={(e) => handleRadioKeyDown(e, idx)}
                    whileHover={reduced ? undefined : { y: -3 }}
                    whileTap={reduced ? undefined : { scale: 0.985 }}
                    className={`group relative flex flex-col rounded-2xl border p-3.5 text-left transition-all focus:outline-none focus-visible:ring-2 focus-visible:ring-accent ${
                      active
                        ? "border-accent bg-surface2 ring-2 ring-accent/45 shadow-lg"
                        : "border-border bg-bg/45 hover:border-accent/65"
                    }`}
                  >
                    <ThemePreviewThumb cfg={cfg} />
                    <span className="mt-3 flex items-center justify-between gap-2">
                      <span className="text-lg font-bold tracking-tight text-ink">{cfg.name}</span>
                      {active && (
                        <span className="rounded-full bg-accent px-2.5 py-0.5 text-[11px] font-mono font-bold uppercase tracking-wider text-accentInk">
                          ON
                        </span>
                      )}
                    </span>
                    <span className="mt-1 block text-sm leading-relaxed text-muted">
                      {cfg.description}
                    </span>
                  </motion.button>
                );
              })}
            </div>

            <div className="mt-5 flex items-center justify-between border-t border-border pt-3.5 text-[11px] font-mono text-muted">
              <span>Arrow keys switch themes · Esc closes</span>
              <span>Saved automatically</span>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
