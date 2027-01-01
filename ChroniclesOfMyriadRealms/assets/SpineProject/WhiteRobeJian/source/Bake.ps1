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
    Invoke-MotionNode @("$PSScriptRoot/rig.cjs")
    foreach ($dir in @('bake','game','preview','final')) { New-Item -ItemType Directory $dir | Out-Null }
    Copy-Item -LiteralPath images -Recurse -Destination bake
    $doc = Get-Content WhiteRobeJian.json -Raw | ConvertFrom-Json -AsHashtable
    $doc.slots += @{name='registration';bone='root';attachment='jade'}
    $doc.skins[0].attachments.registration = @{jade=@{y=-64;width=88;height=312;scaleX=.16;scaleY=.095}}
    $doc | ConvertTo-Json -Depth 60 -Compress | Set-Content bake/WhiteRobeJian.json -Encoding utf8NoBOM
    Invoke-MotionExport @('-i','WhiteRobeJian.json','-o','WhiteRobeJian.spine','-r',
        '-i','bake/WhiteRobeJian.json','-o','bake/Bake.spine','-r')
    $jobs = @('-i','WhiteRobeJian.spine','-o','final/readback','-e','json')
    foreach ($key in $doc.animations.Keys) {
        New-Item -ItemType Directory "bake/$key" | Out-Null
        $jobs += @('-i','bake/Bake.spine','-o',"bake/$key/frame",'-e',"$key.json")
    }
    Invoke-MotionExport $jobs
    Copy-Item final/readback/WhiteRobeJian.json -Destination $run
    Invoke-MotionNode @("$PSScriptRoot/atlas.cjs",'bake','game')
    Write-Output "Review in $run"
} finally { Pop-Location }
