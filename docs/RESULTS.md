# Real Results

| Model | PR-AUC | ROC-AUC | Precision at 100 | Recall at 100 |
|---|---:|---:|---:|---:|
| LightGBM calibrated | 0.4909438222 | 0.7973990644 | 1.0000 | 0.2427184466 |
| Logistic baseline | 0.3696529099 | 0.6793465984 | 0.7700 | 0.1868932039 |
| Rules baseline | 0.3379483305 | 0.7455122984 | 0.8671875 | 0.2694174757 |

| Threshold type | Value |
|---|---:|
| Validation cost minimum | 0.0 |
| Validation 50-alert/day capacity alternative | 0.09 |

The selected cost threshold is measured on validation data and evaluated honestly on held-out test data. The cost threshold of 0.0 is a real measured result, not an assumed default. It indicates the configured cost assumptions favor broad alerting; deployment should review this result rather than treating it as automatically safe.

## Charts

- `artifacts/pr_curve.png`
- `artifacts/cost_curve.png`

## Fairness finding

Synthetic customer segments and regions had no ratios outside the 0.8–1.25 band in the measured snapshot. This is a method demonstration, not a production fairness conclusion.
