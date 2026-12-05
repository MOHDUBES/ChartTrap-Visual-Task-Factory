"use client";

import React from "react";
import type { ThemeId } from "@/lib/themes";

export interface ParticleSpec {
  left: number;
  top: number;
  size: number;
  delay: string;
  duration: string;
}

export function deterministicParticle(i: number): ParticleSpec {
  const left = ((i * 37 + 13) % 94) + 3;
  const top = ((i * 53 + 19) % 86) + 5;
  const size = 4 + ((i * 7) % 6);
  const delay = ((i * 1.37) % 6).toFixed(2);
  const duration = (7 + ((i * 2.1) % 7)).toFixed(2);
  return { left, top, size, delay, duration };
}

export function ThemeMidOverlay({
  theme,
  animateMotion,
}: {
  theme: ThemeId;
  animateMotion: boolean;
}) {
  if (theme === "crimson-ronin" && animateMotion) {
    return (
      <svg
        viewBox="0 0 1440 900"
        preserveAspectRatio="xMidYMid slice"
        className="absolute inset-0 h-full w-full"
      >
        <line
          x1="280"
          y1="620"
          x2="920"
          y2="160"
          stroke="#fca5a5"
          strokeWidth="3"
          strokeLinecap="round"
          className="animate-ronin-slash-a"
        />
        <line
          x1="620"
          y1="720"
          x2="1240"
          y2="240"
          stroke="#ef4444"
          strokeWidth="2.5"
          strokeLinecap="round"
          className="animate-ronin-slash-b"
        />
      </svg>
    );
  }

  if (theme === "jade-moon") {
    const dragonPoints: Array<[number, number]> = [
      [330, 445],
      [510, 505],
      [660, 400],
      [845, 325],
      [1080, 265],
      [1265, 200],
    ];
    return (
      <svg
        viewBox="0 0 1440 900"
        preserveAspectRatio="xMidYMid slice"
        className="absolute inset-0 h-full w-full"
      >
        <defs>
          <linearGradient id="jadeDragonCurve" x1="0%" y1="50%" x2="100%" y2="20%">
            <stop offset="0%" stopColor="#14b8a6" stopOpacity="0.15" />
            <stop offset="50%" stopColor="#2dd4bf" stopOpacity="0.65" />
            <stop offset="100%" stopColor="#f5c451" stopOpacity="0.82" />
          </linearGradient>
        </defs>
        <path
          d="M 140 540 C 320 340, 460 620, 660 400 C 820 220, 920 460, 1080 265 C 1175 155, 1295 230, 1360 175"
          fill="none"
          stroke="url(#jadeDragonCurve)"
          strokeWidth="8"
          strokeLinecap="round"
          className={animateMotion ? "animate-jade-dragon" : ""}
        />
        {dragonPoints.map(([cx, cy], idx) => (
          <circle
            key={idx}
            cx={cx}
            cy={cy}
            r="5.5"
            fill="#f5c451"
            fillOpacity="0.72"
            stroke="#061417"
            strokeWidth="1.5"
          />
        ))}
      </svg>
    );
  }

  return null;
}

export function ParticleField({
  particles,
  kind,
  color,
  secondaryColor,
  animateMotion,
}: {
  particles: ParticleSpec[];
  kind: "glyphs" | "embers" | "sparkles" | "stars";
  color: string;
  secondaryColor: string;
  animateMotion: boolean;
}) {
  return (
    <div className="absolute inset-0 overflow-hidden">
      {particles.map((p, idx) => {
        if (kind === "glyphs") {
          return (
            <div
              key={idx}
              style={{
                left: `${p.left}%`,
                top: `${p.top}%`,
                animationDelay: `${p.delay}s`,
                animationDuration: `${Number(p.duration) + 8}s`,
              }}
              className={`absolute opacity-[0.08] text-ink ${animateMotion ? "animate-glyph-float-a" : ""}`}
            >
              {idx % 3 === 0 ? (
                <svg width="26" height="26" viewBox="0 0 24 24" fill="currentColor">
                  <rect x="3" y="12" width="4" height="9" rx="1" />
                  <rect x="10" y="6" width="4" height="15" rx="1" />
                  <rect x="17" y="9" width="4" height="12" rx="1" />
                </svg>
              ) : idx % 3 === 1 ? (
                <svg
                  width="28"
                  height="24"
                  viewBox="0 0 28 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                >
                  <polyline points="2,20 9,12 16,15 25,4" />
                </svg>
              ) : (
                <svg
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="3"
                >
                  <circle cx="12" cy="12" r="7" strokeOpacity="0.45" />
                  <path d="M12 5 A7 7 0 0 1 19 12" />
                </svg>
              )}
            </div>
          );
        }

        if (kind === "embers") {
          return (
            <span
              key={idx}
              style={{
                left: `${p.left}%`,
                bottom: `${(idx * 11) % 35}%`,
                width: `${Math.max(3, p.size - 2)}px`,
                height: `${Math.max(3, p.size - 2)}px`,
                backgroundColor: idx % 2 === 0 ? color : secondaryColor,
                animationDelay: `${p.delay}s`,
                animationDuration: `${p.duration}s`,
              }}
              className={`absolute rounded-full opacity-70 blur-[0.5px] ${animateMotion ? "animate-ember-rise" : ""}`}
            />
          );
        }

        if (kind === "sparkles") {
          return (
            <svg
              key={idx}
              width="12"
              height="12"
              viewBox="0 0 16 16"
              fill="currentColor"
              style={{
                left: `${p.left}%`,
                top: `${p.top}%`,
                color: idx % 2 === 0 ? color : secondaryColor,
                animationDelay: `${p.delay}s`,
                animationDuration: `${p.duration}s`,
              }}
              className={`absolute opacity-45 ${animateMotion ? "animate-sparkle-twinkle" : ""}`}
            >
              <path d="M8 1 L9.6 6.4 L15 8 L9.6 9.6 L8 15 L6.4 9.6 L1 8 L6.4 6.4 Z" />
            </svg>
          );
        }

        return (
          <span
            key={idx}
            style={{
              left: `${p.left}%`,
              top: `${(p.top * 0.65).toFixed(1)}%`,
              width: `${Math.max(2, p.size - 4)}px`,
              height: `${Math.max(2, p.size - 4)}px`,
              backgroundColor: idx % 3 === 0 ? color : secondaryColor,
              animationDelay: `${p.delay}s`,
              animationDuration: `${p.duration}s`,
            }}
            className={`absolute rounded-full opacity-65 ${animateMotion ? "animate-sparkle-twinkle" : ""}`}
          />
        );
      })}
    </div>
  );
}
