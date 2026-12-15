@echo off
title SentinelGuard Streamlit Dashboard
echo Starting SentinelGuard Streamlit Dashboard on http://localhost:8501 ...
python -m streamlit run frontend/app.py --server.port 8501
pause
