param([string]$GodotHome = $(if ($env:GODOT_HOME) { $env:GODOT_HOME } else { "D:\Software\Godot_v4.8-stable_mono_win64" }), [switch]$Region)
# Build Daqianlu.csproj first. Each run uses its own save root under ignored test output.
$ErrorActionPreference = "Stop"
$oldAppData = $env:APPDATA
Push-Location -LiteralPath (Join-Path $PSScriptRoot "../..")
try {
    $exe = Get-ChildItem -LiteralPath $GodotHome -Filter "*mono*console.exe" | Select-Object -First 1
    if (!$exe) { throw "Godot 4.8 .NET console executable not found" }
    if (!(Test-Path ".godot/mono/temp/bin/Debug/Daqianlu.dll")) { throw "Run dotnet build Daqianlu.csproj first" }
    $path = Join-Path $PSScriptRoot ("obj/scene-" + [Guid]::NewGuid().ToString("N"))
    $env:APPDATA = (New-Item -ItemType Directory -Path $path -Force).FullName
    $log = Join-Path $path "godot.log"
    $scriptPath = if ($Region -or (Test-Path "src/Region.cs")) { "res://tests/e2e/region/scene.gd" } else { "res://tests/e2e/scene.gd" }
    & $exe.FullName --headless --path . --fixed-fps 30 --quit-after 3000 --log-file $log --script $scriptPath
    if ($LASTEXITCODE -ne 0 -or !(Select-String -LiteralPath $log -Pattern "^PASS scene complete" -Quiet)) {
        throw "Scene acceptance failed. See $log"
    }
    if (Select-String -LiteralPath $log -Pattern "SCRIPT ERROR|^ERROR:|Unhandled exception" -Quiet) {
        throw "Godot reported errors. See $log"
    }
} finally {
    $env:APPDATA = $oldAppData
    Pop-Location
}
