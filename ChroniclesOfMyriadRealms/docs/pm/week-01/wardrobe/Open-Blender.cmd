@echo off
setlocal
for %%I in ("%~dp0..\..\..\..\assets\HumanWardrobe") do set "WARDROBE=%%~fI"
if not defined BLENDER_EXE set "BLENDER_EXE=%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe"
if not exist "%BLENDER_EXE%" (
  echo Blender 5.3 was not found. Set BLENDER_EXE to the full path of blender.exe.
  pause
  exit /b 1
)
if not exist "%WARDROBE%\Human.blend" goto missing
if not exist "%WARDROBE%\appearance\panel.py" goto missing
start "" "%BLENDER_EXE%" --disable-autoexec "%WARDROBE%\Human.blend" --python "%WARDROBE%\appearance\panel.py"
exit /b %errorlevel%
:missing
echo Missing wardrobe master or panel in "%WARDROBE%".
pause
exit /b 1
