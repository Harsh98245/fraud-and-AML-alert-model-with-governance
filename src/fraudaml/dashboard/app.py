"""Streamlit analyst dashboard for alerts and model monitoring."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

from fraudaml.config import get_runtime_settings


settings = get_runtime_settings()
api_url = settings.dashboard_api_url

st.set_page_config(page_title="Fraud & AML Analyst Console", layout="wide")
st.title("Fraud & AML Analyst Console")

alert_tab, detail_tab, cost_tab, monitor_tab, fairness_tab, about_tab = st.tabs([
    "Alert queue", "Alert detail", "Cost and threshold", "Monitoring", "Fairness", "About",
])

with alert_tab:
    st.subheader("Open alert queue")
    if st.button("Create demo alert"):
        try:
            response = requests.post(f"{api_url}/alerts/demo", timeout=3)
            st.success(response.json())
        except requests.RequestException as error:
            st.error(str(error))
    try:
        status = requests.get(f"{api_url}/status", timeout=3).json()
        st.write(status)
    except requests.RequestException:
        st.error("API not reachable")
    st.info("No open alerts. Start the API and score a transaction to populate the queue.")

with detail_tab:
    st.subheader("Alert detail")
    st.write("Choose an alert from the queue, inspect reasons, and record a human decision.")
    alert_id = st.number_input("Alert ID", min_value=1, step=1)
    decision = st.selectbox("Decision", ["confirmed_fraud", "false_positive", "escalate"])
    note = st.text_input("Analyst note")
    if st.button("Submit decision"):
        try:
            response = requests.post(f"{api_url}/alerts/{int(alert_id)}/decision", json={"decision": decision, "note": note}, timeout=3)
            st.success(response.json())
        except requests.RequestException as error:
            st.error(str(error))

with cost_tab:
    st.subheader("Cost and threshold")
    curve_path = Path("artifacts/threshold_curve.csv")
    if curve_path.exists():
        curve = pd.read_csv(curve_path)
        threshold = st.slider("What-if threshold", 0.0, 1.0, 0.5)
        st.line_chart(curve.set_index("threshold")[["cost"]])
        st.write({"what_if_threshold": threshold})
    else:
        st.info("Run `make train` to create the cost curve.")

with monitor_tab:
    st.subheader("Drift monitoring")
    drift_path = Path("artifacts/drift.json")
    if drift_path.exists():
        drift = json.loads(drift_path.read_text())
        st.dataframe(pd.DataFrame(drift.get("features", [])), use_container_width=True)
        st.metric("Current alert rate", f"{drift.get('alert_rate', 0):.2%}")
    else:
        st.info("No drift snapshot yet.")

with fairness_tab:
    st.subheader("Fairness snapshot")
    fairness_path = Path("artifacts/fairness.json")
    if fairness_path.exists():
        fairness = json.loads(fairness_path.read_text())
        st.write(fairness.get("finding_segment", ""))
        st.write(fairness.get("finding_region", ""))
        st.json(fairness)
    else:
        st.info("Run `make train` to create a fairness snapshot.")

with about_tab:
    st.subheader("About")
    st.write("This portfolio demo is a human-in-the-loop fraud and AML alert system built with synthetic data.")
    st.markdown("See `docs/MODEL_DOCUMENT.md` and `docs/ARCHITECTURE_EXPLAINED.md`.")
