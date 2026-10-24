@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" evaluation\matching_evaluation.py --r50 --original-gallery-only
if errorlevel 1 goto failed
".venv\Scripts\python.exe" evaluation\matching_evaluation.py --r50
if errorlevel 1 (
  goto failed
)
".venv\Scripts\python.exe" evaluation\update_matching_results.py
if errorlevel 1 goto failed
start "" "%~dp0evaluation\matching.html"
exit /b 0
:failed
  echo Matching evaluation failed. Read the error above.
  pause
  exit /b 1
