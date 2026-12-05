# ChartTrap Evaluation Report (**Includes Dry-Run Baselines**)

- **Total Verified Tasks**: 150
- **Models Evaluated**: dry-run-mid, dry-run-strong, dry-run-weak, gemini-3.5-flash-lite
- **Validation Pass Rate**: 49.67% (150/302 candidates)

## Leaderboard (with 95% Wilson CI)

| Model | Provider | Accuracy | 95% CI | Correct / N | Avg Latency (ms) | Cost (USD) |
|---|---|---:|---:|---:|---:|---:|
| gemini-3.5-flash-lite | google | 80.0% | [65.2%, 89.5%] | 32/40 | 183.5 | $0.0047 |
| dry-run-strong | dry-run | 79.3% | [72.2%, 85.0%] | 119/150 | 0.0 | $0.0000 |
| dry-run-mid | dry-run | 57.3% | [49.3%, 65.0%] | 86/150 | 0.0 | $0.0000 |
| dry-run-weak | dry-run | 38.7% | [31.2%, 46.7%] | 58/150 | 0.0 | $0.0000 |

## Accuracy by Chart Type

| Chart Type | dry-run-mid | dry-run-strong | dry-run-weak | gemini-3.5-flash-lite |
|---|---:|---:|---:|---:|
| bar | 73.7% (n=19) | 73.7% (n=19) | 63.2% (n=19) | 100.0% (n=5) |
| dual_axis | 47.4% (n=19) | 84.2% (n=19) | 52.6% (n=19) | 80.0% (n=5) |
| grouped_bar | 47.4% (n=19) | 84.2% (n=19) | 36.8% (n=19) | 60.0% (n=5) |
| line | 52.6% (n=19) | 94.7% (n=19) | 47.4% (n=19) | 100.0% (n=5) |
| multi_line | 42.1% (n=19) | 73.7% (n=19) | 15.8% (n=19) | 80.0% (n=5) |
| pie_donut | 63.2% (n=19) | 73.7% (n=19) | 26.3% (n=19) | 40.0% (n=5) |
| scatter | 50.0% (n=18) | 77.8% (n=18) | 33.3% (n=18) | 100.0% (n=5) |
| stacked_bar | 83.3% (n=18) | 72.2% (n=18) | 33.3% (n=18) | 80.0% (n=5) |

## Validation Rejection Breakdown

- `Pixel verification: calibration error > tolerance`: 59
- `Pixel verification: element detection miss`: 58
- `Value tolerance band smaller than pixel resolution without gridlines/labels`: 20
- `Near-tie between top/bottom two values`: 14
- `Value too close to threshold`: 14
- `Rank order near-tie`: 9
- `Crossing point gap too small to resolve visually`: 5
- `Near-tie in stacked totals`: 5
- `Pie/donut exact percentage value_read requires data labels on`: 3
- `Pie/donut slices too close in percentage`: 2
- `Near-tie in scatter series means`: 1
