# Architecture Explained — The Lunchroom Monitor Story

## 1. Story

Imagine a school lunchroom. The school makes 300,000 pretend lunch purchases. **Synthetic Customer Cards** are the students, **transactions** are purchases, and the **model** is a lunchroom monitor with a checklist. It compares each purchase with the student's usual habit, spots unusual purchases, gives a reason, and asks a teacher for the final decision. The API is the monitor's walkie-talkie, the database is the notebook, the dashboard is the teacher's desk, and drift/fairness checks are school inspections.

## 2. Big picture

```mermaid
flowchart LR
  G[Generator creates pretend cards] --> Q[Quality inspector]
  Q --> F[Feature helper]
  F --> T[Time split]
  T --> M[Model and threshold]
  M --> A[API monitor]
  A --> D[Dashboard desk]
  D --> H[Human teacher decides]
  H --> L[Database audit notebook]
```

1. A synthetic purchase is created or received.
2. The quality inspector checks it is complete and sensible.
3. Features describe what is unusual compared with the customer's past.
4. The model gives a score and the threshold decides if it becomes an alert.
5. The dashboard shows reasons and the analyst records Confirm, False positive, or Escalate.

## 3. Journey of one transaction

1. **A customer swipes a card:** `TransactionRequest` validates the JSON shape in `src/fraudaml/api/schemas.py`.
2. **The monitor checks the form:** `validate_incoming` in `api/main.py` checks channel, category, country, and amount.
3. **Past behavior is found:** `engineer_features` uses prior transactions only.
4. **The AML book is checked:** `structuring_flags` looks for transfers just below the reporting threshold.
5. **The model calculates a risk score:** `train_baselines` created the model in `train.py`; `score_one` calls it in `api/main.py`.
6. **The threshold decides:** a score at or above `model_card.threshold` creates an alert.
7. **A reason is written:** `top_reasons` and `translate_feature` explain unusual features.
8. **The notebook is filled:** `AlertStorage.write_audit` hashes inputs and stores the score and model version.
9. **The teacher decides:** `record_decision` stores Confirmed Fraud, False Positive, or Escalate.

## 4. Glossary

- **Fraud:** A transaction that appears intended to steal or misuse funds. Example: a stolen card makes a purchase.
- **Alert:** A case sent to a person for review, not proof of guilt.
- **Model:** A learned pattern-ranking system.
- **Feature:** One useful fact about a transaction, such as amount ratio or velocity.
- **Class imbalance:** Very few fraud examples compared with normal examples.
- **Threshold:** The score cut-off that turns a score into an alert.
- **SHAP:** A method that explains how much each feature pushed a score up or down.
- **Calibration:** Adjusting raw model confidence into more useful probability values.
- **Drift:** When new data stops looking like training data.
- **PSI:** Population Stability Index; a green/amber/red score for distribution changes.
- **Fairness:** Checking whether groups receive similar alert/false-positive/true-positive outcomes.
- **False positive:** A normal transaction that the model incorrectly alerts.
- **API:** A program doorway for requests and responses.
- **Audit log:** A notebook record of who or what scored a transaction and what happened.
- **Human-in-the-loop:** A person makes the final decision instead of the machine alone.
- **LightGBM:** A fast decision-tree model.
- **PR-AUC:** How well the model ranks fraud before normal transactions across thresholds.
- **SQLAlchemy:** A Python library that talks to SQLite or Postgres-like databases.
- **DATABASE_URL:** An environment setting that chooses the database location or server.

## 5. Folder and file map

- `PROJECT_BRIEF.md`: Original project requirements.
- `Makefile`: One-command setup and pipeline shortcuts.
- `requirements.txt`: Python packages.
- `pyproject.toml`: Package/lint/test settings.
- `Dockerfile`: Container image for the API and dashboard.
- `docker-compose.yml`: Runs API and dashboard together.
- `configs/config.yaml`: Tunable seed, data, cost, drift, and fairness settings.
- `src/fraudaml/config.py`: YAML and environment settings.
- `src/fraudaml/data_generation.py`: Creates synthetic customers and transactions.
- `src/fraudaml/data_quality.py`: Data quality reports.
- `src/fraudaml/features.py`: Leakage-safe customer features.
- `src/fraudaml/rules.py`: Structuring rules.
- `src/fraudaml/split.py`: Chronological train/validation/test split.
- `src/fraudaml/train.py`: Baselines, LightGBM, and calibration.
- `src/fraudaml/threshold.py`: Cost and capacity threshold sweep.
- `src/fraudaml/explain.py`: Plain-English feature reasons.
- `src/fraudaml/drift.py`: PSI monitoring.
- `src/fraudaml/fairness.py`: Group fairness metrics.
- `src/fraudaml/evaluate.py`: Metrics and charts.
- `src/fraudaml/registry.py`: Save/load model artifacts.
- `src/fraudaml/api/main.py`: FastAPI endpoints.
- `src/fraudaml/api/schemas.py`: Request/response formats.
- `src/fraudaml/api/storage.py`: Database notebook.
- `src/fraudaml/dashboard/app.py`: Streamlit analyst console.
- `scripts/run_full_pipeline.py`: End-to-end training script.
- `scripts/simulate_drift.py`: Creates drifted data.
- `scripts/check_docs_coverage.py`: Guarantees this document lists every public function.
- `docs/*`: Governance and run documentation.

