# Fraud & AML Alert Model with Governance

This portfolio project ranks synthetic financial transactions, produces explainable alerts, and demonstrates drift, fairness, cost-based thresholds, an API, analyst decisions, and E-23 lifecycle-style governance. It uses only locally generated synthetic data and does not contain real customer or client records.

## Architecture

```mermaid
flowchart LR
  G[Synthetic generator] --> Q[Data quality]
  Q --> F[Past-only features]
  F --> S[Time split]
  S --> M[LightGBM + logistic + rules]
  M --> C[Calibration + threshold]
  C --> API[FastAPI]
  API --> DB[SQLite or Postgres-compatible database]
  API --> UI[Streamlit dashboard]
  UI --> A[Analyst decision]
```

## Quick start

### Windows PowerShell (no Make required)

```powershell
.\setup.bat
.\all.bat
.\serve.bat
```

In another terminal:

```powershell
.\dashboard.bat
```

PowerShell script alternatives are available:

```powershell
.\scripts\project.ps1 setup
.\scripts\project.ps1 all
.\scripts\project.ps1 serve
.\scripts\project.ps1 dashboard
```

### macOS/Linux or environments with Make

```bash
make setup
make all
make serve
```

In another terminal:

```bash
make dashboard
```

The API defaults to `http://localhost:8000`; interactive docs are at `/docs`. The dashboard defaults to `http://localhost:8501`.

Docker:

```bash
docker compose up --build
```

## Environment settings

Copy `.env.example` and set values externally. No secrets are hard-coded.

- `HOST`: API bind host
- `PORT`: API port
- `DATABASE_URL`: SQLAlchemy database URL, default `sqlite:///data/alerts.db`
- `DASHBOARD_API_URL`: API URL used by Streamlit
- `CORS_ORIGINS`: comma-separated browser origins

For a Postgres-compatible deployment, set `DATABASE_URL=postgresql+psycopg://user:password@host:5432/database` and provide credentials through deployment secrets.

## Results

Accuracy is not reported as the headline metric because fraud is rare and a model can appear accurate while missing fraud.

| Model | PR-AUC | ROC-AUC | Precision at 100 | Recall at 100 |
|---|---:|---:|---:|---:|
| LightGBM calibrated | 0.4909438222 | 0.7973990644 | 1.0000 | 0.2427184466 |
| Logistic baseline | 0.3696529099 | 0.6793465984 | 0.7700 | 0.1868932039 |
| Rules baseline | 0.3379483305 | 0.7455122984 | 0.8671875 | 0.2694174757 |

| Threshold | Measured value |
|---|---:|
| Validation cost minimum | 0.0 |
| 50-alert/day capacity alternative | 0.09 |

LightGBM beat both baselines on held-out PR-AUC. The cost result is intentionally reported without hiding the trade-off: 0.0 indicates broad alerting under the configured cost assumptions and may require capacity/cost review before real use.

See `docs/RESULTS.md` for the complete measured results.

## Make targets

- `make setup`: create `.venv` and install dependencies
- `make data`: generate synthetic data and quality reports
- `make train`: run the full model pipeline
- `make serve`: start FastAPI
- `make dashboard`: start Streamlit
- `make test`: run lint-free tests and docs coverage
- `make all`: data, train, tests, and docs coverage

## Decisions

- 300,000 transactions, 5,000 customers, 90 days, 0.8% fraud rate, and seed 42.
- 60/15/15-day chronological split.
- Platt calibration on validation data.
- Default review cost: 15 currency units.
- Missed-fraud cost: 5% of amount plus 50 fixed units.
- Daily analyst capacity: 50 alerts.
- Fairness bands: 0.8–1.25.
- PSI bands: stable below 0.1, amber 0.1–0.25, red above 0.25.
- SQLite is the default; SQLAlchemy enables a Postgres-compatible deployment URL.

## Screenshots

TODO: Add API Swagger screenshot.

TODO: Add dashboard alert queue screenshot.

## Limitations

- Synthetic generator patterns simplify real financial crime behavior.
- Fairness findings demonstrate methodology only and cannot replace real governance decisions.
- Cost estimates and assigned owners are placeholders.
- The cost threshold can favor more alerts depending on configured costs.
- Shap explanations should be interpreted as model contribution evidence, not proof of intent.

## Documentation

- [Architecture explained](docs/ARCHITECTURE_EXPLAINED.md)
- [Model document](docs/MODEL_DOCUMENT.md)
- [Data quality and lineage](docs/DATA_QUALITY_AND_LINEAGE.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [Data sources](docs/DATA_SOURCES.md)
- [Real results](docs/RESULTS.md)

## Resume bullets (fill from real results)

- Built and calibrated a LightGBM fraud and AML alert system that achieved **0.4909438222 PR-AUC** on held-out synthetic test data, outperforming logistic and rules baselines.
- Implemented cost and analyst-capacity threshold selection, producing a measured cost threshold of **0.0** and a capacity alternative of **0.09**.
- Built a FastAPI/Streamlit analyst workflow with audit logging, drift/fairness monitoring, and E-23 lifecycle documentation.
- TODO: Replace placeholder with a measured deployment or dashboard result if one is obtained.
