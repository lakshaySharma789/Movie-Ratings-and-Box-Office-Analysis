@echo off
REM Run the full pipeline, then launch the Streamlit dashboard.
setlocal
cd /d %~dp0
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python src\run_pipeline.py
if errorlevel 1 (
    echo Pipeline failed. Fix the error above and re-run.
    pause
    exit /b 1
)
echo.
echo Pipeline complete. Starting dashboard at http://localhost:8501
streamlit run app\streamlit_app.py
endlocal