## 6. Every public function in detail

### Configuration and data
- **load_config:** Plain English: reads the settings sheet. Why: prevents hard-coded numbers. Input: YAML path. Output: dictionary. Calls: `validate_config`; called by scripts.
- **validate_config:** Plain English: checks required setting types and fraud-rate range. Why: bad knobs should fail early. Input: dictionary. Output: none or error.
- **get_runtime_settings:** Plain English: reads host, port, database, API URL, and CORS from environment. Why: deployment can change settings without code edits. Input: environment variables. Output: `RuntimeSettings`.
- **generate_customers:** Plain English: creates pretend customer habits. Why: unusual behavior needs a normal baseline. Input: customer count and seed. Output: customer table.
- **generate_synthetic_data:** Plain English: creates 300,000-time-style transactions and labels patterns. Why: the project needs safe, repeatable training data. Input: configuration. Output: transactions and customers.
- **transcripts_safe_indices:** Plain English: makes a list of all row positions. Why: AML candidate selection needs legal random indices. Input: count. Output: NumPy positions.
- **completeness:** Plain English: looks for blank required values. Why: missing values can break models. Input/output: table/result.
- **uniqueness:** Plain English: finds duplicate transaction IDs. Why: duplicates would inflate records.
- **validity:** Plain English: checks amounts and allowed categories. Why: nonsense values create nonsense alerts.
- **consistency:** Plain English: checks country and customer formats. Why: malformed joins and scores become wrong.
- **timeliness:** Plain English: rejects future timestamps. Why: future or impossible events can leak time.
- **referential:** Plain English: ensures a customer row exists. Why: features otherwise have no baseline.
- **run_quality_checks:** Plain English: runs all six inspectors. Input: transactions/customers/max. Output: result list.
- **write_quality_report:** Plain English: writes JSON and Markdown reports. Why: reviewers need readable evidence.

### Features and rules
- **structuring_flags:** Plain English: marks repeat transfer amounts just below 10,000. Why: mirrors an AML-style warning. Input: table/threshold. Output: table with flags.
- **engineer_features:** Plain English: builds past-only facts for each purchase. Why: live data should not see the future. Input: transactions/customers/threshold. Output: enriched table.
- **time_split:** Plain English: cuts rows into oldest 60, middle 15, newest 15 days. Why: prevents random/time leakage. Input: table/days. Output: three tables.

### Model and threshold
- **train_baselines:** Plain English: trains logistic and LightGBM models. Why: measured candidates prove value. Input: train/validation. Output: models and validation scores.
- **calibrate:** Plain English: fits Platt logistic calibration. Why: raw model values become probability-like scores.
- **rules_only_score:** Plain English: scores simple rule combinations. Why: shows a transparent non-model baseline.
- **sweep_thresholds:** Plain English: calculates cost at 101 cutoffs. Why: one cutoff may alert too much or too little.
- **select_cost_threshold:** Plain English: chooses least-cost cutoff. Why: balances analyst review against missed fraud.
- **apply_capacity_constraint:** Plain English: chooses cheapest cutoff within daily alert capacity. Why: a queue cannot exceed staffing capacity.
- **metrics_table:** Plain English: calculates PR-AUC, ROC-AUC, precision at 100 and recall at 100. Why: accuracy is not headline for rare fraud.
- **plot_pr_curve:** Plain English: saves precision/recall chart.
- **plot_cost_curve:** Plain English: saves cost-versus-threshold chart.
- **save_artifacts:** Plain English: saves model, calibrator, and card JSON.
- **load_artifacts:** Plain English: loads model and card for API use.

