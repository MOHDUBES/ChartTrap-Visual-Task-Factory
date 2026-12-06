# ChartTrap — Automated Visual Task Factory

**Author:** MOHD UBES  
**GitHub Repository:** [MOHDUBES/ChartTrap-Visual-Task-Factory](https://github.com/MOHDUBES/ChartTrap-Visual-Task-Factory)  
**Live Dashboard:** [chart-trap-visual-task-factory.vercel.app](https://chart-trap-visual-task-factory.vercel.app/)

ChartTrap is an end-to-end **visual benchmark factory and evaluation dashboard** for testing how accurately multimodal AI models (VLMs) read real-world analytics charts.

Instead of scraping noisy web images or asking an LLM to label its own questions, ChartTrap builds every chart task like a compiler:
1. Synthesizes structured business metrics (`finance`, `sales`, `health`) from deterministic seeds.
2. Renders publication-style charts (`1000x650` PNGs) under controlled visual traps while logging exact pixel geometry (`render_spec.json`).
3. Derives ground-truth answers mathematically from the structured data (never from an LLM).
4. Automatically rejects unresolvable or near-tie charts, then independently verifies answers via `RenderSpec` re-derivation and **OpenCV pixel calibration**.
5. Evaluates live models (`Anthropic`, `OpenAI`, `Google Gemini`) or offline `--dry-run` baselines, computes `95%` Wilson confidence intervals, and publishes an interactive Next.js dashboard in [`web/`](web/).

---

## Key Project Highlights

- **Zero-Circularity Ground Truth**: Answers are computed directly from structured domain numbers in Python—no LLM ever generates or labels the ground truth.
- **Dual Independent Verification**: Every chart passes two independent verification paths before entering the benchmark: (1) re-deriving the answer strictly from `render_spec.json`, and (2) reverse-calibrating rendered PNG bar/line pixels using OpenCV (`113/113` applicable tasks verified).
- **Diagnostic Trap Isolation**: Every task records exact boolean/numeric knob flags (`difficulty_score` `0.0–1.0`, `easy`/`medium`/`hard`), letting you measure exact accuracy drops when a single visual trap (like `dual_axis` or `similar_palette`) is switched on.
- **Reproducible Offline & Live Modes**: Ships with `150` pre-verified tasks and `--dry-run` baselines for zero-cost testing, plus unified async adapters for Claude, GPT, and Gemini.
- **Standalone Interactive Web App**: `web/` compiles into static HTML/JS with `results.json` and 150 PNGs in `web/public/`, needing zero backend runtime or API keys when deployed to Vercel.

---

## Why ChartTrap Exists (The Problem)

Executive finance, sales, and clinical dashboards frequently use subtle visual conventions—truncated y-axes, dual left/right y-axes, logarithmic scales, monochrome palettes, rotated labels, missing gridlines, or stacked bar segments. Frontier multimodal models often misread these charts even when the numbers are unambiguous to a careful human reader.

Existing chart QA benchmarks suffer from two common flaws:
- **Noisy web scrapes**: Mismatched captions or low-resolution screenshots.
- **Circular LLM labeling**: Using a VLM to generate or verify answers introduces model bias.

ChartTrap eliminates both by controlling the exact data-to-pixel pipeline and verifying every rendered PNG mathematically before a model ever sees it.

---

## What ChartTrap Generates (`8` Chart Types × `11` Traps × `11` Question Types)

| Dimension | Coverage Built In |
|---|---|
| **Domains (`3`)** | Finance (`Operating Revenue`, `Free Cash Flow`, `Operating Margin`), Sales (`Bookings`, `ARR`, `Win Rate`), Health (`Patient Visits`, `Admissions`, `Readmission Rate`) |
| **Chart Families (`8`)** | `bar`, `grouped_bar`, `stacked_bar`, `line`, `multi_line`, `dual_axis`, `pie_donut` (pie & donut variants), `scatter` |
| **Visual Trap Knobs (`11`)** | `truncated_y_axis`, `log_scale`, `dual_axis`, `rotated_labels` (40 deg), `similar_palette`, `far_legend`, `no_gridlines` (`gridlines_on=false`), `no_data_labels` (`data_labels_on=false`), `noise_blur_jpeg`, `small_font` (7.5pt), `many_series` (`num_series` 2–8) |
| **Question Types (`11`)** | `value_read`, `argmax`, `argmin`, `difference`, `ratio`, `percent_change`, `trend_direction`, `crossing_point`, `rank_order`, `count_above_threshold`, `stacked_segment_value` |
| **Difficulty Tiers (`3`)** | Weighted score (`0.0–1.0`) bucketed into `easy`, `medium`, and `hard` |

### Scoring & Tolerance Rules
- **Continuous numeric questions** (`value_read`, `difference`, `ratio`, `percent_change`, `stacked_segment_value`): `max(|gold| * 0.02, 0.5)` (`±2%` relative tolerance with `0.5` floor; `ratio` uses `±3%` / `0.05`, `percent_change` uses `±4%` / `1.0`).
- **Discrete / categorical questions** (`argmax`, `argmin`, `crossing_point`, `trend_direction`, `count_above_threshold`, `rank_order`): Exact match (`tolerance = 0.0`).

### Example Verified Task (`samples/ct_0001.json`)

Each accepted task bundles a `1000x650` PNG, structured task JSON, and `render_spec.json`:

- **Chart & Trap:** `health` domain · `bar` chart with `log_scale` (`difficulty_tier: "easy"`, `score: 0.188`)
- **Question (`value_read`):** *"In 'Diagnostic Turnaround & Throughput', what is the admissions for 'Pediatrics'? Answer with a number (cases)."*
- **Verified Gold Answer:** `19.4` (`numeric`, `±2%` relative tolerance / `0.5` abs floor)
- **Automated Checks:** `spec_rederivation_passed: true` (`19.4`) · `pixel_check_passed: true` (`4` bars checked via OpenCV, `max_rel_error = 0.0056` vs `tol = 0.0960`)

---

## System Architecture

ChartTrap cleanly separates **task generation & verification** (Python backend in [`charttrap/`](charttrap/)) from **visualization & exploration** (static Next.js dashboard in [`web/`](web/)), connected through verified JSON + PNG artifacts:

```mermaid
flowchart TB
  subgraph Factory["1. Visual Task Factory (Python)"]
    CFG["config.py + schemas.py<br/>YAML Settings & Pydantic Contracts"]
    GEN["domains.py + data_gen.py<br/>Seeded Data & 11 Visual Trap Knobs"]
    REN["render.py + render_draw.py + render_spec.py<br/>1000x650 PNG + Pixel Geometry Manifest"]
    QA["qa_gen.py + qa_builders*.py<br/>11 Deterministic Question Templates"]
    VAL["checks.py (filters + rederive + OpenCV pixels)<br/>Rejects Unsolvable / Near-Tie / Corrupted Charts"]
    CFG --> GEN --> REN --> QA --> VAL
  end

  subgraph Store["2. Verified Artifacts"]
    SMP["samples/<br/>150x (PNG + .json + .render_spec.json)"]
    OUT["outputs/<br/>results.json, report.md, spot_check_50.csv, figures/"]
  end

  subgraph Eval["3. Evaluation & Analysis"]
    EV["eval.py + eval_adapters.py<br/>Anthropic / OpenAI / Gemini / Dry-Run"]
    AN["analysis.py + analysis_report.py<br/>Wilson CIs, Trap Deltas, Failure Gallery"]
    EV --> AN
  end

  subgraph Web["4. Static Dashboard (web/ -> Vercel)"]
    PUB["web/public/<br/>results.json, 150 PNGs, icons, themes"]
    NEXT["Next.js 15 Static Export<br/>3D Knob Carousel, Gallery, Playground, Recharts, Modal"]
    PUB --> NEXT
  end

  VAL -->|"Accepted"| SMP
  VAL -->|"Rejected Logs"| OUT
  SMP --> EV
  AN --> OUT
  OUT -->|"sync_web_assets"| PUB
  SMP -->|"sync_web_assets"| PUB
```

### How Data Flows Across Boundaries
1. **Generate & Render (`domains.py` → `data_gen.py` → `render*.py`)**: Creates a `ChartDataset` and renders a PNG alongside `render_spec.json` containing pixel coordinates of bars, markers, ticks, and pie slices.
2. **Derive & Filter (`qa_*.py` → `checks_filters.py` → `checks_rederive.py` → `checks_pixel.py`)**: Computes the gold answer from structured numbers, filters out crowded ticks / near-ties / unreadable bands, re-derives the answer from `render_spec.json`, and calibrates PNG pixels using OpenCV (`150/150` re-derivations, `113/113` pixel checks).
3. **Evaluate & Analyze (`eval*.py` → `analysis*.py` → `pipeline.py`)**: Evaluates models with async concurrency, retries, and caching, computes `95%` Wilson CIs, and syncs `results.json` + sample PNGs into `web/public/`.
4. **Serve Statically (`web/`)**: Next.js reads `web/public/results.json` at build time (`output: "export"`) and renders a zero-API-key interactive benchmark site.

### Module Breakdown (Every Python Module <= 294 Lines)

1. **Config & Data Contracts ([`charttrap/config.py`](charttrap/config.py), [`charttrap/schemas.py`](charttrap/schemas.py))**  
   Loads YAML defaults from [`configs/default.yaml`](configs/default.yaml) and defines Pydantic v2 contracts (`ChartDataset`, `DifficultyKnobs`, `RenderSpec`, `QACandidate`, `VerificationRecord`, `TaskRecord`, `EvalPrediction`) shared across every stage.

2. **Dataset & Knob Sampling ([`charttrap/domains.py`](charttrap/domains.py), [`charttrap/data_gen.py`](charttrap/data_gen.py))**  
   Samples balanced series counts and difficulty knobs (resolving visual conflicts such as `log_scale` + `truncated_y_axis`), computes `difficulty_score` / `difficulty_tier`, and generates seeded synthetic values including clean crossings on `multi_line` charts and correlated clusters on `scatter` plots.

3. **Chart Rendering & Spec Extraction ([`charttrap/render.py`](charttrap/render.py), [`charttrap/render_draw.py`](charttrap/render_draw.py), [`charttrap/render_spec.py`](charttrap/render_spec.py))**  
   Renders each dataset via Matplotlib Agg (`1000x650`, `120 dpi`), extracts pixel bounding boxes, tick positions, data points, and pie wedge angles directly from Matplotlib's transform renderer into `render_spec.json`, and optionally applies blur, Gaussian noise, and JPEG artifacts (`noise_blur_jpeg`).

4. **Ground-Truth Question Synthesis ([`charttrap/qa_gen.py`](charttrap/qa_gen.py), [`charttrap/qa_builders.py`](charttrap/qa_builders.py), [`charttrap/qa_builders_extra.py`](charttrap/qa_builders_extra.py))**  
   Selects question types valid for each chart family and computes exact expected answers directly from structured numbers (for example, individual `stacked_segment_value` subtraction or unique `crossing_point` detection).

5. **Four Independent Verification Gates ([`charttrap/checks.py`](charttrap/checks.py), [`charttrap/checks_filters.py`](charttrap/checks_filters.py), [`charttrap/checks_rederive.py`](charttrap/checks_rederive.py), [`charttrap/checks_pixel.py`](charttrap/checks_pixel.py))**  
   - **Sufficiency Gate (`sufficiency_check`)**: Rejects blank PNGs, narrow pie slices (`< 8 deg`), crowded axis ticks (`< 12 px`), overlapping tick labels (`IoU > 0.25`), unresolvable tolerance bands without gridlines/labels, thin stacked segments (`< 10 px`), and pie `value_read` without data labels.
   - **Ambiguity Filter (`ambiguity_filter`)**: Rejects near-ties (`<= 3%`), threshold edge cases (`<= 2.5%`), tight line crossings (`< 4%` span), borderline scatter correlations (`0.30 <= |r| <= 0.48`), overlapping bars, and marker collisions under `similar_palette`.
   - **Independent Spec Re-Derivation (`rederive_answer_from_spec`)**: Recomputes the answer strictly from `render_spec.json` without touching `ChartDataset`.
   - **OpenCV Pixel Calibration (`pixel_verify_chart`)**: Reads the saved PNG with OpenCV, fits linear or log-10 regression from y-tick pixels to numeric tick values, detects bar tops/segments/markers by nearest-neighbor RGB matching, and fails the task if measured pixel error exceeds tolerance (`6%` base, `9.6%` under blur/log).

6. **Model Evaluation ([`charttrap/eval.py`](charttrap/eval.py), [`charttrap/eval_adapters.py`](charttrap/eval_adapters.py))**  
   Provides async HTTP adapters for **Anthropic** (`ANTHROPIC_API_KEY`), **OpenAI** (`OPENAI_API_KEY`), **Google Gemini** (`GEMINI_API_KEY` / `GOOGLE_API_KEY`), and offline `--dry-run` profiles (`dry-run-strong`, `dry-run-mid`, `dry-run-weak`) with semaphore concurrency, HTTP backoff retries, disk caching (`outputs/eval_cache.json`), strict JSON/`<answer>` extraction, and token/USD logging.

7. **Statistical Analysis & Asset Sync ([`charttrap/analysis.py`](charttrap/analysis.py), [`charttrap/analysis_report.py`](charttrap/analysis_report.py), [`charttrap/pipeline.py`](charttrap/pipeline.py), [`charttrap/cli.py`](charttrap/cli.py))**  
   Balances accepted tasks evenly across all 8 chart families (`min(chart_types)`), computes `95%` Wilson score confidence intervals per model, chart type, question type, difficulty tier, and trap delta, writes `outputs/results.json`, `outputs/report.md`, and matplotlib charts, exports [`outputs/spot_check_50.csv`](outputs/spot_check_50.csv), and copies `results.json` + sample PNGs to [`web/public/`](web/public/).

---

## Verified Dataset, Quality Checks & Benchmark Results

### 1. Generation & Automated Verification (`seed=42`, `outputs/validation_stats.json`)
- **Candidates Attempted:** `302` → **Accepted:** `150` (`49.67%` pass rate; `18–19` tasks per chart family)
- **Auto-Rejected:** `152` (top causes: `Pixel verification: calibration error > tolerance` = `59`, `element detection miss` = `58`, `tolerance band smaller than pixel resolution without gridlines/labels` = `20`, `near-tie` = `14`, `value too close to threshold` = `14`)
- **Independent Validation (`python -m charttrap validate`):** `150 / 150` `RenderSpec` re-derivations passed, `113 / 113` applicable OpenCV pixel checks passed (`0` failures)
- **Automated Test Suite (`pytest -v`):** `17 / 17` unit, integration, and mutation tests pass (including intentional answer corruption, PNG bar painting, blank PNGs, crowded ticks, near-ties, and unlabeled pies)
- **Human Audit Sample:** [`outputs/spot_check_50.csv`](outputs/spot_check_50.csv) exports a stratified 50-task sheet for blind manual review

### 2. Evaluation Leaderboard (`outputs/report.md` & `outputs/results.json`)

The bundled results combine a live **Google Gemini** run on a 40-task balanced slice (`5` tasks per chart family) alongside `150`-task deterministic `--dry-run` baseline profiles:

| Model | Provider | Accuracy | 95% Wilson CI | Correct / N | Avg Latency | Cost (USD) |
|---|---|---:|---:|---:|---:|---:|
| `gemini-3.5-flash-lite` | `google` (live) | **80.0%** | `[65.2%, 89.5%]` | `32 / 40` | `183.5 ms` | `$0.0047` |
| `dry-run-strong` | `dry-run` | **79.3%** | `[72.2%, 85.0%]` | `119 / 150` | `0.0 ms` | `$0.0000` |
| `dry-run-mid` | `dry-run` | **57.3%** | `[49.3%, 65.0%]` | `86 / 150` | `0.0 ms` | `$0.0000` |
| `dry-run-weak` | `dry-run` | **38.7%** | `[31.2%, 46.7%]` | `58 / 150` | `0.0 ms` | `$0.0000` |

### 3. Accuracy Breakdown by Chart Family (`outputs/report.md`)

| Chart Type | `gemini-3.5-flash-lite` (Live) | `dry-run-strong` | `dry-run-mid` | `dry-run-weak` |
|---|---:|---:|---:|---:|
| `bar` | `100.0% (n=5)` | `73.7% (n=19)` | `73.7% (n=19)` | `63.2% (n=19)` |
| `line` | `100.0% (n=5)` | `94.7% (n=19)` | `52.6% (n=19)` | `47.4% (n=19)` |
| `scatter` | `100.0% (n=5)` | `77.8% (n=18)` | `50.0% (n=18)` | `33.3% (n=18)` |
| `dual_axis` | `80.0% (n=5)` | `84.2% (n=19)` | `47.4% (n=19)` | `52.6% (n=19)` |
| `multi_line` | `80.0% (n=5)` | `73.7% (n=19)` | `42.1% (n=19)` | `15.8% (n=19)` |
| `stacked_bar` | `80.0% (n=5)` | `72.2% (n=18)` | `83.3% (n=18)` | `33.3% (n=18)` |
| `grouped_bar` | `60.0% (n=5)` | `84.2% (n=19)` | `47.4% (n=19)` | `36.8% (n=19)` |
| `pie_donut` | `40.0% (n=5)` | `73.7% (n=19)` | `63.2% (n=19)` | `26.3% (n=19)` |

> Running `python -m charttrap eval` with your own API keys followed by `python -m charttrap analyze` automatically updates `outputs/results.json`, `outputs/report.md`, and `web/public/results.json`.

---

## Interactive Web Dashboard (`web/`)

`web/` is a standalone static-export **Next.js 15 App Router** application (`Tailwind CSS`, `Framer Motion`, `Lenis`, `Recharts`, `Lucide Icons`, local `@fontsource` fonts). It reads only static files inside `web/public/` (`results.json` and `samples/*.png`) and requires **no backend server and no API keys**:

- **Hero & Overview (`#home`, `#problem`, `#pipeline`)**: Summarizes verified tasks, rejection filtering, and the 8-stage compiler workflow.
- **Difficulty Knobs Explorer (`#knobs`)**: Interactive 3D carousel across all 11 visual traps with category tabs (`Axis`, `Colour`, `Layout`, `Noise`), **Before vs. After** baseline vs. trap comparison cards, and a two-way sample marquee.
- **Verified Task Gallery (`#samples`)**: Filterable gallery across all `150` PNG charts by chart family, question type, and difficulty tier.
- **Interactive Playground (`#playground`)**: Challenge yourself on random verified tasks—enter your numeric/string/rank answer, check tolerance, and compare against gold + model predictions.
- **Results & Failure Gallery (`#results`, `#failures`)**: Model leaderboard with `95%` Wilson CIs, Recharts bar charts by chart family and trap impact delta, a `Model × Question Type` heatmap, key diagnostic cards, and the most-missed tasks gallery.
- **Task Detail Modal**: Click any chart card anywhere on the site to inspect full active traps, OpenCV pixel error, `RenderSpec` check status, and per-model predictions.
- **4 Switchable Themes & Custom Favicon**: Theme switcher (`Classic`, `Quest`, `Crimson Ronin`, `Jade Moon`) with WCAG-AA scrims, parallax layers, and custom ChartTrap favicon (`web/public/icon.svg`, `favicon.ico`, `apple-touch-icon.png`).

---

## Local Setup & CLI Reference

### 1. Python Pipeline

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt

# Run tests (17 unit, integration & mutation tests) and Ruff linter
pytest -v
ruff check charttrap tests

# Re-validate the 150 bundled samples and refresh spot_check_50.csv
python -m charttrap validate

# Regenerate outputs + sync web/public/ from existing predictions
python -m charttrap analyze

# Or run the full offline dry-run pipeline from scratch
python -m charttrap all --n 150 --seed 42 --dry-run
```

### 2. Optional Live Model Evaluation

Copy `.env.example` to `.env` (or export variables directly in your shell) before calling live providers:

```bash
cp .env.example .env
# Add ANTHROPIC_API_KEY, OPENAI_API_KEY, or GEMINI_API_KEY to your environment

# Example: evaluate Gemini on 40 tasks and merge into predictions.json
python -m charttrap eval --models gemini-3.5-flash-lite --limit 40 --concurrency 3 --append
python -m charttrap analyze
```

### 3. Web Dashboard (`web/`)

Requires **Node.js >= 20**:

```bash
cd web
npm ci
npm run lint
npm run format:check
npm run build
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## Deploying `web/` to Vercel

`web/` is configured as a self-contained static-export Next.js app (`output: "export"` in [`web/next.config.ts`](web/next.config.ts), lockfile committed in `web/package-lock.json`, no server-only environment variables):

1. Push the repository to GitHub/GitLab/Bitbucket (`.gitignore` excludes `.venv/`, `node_modules/`, `.next/`, `out/`, `.env*`, and caches).
2. In **Vercel**, click **Add New... → Project** and **Import** your repository.
3. Set **Root Directory** to `web`.
4. Set **Framework Preset** to `Next.js` and **Node.js Version** to `20.x` (or newer).
5. Leave Install Command (`npm ci`), Build Command (`npm run build`), Output Directory, and Environment Variables at defaults. (Root [`vercel.json`](vercel.json) also configures `npm --prefix web ci`, `npm --prefix web run build`, and `web/out` automatically if importing from repo root.)
6. Click **Deploy** — live at [chart-trap-visual-task-factory.vercel.app](https://chart-trap-visual-task-factory.vercel.app/).

---

## Folder Structure

```text
Visual Task Factory/
├── charttrap/                         # Core Python Visual Task Factory package
│   ├── __init__.py
│   ├── __main__.py                    # Enables `python -m charttrap`
│   ├── config.py                      # YAML config loader (ChartTrapConfig)
│   ├── schemas.py                     # Pydantic v2 models across all stages
│   ├── domains.py                     # Finance, sales & health domain templates
│   ├── data_gen.py                    # Knob sampling, difficulty score & seeded data
│   ├── render.py                      # Matplotlib chart rendering entrypoint
│   ├── render_draw.py                 # Series plotting, axes, gridlines & legends
│   ├── render_spec.py                 # Pixel geometry extraction & blur/noise/JPEG pass
│   ├── qa_gen.py                      # Question selection across 8 chart types
│   ├── qa_builders.py                 # Crossing, stacked, value, extrema & diff builders
│   ├── qa_builders_extra.py           # Trend, rank, threshold & scatter QA builders
│   ├── checks.py                      # Validation facade & spot-check CSV export
│   ├── checks_filters.py              # Sufficiency & ambiguity quality gates
│   ├── checks_rederive.py             # Second-path answer re-derivation from RenderSpec
│   ├── checks_pixel.py                # OpenCV + NumPy PNG pixel-to-tick calibration
│   ├── eval.py                        # Async/dry-run evaluation runner & EvalCache
│   ├── eval_adapters.py               # Anthropic, OpenAI, Google & DryRun adapters
│   ├── analysis.py                    # Wilson CIs, trap deltas & failure ranking
│   ├── analysis_report.py             # Evaluation charts & Markdown report generator
│   ├── pipeline.py                    # Balanced generate, validate, eval & web sync
│   └── cli.py                         # CLI argument parser & subcommand dispatch
│
├── configs/
│   └── default.yaml                   # Default seed, probabilities, tolerances & eval config
│
├── tests/                             # 17 unit, integration & mutation tests
│   ├── test_checks_and_mutation.py    # Validator & adversarial mutation tests
│   ├── test_data_gen.py               # Seed determinism & chart invariants
│   ├── test_eval_and_analysis.py      # Parsing, API key checks, Wilson CI & E2E pipeline
│   └── test_render_and_qa.py          # All 8 chart types & 11 question types coverage
│
├── samples/                           # 150 verified benchmark tasks + manifest
│   ├── manifest.json                  # Full serialized TaskRecord index
│   ├── ct_0001.png                    # Rendered 1000x650 chart PNG
│   ├── ct_0001.json                   # Task metadata, question, gold answer & checks
│   └── ct_0001.render_spec.json       # Pixel geometry manifest (`ct_0001`..`ct_0150`)
│
├── outputs/                           # Generated evaluation & audit artifacts
│   ├── results.json                   # Aggregated metrics synced to web/public/
│   ├── report.md                      # Markdown leaderboard & rejection summary
│   ├── predictions.json               # Model predictions (`gemini-3.5-flash-lite` + dry-run)
│   ├── validation_stats.json          # Pass/fail counts & rejection tallies
│   ├── rejection_log.jsonl            # Detailed per-candidate rejection log
│   ├── spot_check_50.csv              # 50-sample stratified human review sheet
│   └── figures/                       # Generated Matplotlib evaluation PNG charts
│
├── docs/                              # Architecture, validation & walkthrough docs
│   ├── TECHNICAL_EXPLANATION.md       # Design decisions & Tools/AI Usage disclosure
│   ├── VALIDATION_EVIDENCE.md         # Rejection audit & mutation test proof
│   ├── DEMO_SCRIPT.md                 # 3-4 minute demo walkthrough
│   └── PPT_OUTLINE.md                 # Presentation slide outline
│
├── web/                               # Standalone Next.js 15 App Router site (Vercel root)
│   ├── package.json                   # Node >= 20, ESLint, Prettier, Next.js build scripts
│   ├── package-lock.json              # Locked npm dependencies for `npm ci`
│   ├── next.config.ts                 # Static export (`output: "export"`) & webpack cache
│   ├── eslint.config.mjs              # ESLint 9 flat config (`no-explicit-any`, `no-console`)
│   ├── .prettierrc                    # Prettier formatting config
│   ├── tailwind.config.ts             # Custom theme CSS variable tokens
│   ├── tsconfig.json                  # Strict TypeScript config
│   ├── public/                        # Static assets served directly by Vercel
│   │   ├── results.json               # Synced benchmark results read at build time
│   │   ├── icon.svg                   # Vector ChartTrap favicon
│   │   ├── favicon.ico                # Multi-size browser favicon
│   │   ├── apple-touch-icon.png       # 180x180 touch icon
│   │   ├── samples/                   # 150 verified task PNG images
│   │   └── themes/                    # Parallax artwork (`classic`, `quest`, `crimson-ronin`, `jade-moon`)
│   └── src/
│       ├── app/
│       │   ├── globals.css            # Theme CSS variables, 3D carousel & marquee styles
│       │   ├── layout.tsx             # Local `@fontsource` fonts, metadata icons & pre-hydration theme script
│       │   └── page.tsx               # Server component reading `public/results.json`
│       ├── components/
│       │   ├── ChartTrapClient.tsx    # Top-level client shell & TaskModal state
│       │   ├── Navbar.tsx             # Sticky navigation & theme switcher trigger
│       │   ├── HeroSection.tsx        # Headline, CTAs & live verification metrics
│       │   ├── ProblemAndPipeline.tsx # Problem statement & 8-stage pipeline cards
│       │   ├── KnobsAndMarquee.tsx    # Trap filter tabs, Before/After & sample marquee
│       │   ├── Carousel3D.tsx         # Pure CSS 3D ring stage & drag/keyboard controls
│       │   ├── Carousel3DCard.tsx     # 3D card face, controls & reduced-motion fallback
│       │   ├── DualMarquee.tsx        # Dual-direction auto-scrolling marquee strip
│       │   ├── SamplesAndPlayground.tsx # Filterable 150-task gallery
│       │   ├── PlaygroundPanel.tsx    # Interactive "Try a Task" answer checker
│       │   ├── ResultsAndFailures.tsx # Leaderboard table, findings & failure gallery
│       │   ├── ResultsCharts.tsx      # Recharts bar charts & Model x Question heatmap
│       │   ├── ValidationFaqFooter.tsx # Rejection stats, FAQ accordion & footer
│       │   ├── TaskModal.tsx          # Detailed verification & model prediction modal
│       │   ├── LivingBackground.tsx   # Multi-layer parallax & pointer-reactive backdrop
│       │   ├── LivingParticles.tsx    # Theme SVG overlays & deterministic particle field
│       │   ├── ThemeModal.tsx         # Live theme picker modal
│       │   ├── ThemeProvider.tsx      # React context + `localStorage` theme persistence
│       │   └── MotionPrimitives.tsx   # Reduced-motion safe Framer Motion helpers
│       ├── lib/
│       │   ├── format.ts              # Fixed `en-US`/UTC formatters & `resolveSampleImageSrc`
│       │   ├── knobDefs.ts            # Definitions & predicates for the 11 visual traps
│       │   └── themes.ts              # Theme tokens (`Classic`, `Quest`, `Crimson Ronin`, `Jade Moon`)
│       └── types/
│           └── charttrap.ts           # TypeScript interfaces matching `results.json`
│
├── .env.example                       # Empty provider API key template
├── .gitignore                         # Ignores venv, node_modules, build artifacts, secrets & logs
├── Dockerfile                         # Python 3.11 runtime container
├── Makefile                           # Common dev, test & pipeline shortcuts
├── package.json                       # Convenience root scripts delegating to `web/`
├── pyproject.toml                     # Ruff lint rules
├── pytest.ini                         # Pytest paths & asyncio settings
├── requirements.txt                   # Pinned Python dependencies
└── vercel.json                        # Root Vercel config building & exporting `web/`
```

- [Technical Explanation & AI Usage Disclosure](docs/TECHNICAL_EXPLANATION.md)
- [Validation & Mutation Evidence](docs/VALIDATION_EVIDENCE.md)
- [Demo Walkthrough Script](docs/DEMO_SCRIPT.md)
- [Presentation Outline](docs/PPT_OUTLINE.md)
