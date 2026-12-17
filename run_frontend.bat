@echo off
setlocal
cd /d "%~dp0"
title SentinelGuard Dashboard
echo Starting SentinelGuard Dashboard on http://localhost:8501 ...
python -m streamlit run frontend/app.py --server.port 8501
if errorlevel 1 (
  echo.
  echo Dashboard failed to start. Check the terminal error above.
)
pause
