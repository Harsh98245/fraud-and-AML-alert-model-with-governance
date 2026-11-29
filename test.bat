@echo off
.venv\Scripts\python.exe -m ruff check src scripts tests
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe scripts\check_docs_coverage.py
