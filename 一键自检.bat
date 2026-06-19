@echo off
setlocal
cd /d "%~dp0"
echo Running UAV-AgentLab self check...
python -m pytest -q
python -m uav_agentlab.cli compare "?? A?B?C ????????????????????? 30 ??" --models rule,ollama:gemma4:12b --output results\quick_check_compare.json
echo.
echo If you see tests passed and model comparison completed, the project is OK.
pause
