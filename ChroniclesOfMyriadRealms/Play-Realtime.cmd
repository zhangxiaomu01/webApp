@echo off
setlocal
pushd "%~dp0" || exit /b 1
if not defined GODOT_HOME set "GODOT_HOME=D:\Software\Godot_v4.8-stable_mono_win64"
set "STUDY_GODOT="
for %%G in ("%GODOT_HOME%\*mono*console.exe") do if exist "%%~fG" set "STUDY_GODOT=%%~fG"
if not defined STUDY_GODOT (
  echo Set GODOT_HOME to the folder containing Godot 4.8 .NET.
  goto failed
)
set "DOTNET_CLI_HOME=%CD%\.godot\sdk"
set "NUGET_PACKAGES=%CD%\.godot\packages"
set "DOTNET_CLI_TELEMETRY_OPTOUT=1"
set "DOTNET_GENERATE_ASPNET_CERTIFICATE=false"
set "DOTNET_ADD_GLOBAL_TOOLS_TO_PATH=false"
set "DOTNET_NOLOGO=1"
dotnet build Daqianlu.csproj --nologo -v:q /p:UseSharedCompilation=false
if errorlevel 1 goto failed
set "STUDY_FLAGS="
if /i "%~1"=="--realtime-verify" set "STUDY_FLAGS=--headless"
"%STUDY_GODOT%" %STUDY_FLAGS% --resolution 1440x840 --path . -- --realtime %*
if errorlevel 1 goto failed
popd
exit /b 0
:failed
echo Cannot launch the realtime demo. Check .NET SDK 10 and Godot 4.8 .NET.
popd
pause
exit /b 1
