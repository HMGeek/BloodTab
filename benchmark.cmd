@echo off
setlocal
cd /d "%~dp0"
if not exist build\bloodtab.exe call build.cmd
if not exist build\bloodtab.exe exit /b 1
call npm install --prefix build/baseline --ignore-scripts --no-audit --no-fund chrome-devtools-mcp@1.15.0 || exit /b 1
python -m venv build\venv || exit /b 1
build\venv\Scripts\python -m pip install -r bench\requirements.txt || exit /b 1
if /i "%~1"=="--live4399" (
    build\venv\Scripts\python -X utf8 -u bench\live4399.py --live || exit /b 1
    build\venv\Scripts\python -X utf8 bench\report4399.py .playwright-mcp\live4399.json || exit /b 1
    exit /b 0
)
build\venv\Scripts\python -X utf8 -u bench\compare.py || exit /b 1
build\venv\Scripts\python -X utf8 bench\isolated.py || exit /b 1
build\venv\Scripts\python -X utf8 bench\report.py
