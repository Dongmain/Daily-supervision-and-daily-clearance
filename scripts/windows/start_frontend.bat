@echo off
setlocal

cd /d "%~dp0..\..\frontend"

if not exist "node_modules" (
  echo [frontend] Installing Node dependencies...
  call npm install
) else (
  echo [frontend] Node dependencies already available. Skipping install.
)

echo [frontend] Starting Vite dev server on http://localhost:5173
call npm run dev -- --host 0.0.0.0 --port 5173
