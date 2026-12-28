@echo off
setlocal
cd /d "%~dp0"
choice /c 123 /m "1 Monitor only, 2 Flash bundled YES/NO and monitor, 3 Exit"
if errorlevel 3 exit /b
if errorlevel 2 goto flash
if errorlevel 1 goto monitor
exit /b 1
:flash
set "CLI=%USERPROFILE%\.silabs\slt\installs\archive\Simplicity Commander\commander.exe"
if not exist "%CLI%" set "CLI=commander.exe"
"%CLI%" flash yes_no.s37 --device EFR32MG26B510F3200IM68 || goto fail
:monitor
powershell.exe -NoProfile -STA -File ".\xg26-yes-no-monitor.ps1" || goto fail
exit /b 0
:fail
pause
exit /b 1
