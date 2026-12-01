@echo off
REM Runs every sensing-aware routing experiment (Experiment 15) in this window.
REM Safe to close and start again: finished runs are skipped.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python -m pip install -q "scipy>=1.10"
python experiments\run_sensing_all.py
echo.
echo Finished. Results are in results\sensing\ (SUMMARY.md and the pictures).
pause
