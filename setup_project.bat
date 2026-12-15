@echo off
REM Create a virtual environment and install project requirements.
setlocal
cd /d %~dp0
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found. Install Python 3.10+ from python.org and re-run.
    pause
    exit /b 1
)
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Setup complete. Run run_project.bat to build everything and open
echo the dashboard.
pause
endlocal
