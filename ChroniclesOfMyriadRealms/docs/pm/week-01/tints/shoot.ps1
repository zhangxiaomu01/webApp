param([switch]$BuildOnly)
$ErrorActionPreference='Stop'
$project=(Resolve-Path "$PSScriptRoot\..\..\..\..").Path
$env:DOTNET_CLI_HOME="$project\.godot\sdk"
$env:NUGET_PACKAGES="$project\.godot\packages"
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:DOTNET_NOLOGO='1'
if (!$env:GODOT_HOME){$env:GODOT_HOME='D:\Software\Godot_v4.8-stable_mono_win64'}
$engine=Get-ChildItem -LiteralPath $env:GODOT_HOME -Filter '*mono*console.exe'|Select-Object -First 1
$stage="$project\.godot\testing\d69pm\live"
if (!$engine){throw 'Godot .NET is required'}
& python "$PSScriptRoot\stage.py"
if($LASTEXITCODE){throw 'Run the D69 launcher with -BuildOnly first.'}
& dotnet build "$stage\Daqianlu.csproj" -v:q --nologo /p:UseSharedCompilation=false
if($LASTEXITCODE){throw 'Check source files.'}
if($BuildOnly){return}
$env:APPDATA="$stage\profile"
$gameArgs=@('--path',('"{0}"' -f $stage),'--resolution','1440x840','--position','-4000,-4000','--fixed-fps','60','--disable-vsync','--quit-after','1750','--','--realtime','--crowd','--album','--paused')
$key='album'
$p=Start-Process -FilePath $engine.FullName -ArgumentList $gameArgs -PassThru -Wait -WindowStyle Hidden -RedirectStandardOutput "$stage\$key.log" -RedirectStandardError "$stage\$key.err"
Get-Content "$stage\$key.log" -Tail 5
Get-Content "$stage\$key.err" -Head 6
if($p.ExitCode -ne 0 -or !(Select-String -LiteralPath "$stage\$key.log" -Pattern 'D69 Album complete' -Quiet)){throw 'Incomplete capture.'}
Copy-Item -LiteralPath "$stage\photo\source.json" -Destination "$stage\photo\$key-source.json"
