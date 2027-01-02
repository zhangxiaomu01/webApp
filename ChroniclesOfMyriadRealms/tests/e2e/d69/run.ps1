# Read the assembled project, run a same-depth private copy to preserve relative asset paths.
param([string]$Run='integration',[string]$Build='.godot\testing\d69tech\live',[int]$Repeats=2)
$ErrorActionPreference='Stop'
if($Run -notmatch '^[A-Za-z0-9_-]+$' -or $Repeats -notin 1,2,3){throw "Invalid arguments"}
if(!$env:GODOT_HOME){$env:GODOT_HOME='D:\Software\Godot_v4.8-stable_mono_win64'}
$godot=(Get-ChildItem $env:GODOT_HOME -Filter '*mono*console.exe'|Select-Object -First 1).FullName
$stage=(New-Item '.godot\testing\d69qa' -ItemType Directory -Force).FullName
$live=Join-Path $stage $Run
if(Test-Path -LiteralPath $live){throw "Use fresh QA output"}
$bin='.godot\mono\temp\bin\Debug'
$model='assets\HumanCrowd\Human.glb'
$hashes=@{}
$files=@('project.godot','Main.tscn','assets\HumanCrowd\masks.json',$model)
foreach($d in @('src',$bin)){
    $files+=@(Get-ChildItem -LiteralPath "$Build\$d" -File|ForEach-Object { Join-Path $d $_.Name })
}
foreach($name in $files){
    $target=Join-Path $live $name
    New-Item -ItemType Directory -Force -Path (Split-Path $target)|Out-Null
    Copy-Item -LiteralPath "$Build\$name" -Destination $target
    $hashes[$name]=(Get-FileHash -LiteralPath $target).Hash
}
Copy-Item -LiteralPath "$PSScriptRoot\tints.gd.txt" -Destination "$live\tints.gd"
Copy-Item -LiteralPath "$PSScriptRoot\..\d67\stock.json" -Destination "$live\stock.json"
Copy-Item -LiteralPath "$PSScriptRoot\..\d67\residents.gd.txt" -Destination "$live\residents.gd"
Copy-Item -LiteralPath "docs/qa/d67/r1/final/audit1.json" -Destination "$live\original.json"
Copy-Item -LiteralPath "docs/qa/d69/mask-final.json" -Destination "$live\mask-check.json"
$expected=Get-Content "$live\mask-check.json" -Raw | ConvertFrom-Json
if($hashes[$model] -ne $expected.glb -or $hashes['assets\HumanCrowd\masks.json'] -ne $expected.masks){throw 'Asset drift'}
$hashes['stock.json']=(Get-FileHash "$live\stock.json").Hash
$hashes['tints.gd']=(Get-FileHash "$live\tints.gd").Hash
$hashes|ConvertTo-Json|Set-Content "$live\manifest.json" -Encoding utf8
Write-Host "GLB $($hashes[$model])"
$previous=$env:APPDATA
try{
    foreach($n in 1..$Repeats){
        $env:APPDATA="$live\profile"
        New-Item $env:APPDATA -ItemType Directory -Force|Out-Null
        $log="$live\audit$n.log"
        & $godot --headless --path $live --resolution 1440x840 --fixed-fps 60 --quit-after 3200 --log-file $log --script res://tints.gd -- --realtime --crowd --paused "--run-$n"
        if($LASTEXITCODE -ne 0 -or !(Select-String -LiteralPath $log -SimpleMatch 'CROWD QA ESC' -Quiet) -or (Select-String -LiteralPath $log -Pattern 'ERROR:|FATAL|leak|orphan' -Quiet)){throw "Run $n failed or incomplete"}
        if(Get-ChildItem -LiteralPath $env:APPDATA -Recurse -File -Filter '*.json'){throw 'Unexpected save'}
        if($n -gt 1 -and ((Get-FileHash "$live\audit$n.json").Hash -ne (Get-FileHash "$live\audit1.json").Hash)){throw "Reopen mismatch"}
    }
}finally{$env:APPDATA=$previous}
Write-Host "Verified $Repeats independent launches."


