"use client";

import React, { useRef, useState } from "react";
import { Github, Menu, Palette, X } from "lucide-react";
import { ThemeModal } from "./ThemeModal";

const NAV_LINKS = [
  { label: "Home", href: "#home" },
  { label: "Problem", href: "#problem" },
  { label: "Pipeline", href: "#pipeline" },
  { label: "Knobs", href: "#knobs" },
  { label: "Samples", href: "#samples" },
  { label: "Playground", href: "#playground" },
  { label: "Results", href: "#results" },
  { label: "Failures", href: "#failures" },
  { label: "Validation", href: "#validation" },
  { label: "FAQ", href: "#faq" },
];

export function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [displayOpen, setDisplayOpen] = useState(false);
  const paletteBtnRef = useRef<HTMLButtonElement | null>(null);

  return (
    <>
      <header className="sticky top-0 z-40 border-b border-border bg-bg/80 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
          <a href="#home" className="flex items-center gap-2.5 font-bold tracking-tight text-ink">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-lg bg-accent text-xs font-mono font-bold text-accentInk">
              CT
            </span>
            <span className="text-base sm:text-lg">ChartTrap</span>
          </a>

          <nav
            aria-label="Primary Navigation"
            className="hidden xl:flex items-center gap-5 text-[13px] font-medium text-muted"
          >
            {NAV_LINKS.map((item) => (
              <a
                key={item.href}
                href={item.href}
                className="hover:text-ink transition-colors focus:outline-none focus-visible:text-accent"
              >
                {item.label}
              </a>
            ))}
          </nav>

          <div className="flex items-center gap-2.5">
            <button
              ref={paletteBtnRef}
              type="button"
              onClick={() => setDisplayOpen(true)}
              aria-label="Display"
              title="Display"
              className="theme-btn inline-flex h-9 w-9 items-center justify-center rounded-full border border-border bg-surface text-ink hover:border-accent hover:text-accent transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
            >
              <Palette className="h-4 w-4" aria-hidden="true" />
            </button>

            <a
              href="#validation"
              className="theme-btn hidden sm:inline-flex items-center gap-1.5 rounded-full border border-border bg-surface2 px-4 py-1.5 text-[13px] font-semibold text-ink hover:border-accent transition-colors"
            >
              <Github className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Repo &amp; Docs</span>
            </a>

            <button
              type="button"
              onClick={() => setMenuOpen((o) => !o)}
              aria-label="Toggle menu"
              aria-expanded={menuOpen}
              className="xl:hidden inline-flex h-9 w-9 items-center justify-center rounded-full border border-border bg-surface text-ink hover:border-accent"
            >
              {menuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {menuOpen && (
          <div className="xl:hidden border-t border-border bg-surface/95 backdrop-blur-md px-4 py-4">
            <div className="flex flex-wrap gap-2">
              {NAV_LINKS.map((item) => (
                <a
                  key={item.href}
                  href={item.href}
                  onClick={() => setMenuOpen(false)}
                  className="rounded-full border border-border px-3 py-1 text-xs font-medium text-ink hover:border-accent"
                >
                  {item.label}
                </a>
              ))}
            </div>
          </div>
        )}
      </header>

      <ThemeModal
        open={displayOpen}
        onClose={() => setDisplayOpen(false)}
        triggerRef={paletteBtnRef}
      />
    </>
  );
}
