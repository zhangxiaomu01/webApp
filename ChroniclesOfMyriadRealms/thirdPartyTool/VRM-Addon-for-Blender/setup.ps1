param([string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Blender -PathType Leaf)) { throw "Blender not found: $Blender" }
if (Get-Process -Name blender -ErrorAction SilentlyContinue) { throw 'Close Blender before configuring the VRM repository.' }
$zip = Join-Path $PSScriptRoot 'VRM_Addon_for_Blender-Extension-4_10_8.zip'
if (-not (Test-Path -LiteralPath $zip)) {
    Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/saturday06/VRM-Addon-for-Blender/releases/download/v4.10.8/VRM_Addon_for_Blender-Extension-4_10_8.zip' -OutFile $zip -TimeoutSec 90
}
if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne '46ed8b2aa6d1fadb7dc6e22b43959fef28561b97241cb822835558d8f4a93f3b') {
    throw 'Unexpected release checksum. No files were installed.'
}
$target = Join-Path $PSScriptRoot 'extensions\vrm'
if (-not (Test-Path -LiteralPath $target)) {
    Expand-Archive -LiteralPath $zip -DestinationPath $target
}
& $Blender -b --python-exit-code 2 -P (Join-Path $PSScriptRoot 'enable.py') -- --save
if ($LASTEXITCODE -ne 0) { throw 'VRM registration failed.' }
& $Blender -b --python-exit-code 2 -P (Join-Path $PSScriptRoot 'verify.py')
if ($LASTEXITCODE -ne 0) { throw 'VRM round-trip check failed.' }
