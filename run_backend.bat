@echo off
title SentinelGuard API Backend
echo Starting SentinelGuard API on http://localhost:8000 ...
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
pause
