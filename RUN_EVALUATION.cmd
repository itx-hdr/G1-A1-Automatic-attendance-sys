@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" evaluation\run_evaluation.py
if errorlevel 1 goto failed
".venv\Scripts\python.exe" scripts\verify.py
if errorlevel 1 goto failed
".venv\Scripts\python.exe" evaluation\ipc_demo.py
if errorlevel 1 goto failed
start "" "%~dp0evaluation\index.html"
echo Evaluation completed. Refresh an already-open viewer to see the new run.
pause
exit /b 0
:failed
echo Evaluation failed. Read evaluation\results logs before presenting.
pause
exit /b 1
