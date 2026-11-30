@echo off
setlocal
set "RECORDER_PYTHON=%~dp0..\..\.venv\Scripts\python.exe"
if not exist "%RECORDER_PYTHON%" (
  echo Missing training_pc\.venv\Scripts\python.exe. See README.md for setup.
  pause
  exit /b 1
)
"%RECORDER_PYTHON%" "%~dp0capture_gui.py"
if errorlevel 1 pause
