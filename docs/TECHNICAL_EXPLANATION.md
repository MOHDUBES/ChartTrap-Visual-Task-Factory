# ChartTrap — Technical Explanation

**Author:** MOHD UBES

## 1. Problem & Practical Impact
Business, finance, sales, and clinical dashboards rely heavily on visual charts. When multimodal AI agents read dashboards to automate executive summaries, triage hospital metrics, or flag financial anomalies, subtle chart design choices—such as a truncated y-axis, dual y-axes with mismatched scales, perceptually close monochrome palettes, or stacked bars requiring segment subtraction—cause misreads. Existing chart QA benchmarks often scrape web images with noisy alt-text or rely on LLMs to synthesize questions and answers, introducing circular validation bias.

**ChartTrap** treats chart benchmark construction as a deterministic **Visual Task Factory**:
1. Synthesize structured domain data (`ChartDataset`) from a deterministic seed.
2. Render the PNG alongside an exact pixel-coordinate geometry manifest (`RenderSpec`).
3. Derive questions and ground-truth answers purely from the structured JSON data.
4. Filter out visually unresolvable or near-tie renders.
5. Independently verify both the `RenderSpec` answer and the actual PNG pixels via OpenCV.

## 2. Architecture & Design Decisions
- **Pydantic v2 Schemas (`charttrap/schemas.py`)**: Strict contracts between `data_gen`, `render`, `qa_gen`, `checks`, `eval`, and `analysis`.
- **Stratified Balanced Generation (`charttrap/pipeline.py`)**: During generation, the factory always selects the chart type with the fewest currently accepted tasks, ensuring balanced coverage across all 8 chart families (`18-19` tasks per family in the 150-task dataset) even when harder chart types experience higher rejection rates.
- **Controlled Variation Strategy (11 Difficulty Knobs)**:
  - Axis traps: `truncated_y_axis`, `log_scale` (1-2-5 `LogLocator` ticks), `dual_axis`.
  - Colour & density traps: `similar_palette` (monochrome blue/red families), `num_series` (`2-8`).
  - Layout traps: `rotated_labels` (40 deg), `far_legend`, `gridlines_on` (off), `data_labels_on` (off).
  - Visual degradation traps: `small_font` (7.5pt), `noise_blur_jpeg` (Gaussian blur + noise + JPEG compression artifacts).
- **Tolerance & Strict Answer Parsing (`charttrap/checks.py`, `charttrap/eval.py`)**:
  - Continuous numeric reads allow `max(|gold| * 0.02, 0.5)`.
  - Exact counts (`count_above_threshold`), categorical labels (`argmax`, `argmin`, `crossing_point`, `trend_direction`), and rankings (`rank_order`) require exact match (`tolerance = 0.0`).
  - `parse_model_answer` extracts JSON (`{"answer": ...}`) or `<answer>...</answer>` tags and normalizes formatting.

## 3. Independent Validation Methodology
1. **Programmatic Sufficiency Gate (`charttrap/checks_filters.py`)**: Verifies image dimensions and non-blank variance, minimum tick pixel spacing (`>= 12 px`), x-axis tick label integrity and non-overlap (`IoU <= 0.25`), tolerance-to-pixel resolution when gridlines and labels are off, stacked segment height (`>= 10 px`), and data labels for pie/donut exact percentage `value_read`.
2. **Ambiguity Filter (`charttrap/checks_filters.py`)**: Rejects top-2 near-ties (`<= 3%`), threshold edge cases (`<= 2.5%`), tight line crossings (`< 4%` of span), borderline scatter correlations (`0.30 <= |r| <= 0.48`), overlapping bar geometry, and multi-line marker collisions under `similar_palette`.
3. **Second-Path Re-Derivation (`charttrap/checks_rederive.py`)**: Recomputes the expected answer exclusively from `render_spec.json` without reading `ChartDataset`.
4. **OpenCV + NumPy Pixel Calibration (`charttrap/checks_pixel.py`)**: Fits linear or log-10 regression mapping pixel-y coordinates to axis tick values, isolates bar/marker pixels by nearest-neighbor RGB matching, and checks relative error against tolerance (`113/113` applicable tasks pass).
5. **Mutation Testing (`tests/test_checks_and_mutation.py`)**: Verifies that corrupted answers, painted-over bars, blank PNGs, crowded ticks, near-ties, and unlabeled pie percentage tasks are caught by the validators.

## 4. Tools and AI Usage

### Author Responsibilities (`MOHD UBES`)
- Problem framing, benchmark specification, selection of the 8 chart families, 11 visual trap knobs, and 11 reasoning question types.
- Verification design decisions: dual-path `RenderSpec` answer re-derivation, OpenCV pixel calibration tolerance rules, and mutation test scenarios.
- Manual spot-check workflow design (`outputs/spot_check_50.csv`) and live Gemini API evaluation configuration and key management.

### Coding Agents & Models Used to Build the Project
- **Antigravity coding agent (Gemini models)**: Assisted with Python pipeline scaffolding, Matplotlib/OpenCV verification implementation, pytest test authoring, Next.js/Tailwind/Recharts interactive dashboard UI, and the code cleanup/modularization pass.

### Libraries & Frameworks
- **Python**: `matplotlib` (Agg), `Pillow`, `opencv-python-headless`, `numpy`, `pydantic`, `PyYAML`, `httpx`, `pytest`, `ruff`.
- **Frontend (`web/`)**: Next.js 15 (App Router, static export), React 19, TypeScript, Tailwind CSS, Framer Motion, Lenis, Recharts, Lucide icons, ESLint, Prettier.

### Models Used for Evaluation
- **Live Multimodal Model**: `gemini-3.5-flash-lite` (Google Gemini REST API) evaluated across a 40-task balanced slice (`32/40 = 80.0%`, 95% Wilson CI `[65.2%, 89.5%]`, `$0.0047`).
- **Offline Deterministic Baselines (`--dry-run`)**: `dry-run-strong` (`119/150 = 79.3%`), `dry-run-mid` (`86/150 = 57.3%`), and `dry-run-weak` (`58/150 = 38.7%`) across all 150 verified tasks.

## 5. Limitations & Future Work
- OpenCV pixel calibration currently verifies the 6 Cartesian bar/line chart families (`113/150` tasks in the 150-task dataset); extending geometric wedge-angle pixel verification to `pie_donut` and marker-centroid verification to `scatter` is straightforward future work.
- The current `outputs/results.json` combines a 40-task live `gemini-3.5-flash-lite` run with 150-task `--dry-run` baselines; running full 150-task live evaluations across Anthropic, OpenAI, and Google models is ready via `python -m charttrap eval` once provider API keys are exported.
