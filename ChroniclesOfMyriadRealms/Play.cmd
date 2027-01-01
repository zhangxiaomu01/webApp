@echo off
setlocal
pushd "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\run.ps1"
if errorlevel 1 (
  echo Could not start the game. See the message above and check Godot .NET 4.8 and .NET SDK 10.
  pause
)
popd
endlocal
