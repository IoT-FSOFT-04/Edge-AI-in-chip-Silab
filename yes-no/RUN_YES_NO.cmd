@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
set "CLI=%USERPROFILE%\.silabs\slt\installs\archive\Simplicity Commander\commander.exe"
if not exist "%CLI%" set "CLI=commander.exe"
echo xG26 BRD2608A - Google Micro Speech YES/NO + EFR32 VoiceLED
echo 1. Open BLE GUI
echo 2. Flash bundled YES/NO + BLE firmware and open BLE GUI
echo 3. Build YES/NO + BLE only
echo 4. Build, flash and open BLE GUI
echo 5. Open optional serial monitor
echo 6. Exit
choice /c 123456 /n /m "Choose 1-6: "
if errorlevel 7 exit /b 1
if errorlevel 6 exit /b 0
if errorlevel 5 goto serial
if errorlevel 4 goto buildflash
if errorlevel 3 goto build
if errorlevel 2 goto bundled
if errorlevel 1 goto gui
exit /b 1
:build
"%PY%" yes-no\build_yes_no.py --profile || goto fail
pause
exit /b 0
:buildflash
"%PY%" yes-no\build_yes_no.py --profile || goto fail
set "IMAGE=yes-no\profile_build\yes_no.s37"
goto flash
:bundled
set "IMAGE=yes-no\yes_no.s37"
:flash
echo Connect only one BRD2608A. Flashing replaces the application on the kit.
"%CLI%" flash "%IMAGE%" --device EFR32MG26B510F3200IM68 || goto fail
:gui
"%PY%" -m gui.app || goto fail
exit /b 0
:serial
powershell.exe -NoProfile -STA -File "yes-no\xg26-yes-no-monitor.ps1" || goto fail
exit /b 0
:fail
echo Check the error above and yes-no\README.md.
pause
exit /b 1
