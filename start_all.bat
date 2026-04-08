@echo off
setlocal

echo ============================================================
echo   🚀 STARTING ALL PROJECTS - UNIFIED HUB DASHBOARD 🚀
echo ============================================================

:: Unified Startup Script (Single Port: 5000)
echo [1/1] Starting Unified Project Hub Server...
start "Project Hub" cmd /k "cd /d d:\major && python main.py"

:: Wait for server to start, then open the hub
timeout /t 5 /nobreak > nul
start http://localhost:5000/

echo ============================================================
echo   ✅ Unified Server initiated at http://localhost:5000/
echo ============================================================
pause
