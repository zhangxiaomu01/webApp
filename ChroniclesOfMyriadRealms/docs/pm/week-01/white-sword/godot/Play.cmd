@echo off
setlocal
pushd "%~dp0" || exit /b 1
if not defined GODOT_HOME set "GODOT_HOME=D:\Software\Godot_v4.8-stable_mono_win64"
set "SWORD_GODOT="
for %%G in ("%GODOT_HOME%\Godot*console.exe") do if exist "%%~fG" set "SWORD_GODOT=%%~fG"
if not defined SWORD_GODOT for %%G in ("%GODOT_HOME%\Godot*.exe") do if exist "%%~fG" set "SWORD_GODOT=%%~fG"
if not defined SWORD_GODOT for %%G in (godot.exe) do set "SWORD_GODOT=%%~$PATH:G"
if not defined SWORD_GODOT (
 echo Cannot find Godot 4.8. Set GODOT_HOME to its installation folder.
 popd
 pause
 exit /b 1
)
"%SWORD_GODOT%" --path . -- %*
set "RC=%ERRORLEVEL%"
popd
if not "%RC%"=="0" pause
exit /b %RC%
