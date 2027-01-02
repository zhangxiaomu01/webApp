param(
    [Parameter(Mandatory)][string[]]$Sources,
    [ValidateRange(1,100)][int]$Repeat=6,
    [string]$GodotHome=$(if ($env:GODOT_HOME) { $env:GODOT_HOME } else { 'D:\Software\Godot_v4.8-stable_mono_win64' })
)
$ErrorActionPreference='Stop'
$bin=Get-ChildItem -LiteralPath $GodotHome -Filter '*mono*console.exe' | Select-Object -First 1
if (!$bin) { throw 'Godot .NET console executable required' }
$base=Join-Path (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path '.godot/testing/d57qa'
$run=Join-Path $base ("exit-"+[guid]::NewGuid().ToString("N"))
$null=New-Item -ItemType Directory -Path $run
Write-Output $run
$old=$env:APPDATA
$failed=0
try {
    for ($i=1;$i -le $Repeat;$i++) {
        foreach ($test in 'outfit','single') {
            foreach ($source in $Sources) {
                $game=(Resolve-Path -LiteralPath $source).Path
                $hash=(Get-FileHash (Join-Path $game '.godot/mono/temp/bin/Debug/Daqianlu.dll')).Hash
                $asset=(Get-FileHash (Join-Path $game 'assets/HumanRealtime/Human.glb')).Hash
                $id=$hash.Substring(0,8)+"-$test-$i"
                $suite=Join-Path $game ('.godot/testing/d57qa/'+ (Split-Path $run -Leaf)+'/'+$id)
                $env:APPDATA=(New-Item -ItemType Directory -Path $suite).FullName
                $args1=if ($test -eq 'outfit') { @('--script','res://tests/e2e/d57/outfit.gd','--quit-after','16000') } else { @('--quit-after','360') }
                $out=Join-Path $suite 'terminal.txt'
                & $bin.FullName --headless --path $game --fixed-fps 60 --log-file (Join-Path $suite 'engine.log') @args1 -- --realtime --paused *> $out
                $code=$LASTEXITCODE; Copy-Item -LiteralPath $out -Destination (Join-Path $run ($id+'.txt'))
                $err=@(Select-String -Path $out -Pattern '^ERROR:|^WARNING:|SCRIPT ERROR|^Fatal error|Unhandled exception')
                $ok=if ($test -eq 'outfit') { Select-String -Path $out -Pattern '^PASS D57 outfit complete' -Quiet } else { Select-String -Path $out -Pattern '^Human.glb:' -Quiet }
                [pscustomobject]@{id=$id;exit_code=$code;ready=$ok;issues=$err.Count;first=$err[0].Line;dll=$hash;glb=$asset} | Export-Csv -Append -NoTypeInformation -LiteralPath (Join-Path $run 'trials.csv')
                if ($code -ne 0 -or !$ok -or $err.Count) { $failed++ }
                Write-Output "$id exit=$code ready=$ok issues=$($err.Count)"
            }
        }
    }
} finally { $env:APPDATA=$old }
if ($failed) { throw "$failed trial(s) failed. See $run" }
