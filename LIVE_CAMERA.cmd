@echo off
cd /d "%~dp0"
set "cameraIndex=0"
if not "%~1"=="" set "cameraIndex=%~1"
".venv\Scripts\python.exe" evaluation\live_demo.py --camera %cameraIndex%
if errorlevel 1 pause
