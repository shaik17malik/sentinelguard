@echo off
setlocal
cd /d "%~dp0"
title SentinelGuard API Backend
echo Starting SentinelGuard API on http://localhost:8000 ...
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
if errorlevel 1 (
  echo.
  echo Backend failed to start. Check the terminal error above.
)
pause
