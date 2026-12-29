@echo off
setlocal
cd /d "%~dp0"
if not exist build\bloodtab.exe call build.cmd
if not exist build\bloodtab.exe exit /b 1
call npm install --prefix build/baseline --ignore-scripts --no-audit --no-fund chrome-devtools-mcp@1.15.0 || exit /b 1
python -m venv build\venv || exit /b 1
build\venv\Scripts\python -m pip install -r bench\requirements.txt || exit /b 1
if /i "%~1"=="--workflows" (
    build\venv\Scripts\python -X utf8 -u bench\workflows.py || exit /b 1
    exit /b 0
)
if /i "%~1"=="--parallel" (
    build\venv\Scripts\python -X utf8 -u bench\parallel.py --live || exit /b 1
    exit /b 0
)
if /i "%~1"=="--scale" (
    build\venv\Scripts\python -X utf8 -u bench\scale.py --live || exit /b 1
    exit /b 0
)
if /i "%~1"=="--todomvc" (
    build\venv\Scripts\python -X utf8 -u bench\todomvc.py --live || exit /b 1
    build\venv\Scripts\python -X utf8 bench\report_todomvc.py .playwright-mcp\todomvc.json || exit /b 1
    exit /b 0
)
build\venv\Scripts\python -X utf8 -u bench\compare.py || exit /b 1
build\venv\Scripts\python -X utf8 bench\isolated.py || exit /b 1
build\venv\Scripts\python -X utf8 bench\report.py
