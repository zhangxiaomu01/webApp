# Run one matrix in a disposable directory. No changes to the master Blend file.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Snapshot,
    [Parameter(Mandatory)][ValidateSet("full", "expanded", "details", "risk40")][string]$Suite,
    [string]$Blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
)
$ErrorActionPreference = 'Stop'
$saved = (Resolve-Path -LiteralPath $Snapshot).Path
$folder = Split-Path -Parent $saved
$stem = [IO.Path]::GetFileNameWithoutExtension($saved)
if ($stem -notmatch '^[A-Za-z0-9_-]+$' -or [IO.Path]::GetExtension($saved) -ne '.blend') {
    throw 'Use a .blend snapshot named with letters, digits, underscores or hyphens.'
}
if ((Split-Path -Leaf $folder) -eq 'HumanWardrobe') { throw 'Run from an independent copy.' }
$prefix = Join-Path $folder $stem
$jobs = switch ($Suite) {
    'full' { @{Tag='full'; Tool='intersections'; Options=@('--full', '--sizes', 'standard,male,short,tall,wide,thin')} }
    'risk40' { @{Tag='risk40'; Tool='gear'; Options=@('--suite', 'risk40')} }
    default {
        $label = if ($Suite -eq 'expanded') { 'exp' } else { 'pins' }
        foreach ($profile in @('standard','wide','thin','male')) {
            @{Tag="$label-$profile"; Tool='gear'; Options=@('--suite',$Suite,'--profiles',$profile)}
        }
    }
}
foreach ($job in $jobs) {
    $base = "$prefix-$($job.Tag)"
    foreach ($suffix in @('.json','.time','.csv')) {
        if (Test-Path -LiteralPath ($base+$suffix)) { throw "Output already exists for $base" }
    }
    $scriptFile = Join-Path $PSScriptRoot ($job.Tool+'.py')
    $parameters = $job.Options
    Set-Content -LiteralPath "$base.time" -Value (Get-Date -Format o) -Encoding utf8
    & $Blender -b -t 2 --factory-startup --disable-autoexec $saved --python-exit-code 1 -P $scriptFile -- "$base.csv" @parameters
    $result = $LASTEXITCODE
    Add-Content -LiteralPath "$base.time" -Value @((Get-Date -Format o),$result) -Encoding utf8
    if ($result -ne 0) { throw "Blender returned $result for $base" }
}
python -B (Join-Path $PSScriptRoot 'matrix.py') $prefix "$prefix-$Suite-summary.json" $Suite
if ($LASTEXITCODE -ne 0) { throw 'Sample validation failed.' }
