export type ThemeId = "classic" | "quest" | "crimson-ronin" | "jade-moon";

export type ParticleKind = "glyphs" | "sparkles" | "embers" | "stars";
export type MotionIntensity = "calm" | "bouncy" | "intense" | "serene";

export interface ThemeConfig {
  id: ThemeId;
  name: string;
  description: string;
  motionIntensity: MotionIntensity;
  isLight: boolean;
  cssVars: {
    bg: string;
    surface: string;
    surface2: string;
    ink: string;
    muted: string;
    accent: string;
    accentStrong: string;
    accentInk: string;
    border: string;
    mesh1: string;
    mesh2: string;
    scrim: string;
  };
  art: {
    far: string;
    mid: string;
    silhouette: string;
  };
  particles: {
    kind: ParticleKind;
    countDesktop: number;
    countMobile: number;
    color: string;
    secondaryColor: string;
  };
  previewColors: {
    sky: string;
    accent: string;
    mid: string;
    hill: string;
  };
}

export const DEFAULT_THEME_ID: ThemeId = "classic";

export const THEME_CONFIGS: ThemeConfig[] = [
  {
    id: "classic",
    name: "Classic",
    description: "Calm and easy on the eyes.",
    motionIntensity: "calm",
    isLight: false,
    cssVars: {
      bg: "#121210",
      surface: "#1b1b18",
      surface2: "#252520",
      ink: "#f4f1ea",
      muted: "#b5b0a2",
      accent: "#3b82f6",
      accentStrong: "#2563eb",
      accentInk: "#ffffff",
      border: "rgba(244, 241, 234, 0.15)",
      mesh1: "rgba(59, 130, 246, 0.20)",
      mesh2: "rgba(96, 165, 250, 0.11)",
      scrim: "rgba(18, 18, 16, 0.36)",
    },
    art: {
      far: "/themes/classic/far.svg",
      mid: "/themes/classic/mid.svg",
      silhouette: "/themes/classic/silhouette.svg",
    },
    particles: {
      kind: "glyphs",
      countDesktop: 6,
      countMobile: 3,
      color: "#60a5fa",
      secondaryColor: "#f4f1ea",
    },
    previewColors: {
      sky: "#121210",
      accent: "#3b82f6",
      mid: "#252520",
      hill: "#1b1b18",
    },
  },
  {
    id: "quest",
    name: "Quest",
    description: "Game-like, trail map, pressable buttons, more motion.",
    motionIntensity: "bouncy",
    isLight: true,
    cssVars: {
      bg: "#f7f1df",
      surface: "#fffdf6",
      surface2: "#efe4c4",
      ink: "#1f1912",
      muted: "#5b4f3c",
      accent: "#eab308",
      accentStrong: "#ca8a04",
      accentInk: "#1f1912",
      border: "rgba(120, 92, 24, 0.24)",
      mesh1: "rgba(234, 179, 8, 0.22)",
      mesh2: "rgba(217, 119, 6, 0.12)",
      scrim: "rgba(247, 241, 223, 0.34)",
    },
    art: {
      far: "/themes/quest/far.svg",
      mid: "/themes/quest/mid.svg",
      silhouette: "/themes/quest/silhouette.svg",
    },
    particles: {
      kind: "sparkles",
      countDesktop: 12,
      countMobile: 5,
      color: "#ca8a04",
      secondaryColor: "#ea580c",
    },
    previewColors: {
      sky: "#f7f1df",
      accent: "#eab308",
      mid: "#d6c086",
      hill: "#b48305",
    },
  },
  {
    id: "crimson-ronin",
    name: "Crimson Ronin",
    description: "Action anime: red moon, swordsman, slashes and embers.",
    motionIntensity: "intense",
    isLight: false,
    cssVars: {
      bg: "#090608",
      surface: "#150d11",
      surface2: "#24141b",
      ink: "#fbf2f3",
      muted: "#d5aeb6",
      accent: "#ef4444",
      accentStrong: "#dc2626",
      accentInk: "#ffffff",
      border: "rgba(239, 68, 68, 0.26)",
      mesh1: "rgba(220, 38, 38, 0.26)",
      mesh2: "rgba(185, 28, 28, 0.16)",
      scrim: "rgba(9, 6, 8, 0.44)",
    },
    art: {
      far: "/themes/crimson-ronin/far.svg",
      mid: "/themes/crimson-ronin/mid.svg",
      silhouette: "/themes/crimson-ronin/silhouette.svg",
    },
    particles: {
      kind: "embers",
      countDesktop: 16,
      countMobile: 6,
      color: "#f87171",
      secondaryColor: "#fb923c",
    },
    previewColors: {
      sky: "#090608",
      accent: "#ef4444",
      mid: "#7f1d1d",
      hill: "#180c10",
    },
  },
  {
    id: "jade-moon",
    name: "Jade Moon",
    description: "Jade dragon over a golden moon, a lone swordsman.",
    motionIntensity: "serene",
    isLight: false,
    cssVars: {
      bg: "#061417",
      surface: "#0c2024",
      surface2: "#132e33",
      ink: "#eefaf7",
      muted: "#9fcac5",
      accent: "#f5c451",
      accentStrong: "#e0ab2b",
      accentInk: "#07191c",
      border: "rgba(45, 212, 191, 0.24)",
      mesh1: "rgba(245, 196, 81, 0.20)",
      mesh2: "rgba(20, 184, 166, 0.20)",
      scrim: "rgba(6, 20, 23, 0.42)",
    },
    art: {
      far: "/themes/jade-moon/far.svg",
      mid: "/themes/jade-moon/mid.svg",
      silhouette: "/themes/jade-moon/silhouette.svg",
    },
    particles: {
      kind: "stars",
      countDesktop: 16,
      countMobile: 6,
      color: "#f5c451",
      secondaryColor: "#2dd4bf",
    },
    previewColors: {
      sky: "#061417",
      accent: "#f5c451",
      mid: "#2dd4bf",
      hill: "#0b2429",
    },
  },
];

export const THEME_MAP: Record<ThemeId, ThemeConfig> = Object.fromEntries(
  THEME_CONFIGS.map((t) => [t.id, t])
) as Record<ThemeId, ThemeConfig>;

export function isValidThemeId(value: string | null | undefined): value is ThemeId {
  return (
    value === "classic" || value === "quest" || value === "crimson-ronin" || value === "jade-moon"
  );
}
