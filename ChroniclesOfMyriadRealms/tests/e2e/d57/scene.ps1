param(
    [string]$GodotHome = $(if ($env:GODOT_HOME) { $env:GODOT_HOME } else { 'D:\Software\Godot_v4.8-stable_mono_win64' }),
    [switch]$ParseOnly,
    [switch]$ImportOnly,
    [switch]$Trace,
    [switch]$Looks,
    [switch]$PauseCheck,
    [switch]$Light,
    [switch]$Unload,
    [switch]$Turning,
    [switch]$Levels
)
$ErrorActionPreference = 'Stop'
$old = $env:APPDATA
Push-Location -LiteralPath (Join-Path $PSScriptRoot '../../..')
try {
    $binary = Get-ChildItem -LiteralPath $GodotHome -Filter '*mono*console.exe' | Select-Object -First 1
    if (!$binary) { throw 'Godot .NET console executable required' }
    $dll = '.godot/mono/temp/bin/Debug/Daqianlu.dll'
    $asset = 'assets/HumanRealtime/Human.glb'
    $run = Join-Path '.godot/testing/d57qa' ([guid]::NewGuid().ToString('N'))
    $env:APPDATA = (New-Item -ItemType Directory -Path $run).FullName
    $log = Join-Path $env:APPDATA 'scene.log'
    $mode = if ($ImportOnly) { 'import' } elseif ($Trace) { 'trace' } elseif ($Looks) { 'outfit' } elseif ($PauseCheck) { 'freeze' } elseif ($Light) { 'light' } elseif ($Unload) { 'unload' } elseif ($Turning) { 'turning' } elseif ($Levels) { 'levels' } else { 'scene' }
    $script = "res://tests/e2e/d57/$mode.gd"
    if ($ParseOnly) {
        & $binary.FullName --headless --path . --log-file $log --check-only --script $script
        if ($LASTEXITCODE) { throw "Parse failed $log" }
        return
    }
    $inputs = @($asset)
    if (!$ImportOnly) { $inputs += $dll }
    foreach ($file in $inputs) { Write-Output "$file SHA256 $((Get-FileHash -LiteralPath $file).Hash)" }
    $fps=if ($Trace -or $Turning) {30} elseif ($Light) {10} else {60}
    & $binary.FullName --headless --path . --fixed-fps $fps --quit-after 16000 --log-file $log --script $script -- --realtime --paused
    if ($LASTEXITCODE -or !(Select-String -LiteralPath $log -Pattern "^PASS D57 $mode complete" -Quiet) -or
        (Select-String -LiteralPath $log -Pattern 'SCRIPT ERROR|^ERROR:|Unhandled exception' -Quiet)) {
        throw "Check failed. See $log"
    }
} finally {
    $env:APPDATA = $old
    Pop-Location
}
