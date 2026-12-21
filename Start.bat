@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python app.py --open
) else (
  py app.py --open
)
pause
