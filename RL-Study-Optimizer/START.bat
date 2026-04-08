@echo off
REM RL Study Optimizer - Quick Launch Script

echo.
echo ============================================
echo  RL Study Optimizer - Dashboard Launcher
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

echo [1/3] Checking dependencies...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo [2/3] Installing dependencies...
    pip install -q -r requirements.txt
    echo Dependencies installed!
) else (
    echo Dependencies already installed!
)

echo.
echo [3/3] Starting dashboard...
echo Opening http://localhost:8501
echo.
echo Press Ctrl+C to stop
echo.

python -m streamlit run app/dashboard.py --logger.level=warning

pause
