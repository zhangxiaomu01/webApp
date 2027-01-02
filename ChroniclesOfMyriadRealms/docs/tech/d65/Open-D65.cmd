@echo off
setlocal
for %%I in ("%~dp0..\..\..\assets\HumanWardrobe") do set "WARDROBE=%%~fI"
if not defined BLENDER_EXE set "BLENDER_EXE=%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe"
if not exist "%BLENDER_EXE%" (
  echo Blender 5.3 was not found. Set BLENDER_EXE to the full path of blender.exe.
  pause
  exit /b 1
)
if not exist "%WARDROBE%\Human-D65.blend" goto missing
if not exist "%WARDROBE%\appearance\panel.py" goto missing
if not exist "%~dp0panel_d65.py" goto missing
start "" "%BLENDER_EXE%" --disable-autoexec "%WARDROBE%\Human-D65.blend" --python "%~dp0panel_d65.py"
exit /b %errorlevel%
:missing
echo Missing Human-D65.blend or wardrobe panel. Keep the project folder structure.
pause
exit /b 1
