# ChartTrap — Presentation Outline

## Slide 1: Title
- **Title**: ChartTrap: Automated Visual Task Factory for Business Chart Reasoning
- **Subtitle**: Visual Task Factory & Multimodal Chart Benchmark
- **Author**: MOHD UBES

## Slide 2: The Problem
- **High-stakes misreads**: Finance, sales, and clinical dashboards use truncated axes, dual axes, log scales, and dense palettes.
- **Why existing benchmarks fail**: Web-scraped charts carry noisy captions; LLM-generated QA introduces circular model bias.
- **Goal**: Deterministic task synthesis where ground truth is mathematically independent of any evaluated model.

## Slide 3: ChartTrap Architecture (Stage-by-Stage Factory)
- `1. domains` & `data_gen` (Seeded Pydantic data across finance, sales, and health)
- `2. render` / `render_draw` / `render_spec` (Matplotlib across 8 chart types + 11 difficulty knobs + `render_spec.json`)
- `3. qa_gen` / `qa_builders` (11 question types with exact & ±2% tolerance rules)
- `4. checks_filters` (`sufficiency_check` & `ambiguity_filter`: pixel resolution, tick spacing, near-tie rejection)
- `5. checks_rederive` & `checks_pixel` (`RenderSpec` re-derivation + OpenCV pixel calibration + 50-sample spot-check CSV)
- `6. eval` & `eval_adapters` (Async Anthropic/OpenAI/Google + offline `--dry-run`)
- `7. analysis` & `pipeline` (Wilson 95% CIs, failure gallery, figures, Next.js showcase sync)

## Slide 4: Controlled Variation (8 Charts × 11 Traps × 11 Questions)
- **8 Chart Types**: Bar, Grouped Bar, Stacked Bar, Line, Multi-Line, Dual-Axis, Pie/Donut, Scatter.
- **11 Knobs**: Truncated Y-Axis, Log Scale, Dual Axis, Rotated Labels, Similar Palette, Far Legend, No Gridlines, No Data Labels, Blur/Noise/JPEG, Small Fonts, 2–8 Series.
- **11 Questions**: Value Read, Argmax, Argmin, Difference, Ratio, Percent Change, Trend Direction, Crossing Point, Rank Order, Count Above Threshold, Stacked Segment Value.

## Slide 5: Validation Evidence & Mutation Testing
- **302 candidates → 150 verified tasks (`49.67%` pass rate)**; 152 ambiguous or low-resolution candidates automatically rejected.
- **Dual Independent Checks**: `150/150` `RenderSpec` re-derivations + `113/113` OpenCV pixel checks passed (`0` failures).
- **Automated Test Suite (`17/17` pytest tests passing)**: Covers deterministic data generation, chart rendering, answer parsing, CLI/eval integration, and mutation tests (answer tampering, painted bars, blank PNGs, crowded ticks, near-ties, unlabeled pies).

## Slide 6: Evaluation Pipeline & Benchmark Results
- Unified async adapters (Anthropic, OpenAI, Google) with exponential backoff, JSON caching, token/cost logging, and strict answer parsing.
- **Evaluated Models**:
  - `gemini-3.5-flash-lite` (live Google Gemini API, 40-task balanced slice): `80.0%` `[65.2%, 89.5%]` (`32/40`, `$0.0047`).
  - `dry-run-strong` (150 tasks): `79.3%` `[72.2%, 85.0%]` (`119/150`).
  - `dry-run-mid` (150 tasks): `57.3%` `[49.3%, 65.0%]` (`86/150`).
  - `dry-run-weak` (150 tasks): `38.7%` `[31.2%, 46.7%]` (`58/150`).

## Slide 7: Interactive Dashboard (`web/`)
- Standalone Next.js 15 static-export app + Tailwind + Framer Motion + Lenis + Recharts.
- 4 switchable themes (`Classic`, `Quest`, `Crimson Ronin`, `Jade Moon`) with WCAG-AA contrast scrims.
- Interactive 3D difficulty knob carousel, Before vs. After comparisons, filterable 150-task gallery, "Try a Task" playground, verification modal, and Recharts heatmaps.

## Slide 8: Limitations & Future Work
- Extend OpenCV pixel-level checks from Cartesian bars/lines to pie wedge angles and scatter point centroids.
- Run full 150-task multi-provider frontier sweep (`Claude`, `GPT-4o`, `Gemini`) using env-var API keys.
- Expand to multi-panel dashboard layouts and chart-plus-table cross-referencing.
