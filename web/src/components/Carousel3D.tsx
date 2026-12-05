"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useHydratedReducedMotion } from "./MotionPrimitives";
import {
  Carousel3DControls,
  Carousel3DFace,
  Carousel3DReducedList,
  type Carousel3DItem,
} from "./Carousel3DCard";

export type { Carousel3DItem };

function normalizeDeg(deg: number): number {
  return ((deg % 360) + 360) % 360;
}

function signedAngleDiff(deg: number): number {
  return (((deg % 360) + 540) % 360) - 180;
}

function easeInOutCubic(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

export function Carousel3D({
  items,
  selectedId,
  onSelectItem,
  ariaLabel,
  autoRotateSeconds = 40,
}: {
  items: Carousel3DItem[];
  selectedId?: string;
  onSelectItem?: (item: Carousel3DItem, index: number) => void;
  ariaLabel: string;
  autoRotateSeconds?: number;
}) {
  const reduced = useHydratedReducedMotion();
  const rootRef = useRef<HTMLDivElement | null>(null);
  const ringRef = useRef<HTMLDivElement | null>(null);
  const dimRefs = useRef<Array<HTMLSpanElement | null>>([]);

  const [isMobile, setIsMobile] = useState(false);
  const [manualPaused, setManualPaused] = useState(false);
  const [activeIdx, setActiveIdx] = useState(0);

  const angleRef = useRef(0);
  const activeIdxRef = useRef(0);
  const prevSelectedIdRef = useRef<string | undefined>(selectedId);
  const pausedRef = useRef({
    hover: false,
    touch: false,
    manual: false,
    hidden: false,
    offscreen: false,
  });
  const resumeAtRef = useRef(0);
  const dragRef = useRef({
    active: false,
    startX: 0,
    startAngle: 0,
    moved: 0,
    lastX: 0,
    velocity: 0,
  });
  const stepAnimRef = useRef({ active: false, from: 0, to: 0, startTime: 0, duration: 800 });

  const count = items.length;
  const stepDeg = count > 0 ? 360 / count : 360;

  useEffect(() => {
    const check = () => setIsMobile(window.innerWidth < 640);
    check();
    window.addEventListener("resize", check);
    const onVis = () => {
      pausedRef.current.hidden = document.hidden;
    };
    document.addEventListener("visibilitychange", onVis);
    return () => {
      window.removeEventListener("resize", check);
      document.removeEventListener("visibilitychange", onVis);
    };
  }, []);

  useEffect(() => {
    const el = rootRef.current;
    if (!el || typeof IntersectionObserver === "undefined") return;
    const obs = new IntersectionObserver(
      (entries) => {
        pausedRef.current.offscreen = !(entries[0]?.isIntersecting ?? true);
      },
      { threshold: 0.08 }
    );
    obs.observe(el);
    return () => obs.disconnect();
  }, []);

  useEffect(() => {
    pausedRef.current.manual = manualPaused;
  }, [manualPaused]);

  const cardWidth = isMobile ? 256 : 320;
  const radius = useMemo(() => {
    const nForPoly = Math.max(count, 4);
    return Math.round(cardWidth / 2 / Math.tan(Math.PI / nForPoly) + 40);
  }, [cardWidth, count]);

  const syncDomFromAngle = useCallback(
    (deg: number) => {
      if (ringRef.current) {
        ringRef.current.style.transform = `rotateY(${deg.toFixed(3)}deg)`;
      }
      for (let i = 0; i < count; i++) {
        const dimEl = dimRefs.current[i];
        if (!dimEl) continue;
        const diff = Math.abs(signedAngleDiff(i * stepDeg + deg));
        dimEl.style.opacity = (Math.min(1, diff / 90) * 0.42).toFixed(3);
      }
      if (count > 0) {
        const nearest = Math.round(normalizeDeg(-deg) / stepDeg) % count;
        if (nearest !== activeIdxRef.current) {
          activeIdxRef.current = nearest;
          setActiveIdx(nearest);
        }
      }
    },
    [count, stepDeg]
  );

  useEffect(() => {
    stepAnimRef.current.active = false;
    angleRef.current = 0;
    activeIdxRef.current = 0;
    setActiveIdx(0);
    syncDomFromAngle(0);
  }, [count, syncDomFromAngle]);

  const stepToIndex = useCallback(
    (targetIdx: number, notify = true) => {
      if (count === 0) return;
      const wrapped = ((targetIdx % count) + count) % count;
      const current = angleRef.current;
      const delta = signedAngleDiff(normalizeDeg(-wrapped * stepDeg) - normalizeDeg(current));

      dragRef.current.velocity = 0;
      stepAnimRef.current = {
        active: true,
        from: current,
        to: current + delta,
        startTime: performance.now(),
        duration: 800,
      };
      resumeAtRef.current = performance.now() + 2000;

      if (notify && onSelectItem) {
        prevSelectedIdRef.current = items[wrapped].id;
        onSelectItem(items[wrapped], wrapped);
      }
    },
    [count, stepDeg, onSelectItem, items]
  );

  useEffect(() => {
    if (!selectedId || count === 0 || prevSelectedIdRef.current === selectedId) return;
    prevSelectedIdRef.current = selectedId;
    const idx = items.findIndex((it) => it.id === selectedId);
    if (idx >= 0 && idx !== activeIdxRef.current) {
      stepToIndex(idx, false);
    }
  }, [selectedId, items, count, stepToIndex]);

  useEffect(() => {
    if (reduced || count <= 1) return;
    let rafId = 0;
    let lastTime = performance.now();

    const tick = (now: number) => {
      const dtSec = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;
      const p = pausedRef.current;
      const isIdle = !p.hover && !p.touch && !p.manual && !p.hidden && !p.offscreen;

      if (stepAnimRef.current.active) {
        const progress = Math.min(
          1,
          (now - stepAnimRef.current.startTime) / stepAnimRef.current.duration
        );
        angleRef.current =
          stepAnimRef.current.from +
          (stepAnimRef.current.to - stepAnimRef.current.from) * easeInOutCubic(progress);
        if (progress >= 1) stepAnimRef.current.active = false;
        syncDomFromAngle(angleRef.current);
      } else if (!dragRef.current.active && !p.hidden && !p.offscreen) {
        if (Math.abs(dragRef.current.velocity) > 0.8) {
          angleRef.current += dragRef.current.velocity * dtSec;
          dragRef.current.velocity *= Math.pow(0.06, dtSec);
          syncDomFromAngle(angleRef.current);
        } else if (isIdle && now >= resumeAtRef.current) {
          angleRef.current -= (360 / autoRotateSeconds) * dtSec;
          syncDomFromAngle(angleRef.current);
        }
      }
      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafId);
  }, [reduced, count, autoRotateSeconds, syncDomFromAngle]);

  const onPointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    if (reduced || count <= 1) return;
    stepAnimRef.current.active = false;
    dragRef.current = {
      active: true,
      startX: e.clientX,
      startAngle: angleRef.current,
      moved: 0,
      lastX: e.clientX,
      velocity: 0,
    };
  };

  const onPointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!dragRef.current.active) return;
    const dxTotal = e.clientX - dragRef.current.startX;
    const dxStep = e.clientX - dragRef.current.lastX;
    dragRef.current.moved = Math.max(dragRef.current.moved, Math.abs(dxTotal));
    dragRef.current.lastX = e.clientX;
    const sens = isMobile ? 0.36 : 0.25;
    dragRef.current.velocity = Math.max(-180, Math.min(180, dxStep * sens * 32));
    angleRef.current = dragRef.current.startAngle + dxTotal * sens;
    syncDomFromAngle(angleRef.current);
  };

  const onPointerEnd = () => {
    if (!dragRef.current.active) return;
    dragRef.current.active = false;
    resumeAtRef.current = performance.now() + 2000;
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
    if (e.key === "ArrowLeft") {
      e.preventDefault();
      stepToIndex(activeIdxRef.current - 1);
    } else if (e.key === "ArrowRight") {
      e.preventDefault();
      stepToIndex(activeIdxRef.current + 1);
    }
  };

  if (reduced) {
    return (
      <Carousel3DReducedList
        items={items}
        selectedId={selectedId}
        activeIdx={activeIdx}
        ariaLabel={ariaLabel}
        onSelectItem={onSelectItem}
      />
    );
  }

  return (
    <div
      ref={rootRef}
      role="region"
      aria-roledescription="3D carousel"
      aria-label={ariaLabel}
      tabIndex={0}
      onKeyDown={handleKeyDown}
      className="relative w-full rounded-3xl focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
    >
      <div
        onMouseLeave={() => {
          pausedRef.current.hover = false;
          onPointerEnd();
        }}
        onTouchStart={() => {
          pausedRef.current.touch = true;
        }}
        onTouchEnd={() => {
          pausedRef.current.touch = false;
          resumeAtRef.current = performance.now() + 2000;
        }}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerEnd}
        onPointerCancel={onPointerEnd}
        style={
          {
            "--card-w": `${cardWidth}px`,
            "--radius": `${radius}px`,
            "--step-deg": `${stepDeg}deg`,
            touchAction: "pan-y",
          } as React.CSSProperties
        }
        className="c3d-stage select-none cursor-grab active:cursor-grabbing"
      >
        <div
          aria-hidden="true"
          className="pointer-events-none absolute bottom-4 left-1/2 -translate-x-1/2 rounded-full border border-accent/25"
          style={{
            width: Math.min(radius * 1.9, 820),
            height: isMobile ? 64 : 92,
            background: "radial-gradient(ellipse at center, var(--mesh-1) 0%, transparent 72%)",
          }}
        />
        <div
          ref={ringRef}
          onMouseEnter={() => {
            pausedRef.current.hover = true;
          }}
          onMouseLeave={() => {
            pausedRef.current.hover = false;
          }}
          className="c3d-ring"
        >
          {items.map((item, idx) => (
            <Carousel3DFace
              key={item.id}
              item={item}
              index={idx}
              highlighted={idx === activeIdx || (selectedId ? item.id === selectedId : false)}
              onFocus={() => {
                if (dragRef.current.moved <= 8) stepToIndex(idx, true);
              }}
              dimRef={(el) => {
                dimRefs.current[idx] = el;
              }}
            />
          ))}
        </div>
      </div>

      <Carousel3DControls
        items={items}
        activeIdx={activeIdx}
        manualPaused={manualPaused}
        onStep={(idx) => stepToIndex(idx)}
        onTogglePause={() => setManualPaused((p) => !p)}
      />
    </div>
  );
}
