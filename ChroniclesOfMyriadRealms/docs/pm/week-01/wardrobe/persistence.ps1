param([int]$First=0,[int]$Last=87)
$ErrorActionPreference='Stop'
if($First -lt 0 -or $Last -gt 87 -or $Last -lt $First){throw 'Range must be within 0 to 87'}
$project=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).Path
$dir=Join-Path $project '.godot/testing/d59pm/persistence'
$null=New-Item -ItemType Directory -Path $dir -Force
$exe=if ($env:BLENDER_EXE) { $env:BLENDER_EXE } else { Join-Path $env:ProgramFiles 'Blender Foundation/Blender 5.3/blender.exe' }
$check=Join-Path $PSScriptRoot 'persistence.py'
$source=Join-Path $project 'assets/HumanWardrobe/Human.blend'
$panel=Join-Path $project 'assets/HumanWardrobe/appearance/panel.py'
$temp=Join-Path $dir 'Session.blend'
$hash=(Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant()
$rows=@()
$start=Get-Date
foreach ($number in $First..$Last) {
    $output=Join-Path $dir ('case-{0:D2}.json' -f $number)
    $log=Join-Path $dir ('session-{0:D2}.log' -f $number)
    & $exe --background --factory-startup --disable-autoexec --threads 3 --python-exit-code 1 $source --python $panel --python $check -- write $number > $log 2>&1
    if($LASTEXITCODE -ne 0){Get-Content $log -Tail 20; throw "Save test $number failed"}
    & $exe --background --factory-startup --disable-autoexec --threads 3 --python-exit-code 1 $temp --python $check -- read $number >> $log 2>&1
    if($LASTEXITCODE -ne 0){Get-Content $log -Tail 20; throw "Read test $number failed"}
    $row=Get-Content -LiteralPath $output -Raw | ConvertFrom-Json
    if($row.case -ne $number){throw 'Unexpected record'}
    $rows+=$row
    Write-Output "Passed $number, $($row.action), max error $($row.maxAbsError)"
}
if($hash -ne (Get-FileHash -LiteralPath $source).Hash){throw 'Master changed'}
if($First -eq 0 -and $Last -eq 87){
    $body=[ordered]@{blend=$hash;start=$start.ToString('o');end=(Get-Date).ToString('o');sessions=$rows}
    $body|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'persistence.json') -Encoding utf8
}
