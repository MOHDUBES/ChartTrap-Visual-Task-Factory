"use client";

import React from "react";
import Image from "next/image";
import { useHydratedReducedMotion } from "./MotionPrimitives";

export interface MarqueeCardItem {
  id: string;
  imageSrc?: string;
  imageAlt?: string;
  badgeLeft: string;
  badgeRight: string;
  title: string;
  subtitle?: string;
  footerLeft?: string;
  footerRight?: string;
  onClick?: () => void;
}

function MarqueeCard({ item, compact = false }: { item: MarqueeCardItem; compact?: boolean }) {
  const interactive = Boolean(item.onClick);
  const cardInner = (
    <>
      <span
        aria-hidden="true"
        className="pointer-events-none absolute top-2 right-3.5 font-serif text-3xl leading-none text-accent/45 select-none"
      >
        &ldquo;
      </span>

      {item.imageSrc && (
        <span className="relative block h-36 sm:h-40 w-full overflow-hidden rounded-xl border border-border bg-white">
          <Image
            src={item.imageSrc}
            alt={item.imageAlt || item.title}
            fill
            sizes="(max-width: 640px) 240px, 310px"
            className="object-contain transition-transform duration-300 group-hover:scale-[1.02]"
            loading="lazy"
          />
        </span>
      )}

      <span className="mt-2.5 flex flex-wrap items-center gap-1.5 pr-6 text-[11px] font-mono">
        <span className="rounded-full bg-accent px-2.5 py-0.5 font-semibold text-accentInk">
          {item.badgeLeft}
        </span>
        <span className="rounded-full border border-border bg-surface2 px-2.5 py-0.5 text-muted">
          {item.badgeRight}
        </span>
      </span>

      <span className="mt-3 block text-sm sm:text-[15px] font-semibold leading-snug text-ink line-clamp-2">
        {item.title}
      </span>

      {item.subtitle && (
        <span className="mt-1.5 block text-xs sm:text-[13px] leading-relaxed text-muted line-clamp-2">
          {item.subtitle}
        </span>
      )}

      {(item.footerLeft || item.footerRight) && (
        <span className="mt-auto pt-3 flex items-center justify-between gap-2 border-t border-border/70 text-xs font-mono">
          <span className="text-ink truncate">{item.footerLeft}</span>
          <span className="text-accent shrink-0">{item.footerRight}</span>
        </span>
      )}
    </>
  );

  const cls = `group relative flex ${
    compact ? "w-64 sm:w-80" : "w-60 sm:w-80"
  } shrink-0 flex-col rounded-2xl border border-border bg-surface/90 p-3.5 text-left backdrop-blur-md shadow-lg transition-all hover:border-accent hover:-translate-y-0.5`;

  if (interactive) {
    return (
      <button type="button" onClick={item.onClick} className={cls}>
        {cardInner}
      </button>
    );
  }

  return <div className={cls}>{cardInner}</div>;
}

export function DualMarquee({
  eyebrow,
  title,
  subtitle,
  items,
  twoRows = true,
  hideSecondRowOnMobile = true,
  sectionId,
  variant = "surface",
}: {
  eyebrow: string;
  title: string;
  subtitle?: string;
  items: MarqueeCardItem[];
  twoRows?: boolean;
  hideSecondRowOnMobile?: boolean;
  sectionId?: string;
  variant?: "default" | "surface";
}) {
  const reduced = useHydratedReducedMotion();
  if (items.length === 0) return null;

  const half = Math.ceil(items.length / 2);
  const row1 = twoRows && items.length >= 4 ? items.slice(0, half) : items;
  const row2 = twoRows && items.length >= 4 ? items.slice(half) : [];

  return (
    <section
      id={sectionId}
      className={`border-b border-border py-16 overflow-hidden ${
        variant === "surface" ? "bg-surface/35" : ""
      }`}
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 mb-8 flex flex-wrap items-end justify-between gap-4">
        <div className="max-w-2xl">
          <p className="text-xs font-mono uppercase tracking-[0.2em] text-accent">{eyebrow}</p>
          <h2 className="mt-2 text-2xl font-bold tracking-tight text-ink sm:text-3xl">{title}</h2>
          {subtitle && <p className="mt-2 text-sm text-muted">{subtitle}</p>}
        </div>
        <span className="text-[11px] font-mono text-muted">
          {reduced ? "Static grid (reduced motion)" : "Hover any row to pause"}
        </span>
      </div>

      {reduced ? (
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {items.slice(0, 9).map((item) => (
            <div key={item.id} className="flex [&>*]:w-full">
              <MarqueeCard item={item} />
            </div>
          ))}
        </div>
      ) : (
        <div
          className="space-y-4 overflow-hidden"
          style={{
            maskImage:
              "linear-gradient(to right, transparent 0%, black 6%, black 94%, transparent 100%)",
            WebkitMaskImage:
              "linear-gradient(to right, transparent 0%, black 6%, black 94%, transparent 100%)",
          }}
        >
          {/* Row 1 -> Scrolls Left */}
          <div className="marquee-row overflow-hidden">
            <div className="marquee-track animate-marquee-left flex w-max gap-4 px-2">
              {[...row1, ...row1].map((item, idx) => (
                <MarqueeCard key={`r1-${item.id}-${idx}`} item={item} />
              ))}
            </div>
          </div>

          {/* Row 2 -> Scrolls Right */}
          {row2.length > 0 && (
            <div
              className={`marquee-row overflow-hidden ${
                hideSecondRowOnMobile ? "hidden sm:block" : ""
              }`}
            >
              <div className="marquee-track animate-marquee-right flex w-max gap-4 px-2">
                {[...row2, ...row2].map((item, idx) => (
                  <MarqueeCard key={`r2-${item.id}-${idx}`} item={item} compact />
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
