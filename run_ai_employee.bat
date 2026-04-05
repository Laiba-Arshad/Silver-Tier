@echo off
TITLE AI Employee Orchestrator - Silver Tier
cd /d "%~dp0"

echo [1/3] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    pause
    exit /b
)

echo [2/3] Checking environment variables...
if not exist .env (
    echo WARNING: .env file not found. Make sure to set your credentials.
)

echo [3/3] Starting AI Employee Orchestrator...
echo.
echo =======================================================
echo   AI Employee is now ACTIVE and watching your Vault.
echo   Keep this window open for autonomous operation.
echo   Press Ctrl+C to stop the system.
echo =======================================================
echo.

python scripts/orchestrator.py

pause
