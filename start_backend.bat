@echo off
chcp 65001 >nul
cd /d "%~dp0backend"
echo Starting Fitness Agent Backend...
python main.py
pause
