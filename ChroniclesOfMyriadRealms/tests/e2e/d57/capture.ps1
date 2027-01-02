param(
    [Parameter(Mandatory)][string]$Source,
    [string]$GodotHome=$(if ($env:GODOT_HOME) { $env:GODOT_HOME } else { 'D:\Software\Godot_v4.8-stable_mono_win64' })
)
$ErrorActionPreference='Stop'
$game=(Resolve-Path -LiteralPath $Source).Path
$bin=Get-ChildItem -LiteralPath $GodotHome -Filter '*mono*win64.exe' | Select-Object -First 1
if (!$bin) { throw 'Godot .NET executable required' }
$folder=(New-Item -ItemType Directory -Path (Join-Path $game ('.godot/testing/d57qa/jade-'+[guid]::NewGuid().ToString('N')))).FullName
$profile=(New-Item -ItemType Directory -Path (Join-Path $folder 'profile')).FullName
$log=Join-Path $folder 'engine.log'
Write-Output $folder
$start=New-Object System.Diagnostics.ProcessStartInfo
$start.FileName=$bin.FullName
$start.WorkingDirectory=$game
$start.WindowStyle='Hidden'
$start.UseShellExecute=$false
$start.CreateNoWindow=$true
$start.RedirectStandardError=$true
$start.EnvironmentVariables['APPDATA']=$profile
$start.EnvironmentVariables['D57QA_DIR']=$folder
$start.Arguments="--resolution 1440x840 --position -16000,-16000 --fixed-fps 60 --path . --log-file `"$log`" --script res://tests/e2e/d57/jade.gd --quit-after 1400 -- --realtime --paused"
$proc=[System.Diagnostics.Process]::Start($start)
$stderr=$proc.StandardError.ReadToEndAsync()
$proc.WaitForExit()
$stderr.Result | Set-Content -LiteralPath (Join-Path $folder 'stderr.log') -Encoding UTF8
Get-Content $log | Select-Object -Last 6
if ($proc.ExitCode -or $stderr.Result.Contains('ERROR:') -or !(Select-String -LiteralPath $log -Pattern '^PASS D57 jade capture complete' -Quiet)) { throw "Failed capture $folder" }
