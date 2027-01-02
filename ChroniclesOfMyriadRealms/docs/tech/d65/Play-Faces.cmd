@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0faces.ps1" %*
if errorlevel 1 (
  echo Unable to start D65. Check the error above.
  pause
  exit /b 1
)
exit /b 0