### Explain, drift, and fairness
- **translate_feature:** Plain English: turns a feature name into a sentence.
- **top_reasons:** Plain English: returns up to five strongest non-zero reasons.
- **psi:** Plain English: compares old/new number distributions. Why: detects changing data. Input: arrays/bins. Output: PSI number.
- **feature_psi:** Plain English: calculates PSI for every listed feature.
- **status_for_psi:** Plain English: maps PSI to green/amber/red.
- **fairness_metrics:** Plain English: calculates group alert/FPR/TPR and ratios.
- **flag_fairness:** Plain English: flags ratios outside 0.8–1.25.
- **plain_finding:** Plain English: writes a short fairness paragraph.

### API and database
- **validate_incoming:** Plain English: rejects unsupported channel/category/country. Input: Pydantic transaction. Output: none or 422.
- **score_one:** Plain English: enriches and scores one transaction. Output: score/reasons/request ID.
- **health:** Plain English: returns API status and model version. Output: JSON.
- **model_info:** Plain English: returns model card summary.
- **score:** Plain English: scores, audits, and may store an alert.
- **score_batch:** Plain English: scores a list of transactions.
- **alerts:** Plain English: returns open/filtered alerts by descending score.
- **decision:** Plain English: validates and stores an analyst decision.
- **monitoring_summary:** Plain English: combines drift, fairness, and open-alert count.
- **AlertStorage.write_audit:** Plain English: writes one input-hash audit row.
- **AlertStorage.create_alert:** Plain English: inserts open alert and returns ID.
- **AlertStorage.get_alerts:** Plain English: reads alert rows sorted by score.
- **AlertStorage.record_decision:** Plain English: closes alert and stores analyst decision.

### Scripts
- **main** in `scripts/run_full_pipeline.py`: Runs generation, quality, features, split, training, threshold, plots, drift, and fairness.
- **main** in `scripts/generate_data.py`: Generates quality-checked raw data.
- **main** in `scripts/simulate_drift.py`: Creates shifted amount/country data.
- **main** in `scripts/check_docs_coverage.py`: Fails if public symbols are missing here.
- **public_symbols:** Reads AST and lists public functions/method names.
- **main** in `scripts/run_pipeline.py`: Legacy small data/training entry point.

## 7. API endpoints and examples

- `GET /health`: `{status:"ok",model_version:"0.1.0"}`.
- `GET /model-info`: version, threshold, training date, metrics.
- `POST /score`: example body with transaction fields; response has score, is_alert, threshold, reasons, model_version, request_id.
- `POST /score/batch`: `{transactions:[{...},{...}]}`.
- `GET /alerts?status=open`: list sorted by score.
- `POST /alerts/1/decision`: `{decision:"false_positive",note:"Known refund"}`.
- `GET /monitoring/summary`: latest drift/fairness/open-count snapshot.

The dashboard calls these endpoints with Python `requests`. SQLite stores alerts, decisions, and audit logs. Postgres or another SQLAlchemy-compatible URL can be selected using `DATABASE_URL`.

## 8. Cost money logic

Suppose 100 cases are reviewed: 80 normal and 20 fraud. False alert costs 15. Missed fraud costs 5% of amount plus 50. A threshold of 0.9 alerts 30 cases at cost `30×15 = 450`; missed 10 fraud cases with $100 amounts cost `10×(5+50)=550`, total $1,000. A threshold of 0.7 alerts 45 cases, cost $675, and misses 5 cases, cost $275, total $950. The lower total would be chosen. This is a simplified example; real costs require policy approval.

## 9. Fair, safe, and working

- **Explainability:** reasons translate features and avoid hidden raw secrets.
- **Drift:** PSI is green below 0.1, amber 0.1–0.25, red above 0.25.
- **Fairness:** group alert/FPR/TPR ratios are checked against 0.8–1.25.
- **Data quality:** six rules run before training and incoming scoring.
- **Human-in-the-loop:** analysts can confirm, reject, or escalate.

## 10. What could go wrong?

1. Synthetic patterns do not represent real criminals.
2. Cost threshold 0.0 could create too many analyst reviews.
3. Label noise reduces model learning.
4. Data quality checks may miss semantic errors.
5. SHAP explanations describe model behavior, not intent.
6. Drift thresholds need real-domain tuning.
7. Fairness ratios alone cannot capture policy harm.
8. An unavailable database may stop scoring.
9. A stale model may remain deployed during long monitoring gaps.
10. Postgres migration needs schema and operational testing.

## 11. How to run it

1. `python -m venv .venv`
2. `.\.venv\Scripts\python -m pip install -r requirements.txt`
3. `.\.venv\Scripts\python -m pip install -e .`
4. `make data`
5. `make train`
6. `make serve`
7. Open `http://localhost:8000/docs` and `GET /health`
8. In another terminal run `make dashboard`
9. Open `http://localhost:8501`
10. Run `make test`
