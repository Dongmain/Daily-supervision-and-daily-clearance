@echo off
setlocal

set "SCRIPT_DIR=%~dp0"

start "Agent Demo Backend" cmd /k ""%SCRIPT_DIR%start_backend.bat""
start "Agent Demo Frontend" cmd /k ""%SCRIPT_DIR%start_frontend.bat""

echo Started backend and frontend in separate windows.

