@echo off
setlocal

cd /d "%~dp0..\..\backend"

if not exist ".venv\Scripts\python.exe" (
  echo [backend] Creating virtual environment...
  py -3 -m venv .venv 2>nul || python -m venv .venv
)

call ".venv\Scripts\activate.bat"

if not exist ".venv\Scripts\uvicorn.exe" (
  echo [backend] Installing Python dependencies...
  python -m pip install --upgrade pip
  python -m pip install -r requirements.txt
) else (
  echo [backend] Python dependencies already available. Skipping install.
)

echo [backend] Starting FastAPI server on http://localhost:8000
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
