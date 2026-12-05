import type { TaskItem } from "@/types/charttrap";

export type KnobCategory = "All" | "Axis" | "Colour" | "Layout" | "Noise";

export interface KnobDef {
  id: string;
  title: string;
  category: Exclude<KnobCategory, "All">;
  description: string;
  match: (t: TaskItem) => boolean;
}

export const KNOB_CATEGORIES: KnobCategory[] = ["All", "Axis", "Colour", "Layout", "Noise"];

export const KNOB_DEFS: KnobDef[] = [
  {
    id: "truncated_y_axis",
    title: "Truncated Y-Axis",
    category: "Axis",
    description:
      "Starts y-axis above zero, exaggerating small differences in bar heights and line slopes.",
    match: (t) => t.knobs.truncated_y_axis,
  },
  {
    id: "log_scale",
    title: "Logarithmic Scale",
    category: "Axis",
    description: "Compresses orders-of-magnitude spans using 1-2-5 logarithmic tick spacing.",
    match: (t) => t.knobs.log_scale,
  },
  {
    id: "dual_axis",
    title: "Dual Y-Axis",
    category: "Axis",
    description:
      "Plots two incompatible units on left and right axes, testing series-to-axis binding.",
    match: (t) => t.knobs.dual_axis,
  },
  {
    id: "similar_palette",
    title: "Similar Colour Palette",
    category: "Colour",
    description:
      "Uses adjacent monochromatic blue or red shades instead of high-contrast distinct hues.",
    match: (t) => t.knobs.similar_palette,
  },
  {
    id: "many_series",
    title: "Dense Multi-Series (5-8)",
    category: "Colour",
    description:
      "Crowds 5 to 8 series into one figure, increasing legend lookup & occlusion pressure.",
    match: (t) => t.knobs.num_series >= 5,
  },
  {
    id: "far_legend",
    title: "Far Legend Placement",
    category: "Layout",
    description:
      "Detaches the legend far below or beside the plot area, forcing long-range visual tracking.",
    match: (t) => t.knobs.far_legend,
  },
  {
    id: "rotated_labels",
    title: "Rotated Axis Labels",
    category: "Layout",
    description: "Tilts x-axis category labels 40 deg, testing oblique OCR and column alignment.",
    match: (t) => t.knobs.rotated_labels,
  },
  {
    id: "no_gridlines",
    title: "Gridlines Disabled",
    category: "Layout",
    description:
      "Removes horizontal reference lines so values must be traced visually to the y-spine.",
    match: (t) => !t.knobs.gridlines_on,
  },
  {
    id: "no_data_labels",
    title: "Data Labels Off",
    category: "Layout",
    description:
      "Hides numeric text annotations on bars/points so models cannot shortcut with OCR.",
    match: (t) => !t.knobs.data_labels_on,
  },
  {
    id: "small_font",
    title: "Small Typography (7.5pt)",
    category: "Noise",
    description: "Shrinks axis tick and legend fonts to stress fine-grained visual tokenization.",
    match: (t) => t.knobs.small_font,
  },
  {
    id: "noise_blur_jpeg",
    title: "Blur + Noise + JPEG",
    category: "Noise",
    description:
      "Applies Gaussian blur, sensor noise, and JPEG blocking artifacts to simulate screenshots.",
    match: (t) => t.knobs.noise_blur_jpeg,
  },
];
