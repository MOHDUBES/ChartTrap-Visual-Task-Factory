# ChartTrap — End-to-End Demo Script (3–4 Minutes)

**Author:** MOHD UBES

## Beat 1: The Hook (0:00 – 0:45)
**Say:**
> "Enterprise teams rely on charts for finance, sales, and clinical decisions—and multimodal AI models routinely fail on truncated y-axes, dual scales, similar palettes, and stacked bars. Instead of using an LLM to label charts, **ChartTrap** is a deterministic Visual Task Factory that synthesizes charts, computes exact ground truth from structured data, and verifies the rendered pixels with OpenCV."

**Show:** Open the [README.md](file:///c:/Users/mohdu/OneDrive/Desktop/Visual%20Task%20Factory/README.md) Mermaid architecture diagram or the Hero section of the ChartTrap dashboard (`http://localhost:3000`). Toggle through the 4 themes (`Classic`, `Quest`, `Crimson Ronin`, `Jade Moon`).

## Beat 2: Prove Validation & Mutation Tests (0:45 – 1:45)
**Run:**
```bash
pytest -v
```
**Say:**
> "Every stage is covered by 17 unit, integration, and mutation tests. If we corrupt a ground-truth answer, paint over a bar in the PNG, blank an image, crowd axis ticks, or introduce a 0.5% near-tie, our automated sufficiency, ambiguity, RenderSpec re-derivation, and OpenCV pixel checks catch it immediately."

**Show:** Point to `outputs/validation_stats.json`:
```bash
python -m charttrap validate
```
Highlight `150/150` `RenderSpec` re-derivations and `113/113` OpenCV pixel checks passing, alongside the `152` rejected candidates logged in `outputs/rejection_log.jsonl` and `outputs/spot_check_50.csv`.

## Beat 3: Full Pipeline & Live Gemini Run (1:45 – 2:30)
**Run:**
```bash
python -m charttrap all --n 150 --seed 42 --dry-run
```
**Say:**
> "With one command—and zero API keys needed in dry-run mode—ChartTrap generates 150 balanced tasks across 8 chart types and 11 difficulty knobs, runs validation, evaluates models with async retry and caching, computes 95% Wilson confidence intervals, and exports `results.json` directly to `web/public/`."

## Beat 4: Interactive Dashboard Walkthrough (2:30 – 3:45)
**Run (if not already running):**
```bash
cd web && npm run dev
```
**On-screen beats at `http://localhost:3000`:**
1. **Difficulty Knobs (`#knobs`)**: Filter by `Axis` / `Colour` / `Layout` / `Noise` and show the **Before vs. After** baseline vs. trap-active charts.
2. **Verified Samples & Playground (`#samples`, `#playground`)**: Filter across all 150 tasks, answer a live chart question, submit, and reveal the verified gold answer alongside model predictions.
3. **Results & Failure Gallery (`#results`, `#failures`)**: Show the leaderboard (`gemini-3.5-flash-lite` at `80.0%` on the 40-task slice plus `dry-run-strong/mid/weak`), accuracy delta by knob, heatmap across question types, and open a **Task Detail Modal** showing OpenCV pixel error and model badges.
4. **Live API Note**: Show how setting `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `GEMINI_API_KEY` runs live multimodal models through `python -m charttrap eval`.
