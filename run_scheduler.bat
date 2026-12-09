@echo off
REM ============================================================================
REM Daily Sales Simulator Scheduler - Windows Batch Script
REM ============================================================================
REM This script runs the automated scheduler that generates and inserts
REM sales data into the database every day at midnight.

setlocal enabledelayedexpansion

REM Set project directory
set PROJECT_DIR=%~dp0
cd /d "%PROJECT_DIR%"

REM Create output directory if needed
if not exist "output" mkdir output
if not exist "output\daily_sales" mkdir output\daily_sales

REM Log file
set LOG_FILE=output\scheduler_runs.log

echo. >> "%LOG_FILE%"
echo ===================================================================== >> "%LOG_FILE%"
echo Scheduler Started: %date% %time% >> "%LOG_FILE%"
echo ===================================================================== >> "%LOG_FILE%"

REM Run the scheduler
python simulator\scheduler.py >> "%LOG_FILE%" 2>&1

REM Capture exit code
set EXIT_CODE=%ERRORLEVEL%

echo. >> "%LOG_FILE%"
echo Scheduler Stopped: %date% %time% (Exit Code: %EXIT_CODE%) >> "%LOG_FILE%"
echo ===================================================================== >> "%LOG_FILE%"

REM Return exit code
exit /b %EXIT_CODE%
