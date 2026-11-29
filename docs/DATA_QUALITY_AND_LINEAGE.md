# Data Quality and Lineage

## Rules

| Rule | Purpose | Bad-row action | Runs in |
|---|---|---|---|
| Completeness | Required columns contain values | Report bad rows; critical failure stops training | Training and API |
| Uniqueness | Transaction ID is unique | Report duplicate IDs; critical failure stops training | Training and API |
| Validity | Amount, channel, merchant category are valid | Report bad values; critical failure stops training | Training and API |
| Consistency | Country and customer IDs use expected formats | Report bad values | Training and API |
| Timeliness | No future or unparseable timestamps | Report bad rows | Training and API |
| Referential | Customer exists in customer table | Report missing customer IDs | Training |

Reports are written to `data/processed/data_quality_report.json` and `.md`.

## Lineage

```mermaid
flowchart LR
  G[Synthetic generator] --> R[Raw transactions and customers]
  R --> Q[Quality checks]
  Q --> F[Strictly past features]
  F --> S60[Train 60 days]
  F --> S15[Validation 15 days]
  F --> T15[Test 15 days]
  S60 --> M[LightGBM and baselines]
  S15 --> C[Calibration and threshold]
  T15 --> E[Held-out metrics]
  M --> API[FastAPI scorer]
  C --> API
  API --> AL[Open alerts]
  AL --> D[Dashboard]
  D --> A[Analyst decision]
  A --> L[Audit log and feedback]
```

## Dataset ownership

| Dataset/table | Owner placeholder | Refresh | Downstream use |
|---|---|---|---|
| Synthetic transactions | TODO: Model owner | On `make data` | Quality, features, training |
| Synthetic customers | TODO: Data owner | On `make data` | Feature baselines |
| Alert/decision tables | TODO: Operations owner | Each API call | Analyst workflow, feedback |
| Audit log | TODO: Model operations owner | Every score | Governance review |
