@echo off
set HOST=%HOST%
if "%HOST%"=="" set HOST=0.0.0.0
set PORT=%PORT%
if "%PORT%"=="" set PORT=8000
.venv\Scripts\python.exe -m uvicorn fraudaml.api.main:app --reload --host %HOST% --port %PORT%
