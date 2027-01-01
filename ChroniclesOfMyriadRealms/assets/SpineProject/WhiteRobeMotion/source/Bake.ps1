# Run from PowerShell 7 with a Spine 4.3.26 command-line executable.
param([Parameter(Mandatory)][string]$SpineCli, [string]$Output, [switch]$PortableLauncher)
$ErrorActionPreference = 'Stop'
if (!$Output) { $Output = Join-Path (Get-Location) ('motion-' + (Get-Date -Format 'yyyyMMdd-HHmmss')) }
$tool = (Resolve-Path -LiteralPath $SpineCli).Path
$run = (New-Item -ItemType Directory -Path $Output).FullName
function Invoke-MotionExport([string[]]$options) {
    $params = @('-u','4.3.26')
    if ($PortableLauncher) { $params = @('--wait','--') + $params }
    for ($i=0; $i -lt $options.Length; $i++) {
        $item = $options[$i]
        if ($i -gt 0 -and $options[$i-1] -in @('-i','-o','-e') -and $item -ne 'json') {
            $item = '"' + (Join-Path $run $item) + '"'
        }
        $params += $item
    }
    $p = Start-Process -FilePath $tool -ArgumentList $params -Wait -PassThru -WindowStyle Hidden
    if ($p.ExitCode -ne 0) { throw 'Spine export failed' }
}
function Invoke-MotionNode([string[]]$options) {
    & node @options
    if ($LASTEXITCODE -ne 0) { throw "Failed to run $($options[0])" }
}
Push-Location $run
try {
    Copy-Item -LiteralPath "$PSScriptRoot/../images" -Destination $run -Recurse
    foreach ($model in @('actor','short','tall')) { Invoke-MotionNode @("$PSScriptRoot/rig.cjs",$model) }
    foreach ($dir in @('bake','game','preview','final')) { New-Item -ItemType Directory $dir | Out-Null }
    Copy-Item -LiteralPath images -Recurse -Destination bake
    $doc = Get-Content WhiteRobeMotion.json -Raw | ConvertFrom-Json -AsHashtable
    $doc.slots += @{name='registration';bone='root';attachment='jade'}
    $doc.skins[0].attachments.registration = @{jade=@{y=-64;width=88;height=312;scaleX=.16;scaleY=.095}}
    $doc | ConvertTo-Json -Depth 60 -Compress | Set-Content bake/WhiteRobeMotion.json -Encoding utf8NoBOM
    Invoke-MotionExport @('-i','WhiteRobeMotion.json','-o','WhiteRobeMotion.spine','-r',
        '-i','short.json','-o','short.spine','-r','-i','tall.json','-o','tall.spine','-r',
        '-i','bake/WhiteRobeMotion.json','-o','bake/Bake.spine','-r')
    $jobs = @('-i','WhiteRobeMotion.spine','-o','final/readback','-e','json')
    foreach ($key in $doc.animations.Keys) {
        New-Item -ItemType Directory "bake/$key" | Out-Null
        $jobs += @('-i','bake/Bake.spine','-o',"bake/$key/frame",'-e',"$key.json")
    }
    foreach ($key in @('short','WhiteRobeMotion','tall')) {
        $setting = Get-Content great-attack.json -Raw | ConvertFrom-Json
        $setting.skeleton = $key
        $setting.scale = 55
        if ($key -eq 'short') { $setting.skin = 'indigo' }
        $setting | ConvertTo-Json | Set-Content "final/$key.json" -Encoding utf8NoBOM
        New-Item -ItemType Directory "final/$key" | Out-Null
        $jobs += @('-i',"$key.spine",'-o',"final/$key/frame",'-e',"final/$key.json")
    }
    Invoke-MotionExport $jobs
    Copy-Item final/readback/WhiteRobeMotion.json -Destination $run
    Invoke-MotionNode @("$PSScriptRoot/atlas.cjs",'bake','game')
    Invoke-MotionNode @("$PSScriptRoot/detail.cjs",'bake','.')
    $movie = "$PSScriptRoot/../preview/Bailu.mp4"
    if (Test-Path $movie) { Copy-Item $movie preview }
    Write-Output "Review in $run"
} finally { Pop-Location }
