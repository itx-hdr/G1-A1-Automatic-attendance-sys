@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP.cmd first.
  pause
  exit /b 1
)
if "%~1"=="" (
  ".venv\Scripts\python.exe" evaluation\video_evaluation.py
) else (
  ".venv\Scripts\python.exe" evaluation\video_evaluation.py --video "%~1"
)
if errorlevel 1 (
  echo Video evaluation failed. Read the error above.
  pause
  exit /b 1
)
start "" "%~dp0evaluation\video.html"
