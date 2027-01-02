@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0crowd.ps1" %*
if errorlevel 1 (
  echo Unable to start the crowd preview. Check the error above.
  pause
  exit /b 1
)
exit /b 0
