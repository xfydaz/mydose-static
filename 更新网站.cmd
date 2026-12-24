@echo off
cd /d "%~dp0"
chcp 65001 >nul
python -X utf8 build.py
if errorlevel 1 (
  pause
  exit /b 1
)
start "" "%~dp0site\index.html"
