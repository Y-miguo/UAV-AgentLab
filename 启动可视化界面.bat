@echo off
setlocal
cd /d "%~dp0"
title UAV-AgentLab Dashboard
where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found in PATH.
  echo Please install Python or run this from your Anaconda Prompt.
  pause
  exit /b 1
)
echo ===============================================
echo   UAV-AgentLab Dashboard
echo ===============================================
echo.
echo Project folder: %cd%
echo Web address:    http://127.0.0.1:8765
echo.
echo The browser will open automatically.
echo Keep this window open while using the dashboard.
echo Press Ctrl+C to stop.
echo.
start "" "http://127.0.0.1:8765"
python -m uav_agentlab.cli dashboard --host 127.0.0.1 --port 8765
pause
