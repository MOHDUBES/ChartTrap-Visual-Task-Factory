# ChartTrap — Validation Evidence

**Author:** MOHD UBES

All metrics below come directly from the deterministic `seed=42` pipeline run (`python -m charttrap generate --n 150 --seed 42` / `python -m charttrap validate`) and `pytest -v`.

## 1. Automated Generation & Filtering Summary (`outputs/validation_stats.json`)

| Metric | Observed Value |
|---|---:|
| Random Seed | `42` |
| Candidate Charts Attempted | `302` |
| Verified Tasks Accepted | `150` |
| Candidates Rejected by Gates | `152` |
| Acceptance Pass Rate | `49.67%` |
| RenderSpec Re-Derivation Passed | `150 / 150` (`100%`) |
| OpenCV Pixel Calibration Applicable | `113 / 150` (Cartesian bar/line charts) |
| OpenCV Pixel Calibration Passed | `113 / 113` (`100%`) |
| Post-Generation Validation Failures | `0` |

## 2. Rejection Reason Breakdown (`outputs/rejection_log.jsonl`)

| Rejection Gate / Reason | Rejected Count |
|---|---:|
| `Pixel verification: calibration error > tolerance` | 59 |
| `Pixel verification: element detection miss` | 58 |
| `Value tolerance band smaller than pixel resolution without gridlines/labels` | 20 |
| `Near-tie between top/bottom two values` | 14 |
| `Value too close to threshold` | 14 |
| `Rank order near-tie` | 9 |
| `Crossing point gap too small to resolve visually` | 5 |
| `Near-tie in stacked totals` | 5 |
| `Pie/donut exact percentage value_read requires data labels on` | 3 |
| `Pie/donut slices too close in percentage` | 2 |
| `Near-tie in scatter series means` | 1 |

## 3. Automated Test & Mutation Verification (`pytest -v`)

All **17 / 17** unit, integration, and mutation tests pass (`tests/`):

### Mutation & Validator Tests (`tests/test_checks_and_mutation.py`)
- `test_clean_bar_passes_all_validators`: Confirms clean rendered bars pass sufficiency, ambiguity, spec re-derivation, and OpenCV pixel checks.
- `test_mutation_corrupted_answer_caught_by_rederivation`: Multiplies ground-truth answer by `1.25`; proves `rederive_answer_from_spec` rejects the mismatch.
- `test_mutation_corrupted_bar_image_caught_by_pixel_check`: Paints white over the top 45% of the first bar in the PNG via OpenCV; proves `pixel_verify_chart` detects the visual tampering.
- `test_mutation_blank_image_caught_by_sufficiency`: Overwrites PNG with solid white; proves `sufficiency_check` catches blank renders.
- `test_mutation_crowded_ticks_caught_by_sufficiency`: Compresses y-axis tick positions to 3px spacing; proves `sufficiency_check` catches unreadable axes.
- `test_mutation_near_tie_caught_by_ambiguity_filter`: Injects top-2 values within 0.5%; proves `ambiguity_filter` catches near-ties.
- `test_mutation_pie_without_labels_value_read_caught`: Disables pie data labels on a `value_read` question; proves `sufficiency_check` rejects insufficient visual evidence.
- `test_spot_check_csv_export`: Verifies `export_spot_check_csv` exports expected reviewer schema columns.

### Data, Render, QA, Eval & Analysis Tests (`tests/test_data_gen.py`, `tests/test_render_and_qa.py`, `tests/test_eval_and_analysis.py`)
- `test_deterministic_data_generation`: Verifies reproducible generation from fixed seeds.
- `test_chart_type_structural_invariants`: Verifies structural constraints across all 8 chart types.
- `test_render_all_chart_types`: Verifies Matplotlib rendering and `RenderSpec` generation across all 8 chart families.
- `test_qa_generation_all_question_types`: Verifies deterministic QA derivation across all 11 question types.
- `test_parse_model_answer_and_tolerance`: Verifies JSON/`<answer>` extraction and tolerance matching.
- `test_missing_api_keys_raise_env_error`: Ensures missing provider keys fail fast with `EnvironmentError`.
- `test_wilson_ci_bounds`: Verifies 95% Wilson CI bounds and zero-sample edge case.
- `test_end_to_end_dry_run_and_analysis`: Exercises generate -> validate -> cached dry-run eval -> analysis end-to-end.
- `test_google_adapter_and_eval_limit_append`: Verifies `GoogleAdapter` payload/header handling and `--limit` / `--append` merging.

## 4. Manual Spot-Check Audit Template (`outputs/spot_check_50.csv`)

A seeded 50-task stratified sample is exported to `outputs/spot_check_50.csv` with columns:
`id, image_path, chart_type, question_type, difficulty_tier, active_traps, question, gold_answer, answer_type, tolerance, human_verified_ok, human_answer, visual_trap_note, reviewer_notes`

### Reviewer Checklist
1. Open `image_path` without looking at `gold_answer` first.
2. Confirm all required axis ticks, legend entries, and labels are legible.
3. Record your independent reading in `human_answer`.
4. Compare `human_answer` against `gold_answer` (within `tolerance`) and mark `human_verified_ok` as `TRUE` or `FALSE`.
5. Log any subtle visual edge case in `reviewer_notes`.
