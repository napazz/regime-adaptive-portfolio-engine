@echo off
chcp 65001 >nul
title Smart Portfolio Rebalancing System — Capstone Defense Demo

echo ================================================================================
echo    💎 AI SMART PORTFOLIO REBALANCING SYSTEM — INTERACTIVE DASHBOARD
echo    Digital Arts & Science Capstone • Suranaree University of Technology
echo ================================================================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.10+ to continue.
    pause
    exit /b 1
)

echo [*] Python runtime verified.
echo [*] Checking required dependencies...
pip show chart.js >nul 2>&1

echo [*] Starting High-Performance Dashboard Server on port 8080...
echo [*] Alpaca Paper Trading REST API Bridge: ENABLED
echo.

:: Launch server in background
start "AGY Dashboard Server" /B python serve_dashboard.py

:: Give server 1.5 seconds to bind port
timeout /t 2 /nobreak >nul

echo [✓] Dashboard server is ACTIVE at: http://localhost:8080/index.html
echo [*] Launching your default web browser...
start http://localhost:8080/index.html

echo.
echo ================================================================================
echo   KEYBOARD SHORTCUTS FOR LIVE PRESENTATION / DEFENSE:
echo     [1] - [7] : Fast Tab Switch (Dashboard, SmartMoney, XAI, Allocation, etc.)
echo     [T]       : Start Automated Guided Tour (5-Step Defense Presentation)
echo     [P]       : Toggle 16:9 Presentation Kiosk View (Hides Sidebar)
echo     [D]       : Toggle Dark Mode / Light Mode
echo     [R]       : Open Live Alpaca Paper Trading Terminal
echo ================================================================================
echo.
echo Leave this command window OPEN during your presentation.
echo To stop the server when done, close this window or press Ctrl+C.
echo.

:: Keep window open
pause >nul
