@echo off
title LLM Based Intelligent Tutoring System
cd /d "%~dp0"
echo =======================================================
echo  Starting LLM Based Intelligent Tutoring System...
echo =======================================================

IF EXIST venv\Scripts\python.exe (
    venv\Scripts\python.exe run.py
) ELSE (
    py run.py 2>nul || python run.py
)
pause
