# Model Document — Portfolio Governance Record

> **Portfolio project — structured around the OSFI E-23 model lifecycle. This document is not a compliance claim or certification.**

## 1. Model identification and inventory

| Field | Value |
|---|---|
| Name | Fraud & AML Alert Model |
| Version | 0.1.0 |
| Purpose | Rank synthetic transactions and produce analyst-review alerts |
| Status | Development/demo |
| Date | 2026-11-26 |
| Owner/developer/reviewer/user | TODO: Name/role placeholders |

## 2. Risk rating

Assigned tier: **Medium–High portfolio demonstration**. Reason: financial decisions, fraud/AML labels, and customer-sensitive patterns increase impact; synthetic data reduces external harm; LightGBM and SHAP add moderate complexity. Real deployment requires independent review.

## 3. Design

Intended use: synthetic analyst triage only. Out of scope: real credit decisions, legal conclusions, or automated adverse action. Data: only generated synthetic records. Known limits: generator patterns may simplify real behavior and group ratios do not prove fairness in production.

## 4. Development

LightGBM and logistic baselines are trained on 60 days; Platt calibration and thresholds use 15 validation days; 15 test days remain held out. Baselines and held-out metrics are in `docs/RESULTS.md`. Alert thresholds minimize the configured review and missed-fraud cost on validation data, with an analyst-capacity alternative.

## 5. Review/validation

Tests cover generation, quality, leakage, splits, thresholds, drift, fairness, explanations, API validation, storage, and audit. Independent review should inspect held-out data, feature definitions, calibration, cost assumptions, fairness, and rollback.

## 6. Deployment

FastAPI serves scores; Streamlit provides a human queue. Settings and database location come from environment variables. The API audit log is append-only conceptually. Analysts make final decisions. Rollback is restoring the prior artifact directory and container image.

## 7. Monitoring

Monitor PSI, alert volume, precision/recall when labels arrive, fairness ratios, API errors, and database health. Synthetic thresholds: PSI 0.1 watch and 0.25 red. TODO: notification channel and review cadence.

## 8. Decommission

Retire for sustained poor performance, repeated material drift, unresolved governance issues, or replaced methodology. Archive model card, artifact, validation/test outputs, audit logs, and this document.

## 9. Explainability and limitations

Plain-English reasons explain alert features. SHAP/feature contributions are not causal proof. False positives cause analyst cost; missed fraud can cause financial harm. Synthetic fairness and data do not replace real governance decisions.

## 10. Change log

- 2026-11-26: Initial 0.1.0 portfolio implementation.
