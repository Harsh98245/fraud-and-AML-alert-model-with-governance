param(
    [ValidateSet("setup", "data", "train", "test", "serve", "dashboard", "all")]
    [string]$Action = "all"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$Python = Join-Path $Root ".venv\Scripts\python.exe"

switch ($Action) {
    "setup" {
        python -m venv .venv
        & $Python -m pip install --upgrade pip
        & $Python -m pip install -r requirements.txt
        & $Python -m pip install -e .
    }
    "data" { & $Python scripts\generate_data.py }
    "train" { & $Python scripts\run_full_pipeline.py }
    "test" {
        & $Python -m ruff check src scripts tests
        & $Python -m pytest
        & $Python scripts\check_docs_coverage.py
    }
    "serve" {
        $HostName = if ($env:HOST) { $env:HOST } else { "0.0.0.0" }
        $PortNumber = if ($env:PORT) { $env:PORT } else { "8000" }
        & $Python -m uvicorn fraudaml.api.main:app --reload --host $HostName --port $PortNumber
    }
    "dashboard" { & $Python -m streamlit run src\fraudaml\dashboard\app.py --server.port 8501 }
    "all" {
        & $Python scripts\generate_data.py
        & $Python scripts\run_full_pipeline.py
        & $Python -m ruff check src scripts tests
        & $Python -m pytest
        & $Python scripts\check_docs_coverage.py
    }
}
