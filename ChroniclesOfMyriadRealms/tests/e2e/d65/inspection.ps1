# R5. Read the assembled D65 variant without rebuilding the product or touching its user directory.
param([string] $Build = '.godot\testing\d65tech\live',[string] $Run = 'r5')
$ErrorActionPreference='Stop'
if ($Run -notmatch '^[a-zA-Z0-9_-]+$') { throw 'Invalid run name' }
if (!$env:GODOT_HOME) { $env:GODOT_HOME='D:\Software\Godot_v4.8-stable_mono_win64' }
$godot=(Get-ChildItem -LiteralPath $env:GODOT_HOME -Filter '*mono*console.exe' | Select-Object -First 1).FullName
$stage=(Resolve-Path '.godot\testing\d65qa').Path
$Build=(Resolve-Path $Build).Path
$live=Join-Path $stage $Run
if(Test-Path -LiteralPath $live){throw 'Use another fresh Run name'}
New-Item -ItemType Directory -Path $live | Out-Null
$bin='.godot\mono\temp\bin\Debug'
$model='assets\HumanRealtime\Human.glb'
$source='src\Faces.cs'
$copied=@($model,'Main.tscn','project.godot')
$copied+=@(Get-ChildItem -LiteralPath "$Build\src" -Filter '*.cs' -File | ForEach-Object { 'src\'+$_.Name })
$copied+=@(Get-ChildItem -LiteralPath "$Build\$bin" -File | ForEach-Object { "$bin\"+$_.Name })
foreach ($path in $copied){
    $target=Join-Path $live $path
    New-Item -ItemType Directory -Force -Path (Split-Path $target) | Out-Null
    Copy-Item -LiteralPath (Join-Path $Build $path) -Destination $target
}
foreach ($pair in @(@($model,'docs\pm\week-01\faces\runtime\Human.glb'),@($source,'docs\tech\d65\Faces.cs.txt'))){
    if((Get-FileHash "$live\$($pair[0])").Hash -ne (Get-FileHash $pair[1]).Hash){throw 'Wrong model or code'}
}
Copy-Item -LiteralPath "$PSScriptRoot\inspection.gd.txt" -Destination "$live\inspection.gd"
$manifest=@{}
foreach($path in @("$bin\Daqianlu.dll",$source,$model,'inspection.gd','project.godot')){$manifest[$path]=(Get-FileHash "$live\$path").Hash}
$manifest|ConvertTo-Json|Set-Content -LiteralPath "$live\manifest.json" -Encoding utf8
$before=$env:APPDATA
try{
    foreach($n in @('normal','control','small','default')){
        $resolution=switch($n){'small'{'1080x630'}'default'{'1296x756'}default{'1440x840'}}
        $env:APPDATA="$live\user-$n"
        New-Item -ItemType Directory -Path $env:APPDATA | Out-Null
        $log="$live\$n.log"
        & $godot --headless --path $live --resolution $resolution --fixed-fps 60 --quit-after 1300 --log-file $log --script res://inspection.gd -- --realtime "--audit-$n"
        $code=$LASTEXITCODE
        if ($code -or !(Select-String -LiteralPath $log -Pattern 'QA ESC requested' -Quiet) -or (Select-String -LiteralPath $log -Pattern 'ERROR:|FATAL|leak|orphan' -Quiet)) { throw "$n failed exit or log check ($code)" }
        if((Get-ChildItem -LiteralPath $env:APPDATA -Recurse -File -Filter '*.json')){throw 'Wrote gameplay settings or slot'}
    }
    $a=Get-Content "$live\normal.json" -Raw|ConvertFrom-Json
    $b=Get-Content "$live\control.json" -Raw|ConvertFrom-Json
    if($a.state -ne $b.state -or $a.steps -ne $b.steps){throw 'A/B difference'}
    Write-Host "Inspector / control pose digest match for $($a.steps) samples ($($a.state))."
} finally {$env:APPDATA=$before}
