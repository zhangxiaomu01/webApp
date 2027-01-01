param([string]$GodotHome = $(if ($env:GODOT_HOME) {$env:GODOT_HOME} else {"D:\Software\Godot_v4.8-stable_mono_win64"}))
$ErrorActionPreference = 'Stop'
$previous = $env:APPDATA
Push-Location -LiteralPath (Join-Path $PSScriptRoot '../../..')
try {
    $binary = Get-ChildItem -LiteralPath $GodotHome -Filter '*mono*console.exe' | Select-Object -First 1
    if (!$binary -or !(Test-Path -LiteralPath '.godot/mono/temp/bin/Debug/Daqianlu.dll')) {
        throw 'Use Godot 4.8 .NET with a previously built game'
    }
    $run = Join-Path '.godot/testing/d42-qa' ([guid]::NewGuid().ToString("N"))
    $env:APPDATA = (New-Item -ItemType Directory -Path $run -Force).FullName
    $log = Join-Path $env:APPDATA 'scene.log'
    & $binary.FullName --headless --path . --fixed-fps 30 --quit-after 900 --log-file $log --script res://tests/e2e/white-robe-motion/scene.gd -- --weapon-study --paused
    if ($LASTEXITCODE -ne 0 -or !(Select-String -LiteralPath $log -Pattern '^PASS scene complete' -Quiet) -or
        (Select-String -LiteralPath $log -Pattern 'SCRIPT ERROR|^ERROR:|Unhandled exception' -Quiet)) {
        throw "Scene check failed. See $log"
    }
} finally {
    $env:APPDATA = $previous
    Pop-Location
}
