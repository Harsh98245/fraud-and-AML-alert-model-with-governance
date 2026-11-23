.PHONY: setup data train serve dashboard test all lint docs

setup:
	python -m venv .venv
	.venv/Scripts/python -m pip install --upgrade pip
	.venv/Scripts/python -m pip install -r requirements.txt
	.venv/Scripts/python -m pip install -e .

data:
	.venv/Scripts/python scripts/run_pipeline.py --step data

train:
	.venv/Scripts/python scripts/run_pipeline.py --step train

serve:
	.venv/Scripts/python -m uvicorn fraudaml.api.main:app --reload --host 0.0.0.0 --port 8000

dashboard:
	.venv/Scripts/python -m streamlit run src/fraudaml/dashboard/app.py --server.port 8501

lint:
	.venv/Scripts/python -m ruff check src scripts tests

docs:
	.venv/Scripts/python scripts/check_docs_coverage.py

test:
	.venv/Scripts/python -m pytest
	.venv/Scripts/python scripts/check_docs_coverage.py

all: data train test
