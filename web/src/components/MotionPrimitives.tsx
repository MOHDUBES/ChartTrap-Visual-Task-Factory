"use client";

import React, { useEffect, useRef, useState } from "react";
import { motion, useInView, useReducedMotion, useScroll, useSpring } from "framer-motion";
import { formatNumber } from "@/lib/format";

export function useHydratedReducedMotion(): boolean {
  const raw = useReducedMotion();
  const [mounted, setMounted] = useState(false);
  useEffect(() => {
    setMounted(true);
  }, []);
  return mounted ? Boolean(raw) : false;
}

export function ScrollProgressBar() {
  const { scrollYProgress } = useScroll();
  const scaleX = useSpring(scrollYProgress, { stiffness: 180, damping: 28, restDelta: 0.001 });
  return (
    <motion.div
      aria-hidden="true"
      className="fixed top-0 left-0 right-0 h-[3px] z-50 origin-left bg-accent"
      style={{ scaleX }}
    />
  );
}

export function WordRevealHeadline({ text, className = "" }: { text: string; className?: string }) {
  const reduced = useHydratedReducedMotion();
  const words = text.split(" ");
  return (
    <h1 className={className}>
      {words.map((word, idx) => (
        <motion.span
          key={`${word}-${idx}`}
          initial={reduced ? false : { opacity: 0, y: 26 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.52, delay: idx * 0.11, ease: [0.22, 1, 0.36, 1] }}
          className="inline-block mr-[0.26em] last:mr-0"
        >
          {word}
        </motion.span>
      ))}
    </h1>
  );
}

export function CountUpNumber({
  value,
  suffix = "",
  decimals = 0,
}: {
  value: number;
  suffix?: string;
  decimals?: number;
}) {
  const ref = useRef<HTMLSpanElement | null>(null);
  const inView = useInView(ref, { once: true, amount: 0.4 });
  const reduced = useHydratedReducedMotion();
  const [mounted, setMounted] = useState(false);
  // Render exact final value on server and initial client pass to prevent hydration mismatch.
  const [display, setDisplay] = useState<number>(value);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!mounted || !inView) return;
    if (reduced) {
      setDisplay(value);
      return;
    }
    let raf = 0;
    const duration = 900;
    const start = performance.now();
    setDisplay(0);
    const tick = (now: number) => {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      setDisplay(value * eased);
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [mounted, inView, value, reduced]);

  const formatted = formatNumber(display, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
    useGrouping: false,
  });

  return (
    <span ref={ref} suppressHydrationWarning>
      {formatted}
      {suffix}
    </span>
  );
}

export function MagneticButton({
  href,
  children,
  variant = "primary",
  onClick,
}: {
  href?: string;
  children: React.ReactNode;
  variant?: "primary" | "secondary";
  onClick?: () => void;
}) {
  const reduced = useHydratedReducedMotion();
  const [offset, setOffset] = useState({ x: 0, y: 0 });

  const handleMove = (e: React.MouseEvent<HTMLElement>) => {
    if (reduced) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const dx = (e.clientX - (rect.left + rect.width / 2)) * 0.16;
    const dy = (e.clientY - (rect.top + rect.height / 2)) * 0.16;
    setOffset({ x: dx, y: dy });
  };

  const reset = () => setOffset({ x: 0, y: 0 });

  const baseClass =
    variant === "primary"
      ? "theme-btn inline-flex items-center gap-2 rounded-full px-6 py-3 text-sm font-semibold bg-accent text-accentInk shadow-lg hover:opacity-95 focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
      : "theme-btn inline-flex items-center gap-2 rounded-full px-6 py-3 text-sm font-semibold border border-border bg-surface text-ink hover:border-accent focus:outline-none focus-visible:ring-2 focus-visible:ring-accent";

  if (href) {
    return (
      <motion.a
        href={href}
        onMouseMove={handleMove}
        onMouseLeave={reset}
        animate={{ x: offset.x, y: offset.y }}
        transition={{ type: "spring", stiffness: 280, damping: 20 }}
        className={baseClass}
      >
        {children}
      </motion.a>
    );
  }

  return (
    <motion.button
      type="button"
      onClick={onClick}
      onMouseMove={handleMove}
      onMouseLeave={reset}
      animate={{ x: offset.x, y: offset.y }}
      transition={{ type: "spring", stiffness: 280, damping: 20 }}
      className={baseClass}
    >
      {children}
    </motion.button>
  );
}

export function RevealCard({
  children,
  delay = 0,
  className = "",
}: {
  children: React.ReactNode;
  delay?: number;
  className?: string;
}) {
  const reduced = useHydratedReducedMotion();
  return (
    <motion.div
      initial={reduced ? false : { opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.18 }}
      transition={{ duration: 0.45, delay, ease: [0.22, 1, 0.36, 1] }}
      whileHover={reduced ? undefined : { y: -3 }}
      className={`rounded-2xl border border-border bg-surface p-6 transition-shadow hover:shadow-[0_14px_40px_-14px_var(--mesh-1)] ${className}`}
    >
      {children}
    </motion.div>
  );
}
