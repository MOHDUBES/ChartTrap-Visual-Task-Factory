"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { MotionConfig } from "framer-motion";
import {
  DEFAULT_THEME_ID,
  THEME_CONFIGS,
  THEME_MAP,
  isValidThemeId,
  type ThemeConfig,
  type ThemeId,
} from "@/lib/themes";

interface ThemeCtx {
  theme: ThemeId;
  themeConfig: ThemeConfig;
  setTheme: (t: ThemeId) => void;
}

const ThemeContext = createContext<ThemeCtx>({
  theme: DEFAULT_THEME_ID,
  themeConfig: THEME_MAP[DEFAULT_THEME_ID],
  setTheme: () => {},
});

export const THEMES = THEME_CONFIGS;

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setThemeState] = useState<ThemeId>(DEFAULT_THEME_ID);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem("charttrap-theme");
      if (isValidThemeId(saved)) {
        setThemeState(saved);
        document.documentElement.setAttribute("data-theme", saved);
      } else {
        document.documentElement.setAttribute("data-theme", DEFAULT_THEME_ID);
      }
    } catch {
      document.documentElement.setAttribute("data-theme", DEFAULT_THEME_ID);
    }
  }, []);

  const setTheme = (next: ThemeId) => {
    setThemeState(next);
    document.documentElement.setAttribute("data-theme", next);
    try {
      window.localStorage.setItem("charttrap-theme", next);
    } catch {
      // ignore storage errors in private browsing
    }
  };

  return (
    <ThemeContext.Provider value={{ theme, themeConfig: THEME_MAP[theme], setTheme }}>
      <MotionConfig reducedMotion="user">{children}</MotionConfig>
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  return useContext(ThemeContext);
}
