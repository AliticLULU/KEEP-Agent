@echo off
chcp 65001 >nul
cd /d "%~dp0frontend"
echo Starting Fitness Agent Frontend...
npm run dev
pause
