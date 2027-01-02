param(
    [ValidateRange(1,86400)][int]$Seconds=20,
    [ValidateRange(1,300)][int]$Sample=10,
    [ValidateSet('fast','paced','render')][string]$Mode='fast',
    [string]$Source='.',
    [string]$GodotHome=$(if ($env:GODOT_HOME) { $env:GODOT_HOME } else { 'D:\Software\Godot_v4.8-stable_mono_win64' })
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../..')).Path
$inputDir=(Resolve-Path -LiteralPath $Source).Path
$run=Join-Path $root ('.godot/testing/d57qa/run-'+[DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss')+'-'+[guid]::NewGuid().ToString('N').Substring(0,8))
$test=Join-Path $run 'game'
$bin=Get-ChildItem -LiteralPath $GodotHome -Filter '*mono*win64.exe' | Select-Object -First 1
if (!$bin) {throw 'Godot 4.8 .NET required'}
$dll='.godot/mono/temp/bin/Debug/Daqianlu.dll'
$glb='assets/HumanRealtime/Human.glb'
$files=@('project.godot','Daqianlu.csproj','Main.tscn','src','assets/demo','assets/region','assets/HumanRealtime','.godot/mono/temp/bin/Debug')
$hash=@{}
foreach($file in @($dll,$glb)) { $hash[$file]=(Get-FileHash -LiteralPath (Join-Path $inputDir $file)).Hash }
Write-Output "Log directory $run"
$null=New-Item -ItemType Directory -Path $test,(Join-Path $run 'profile')
foreach($file in $files) {
    $destination=Join-Path $test $file
    $null=New-Item -ItemType Directory -Path (Split-Path $destination -Parent) -Force
    Copy-Item -LiteralPath (Join-Path $inputDir $file) -Destination $destination -Recurse
}
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'soak.gd') -Destination $test
foreach($file in @($dll,$glb)) {
    if ($hash[$file] -ne (Get-FileHash -LiteralPath (Join-Path $test $file)).Hash) {throw "Input changed during copy $file"}
}
$start=New-Object System.Diagnostics.ProcessStartInfo
$start.FileName=$bin.FullName
$start.WorkingDirectory=$test
$start.WindowStyle='Hidden'
$start.UseShellExecute=$false
$start.CreateNoWindow=$true
$start.RedirectStandardError=$true
$start.RedirectStandardOutput=$true
$start.EnvironmentVariables['APPDATA']=(Join-Path $run 'profile')
$start.EnvironmentVariables['D57QA_DIR']=$run
$start.EnvironmentVariables['D57QA_MODE']=$Mode
$start.EnvironmentVariables['D57QA_SECONDS']=[string]$Seconds
$start.EnvironmentVariables['D57QA_SAMPLE']=[string]$Sample
$options=if ($Mode -eq 'render') {'--max-fps 60 --resolution 1440x840 --position -16000,-16000'} else {'--headless --fixed-fps 60'}
$log=Join-Path $run 'engine.log'
$start.Arguments="$options --path . --log-file `"$log`" --script res://soak.gd --quit-after $((60*$Seconds)+6000) -- --realtime --paused"
$proc=[System.Diagnostics.Process]::Start($start)
# Shutdown failures can occur after the engine closes its own log.
$stdout=[IO.File]::Create((Join-Path $run 'stdout.log'))
$stderr=[IO.File]::Create((Join-Path $run 'stderr.log'))
$copyOut=$proc.StandardOutput.BaseStream.CopyToAsync($stdout)
$copyErr=$proc.StandardError.BaseStream.CopyToAsync($stderr)
$watch=[Diagnostics.Stopwatch]::StartNew()
$manifest=[ordered]@{mode=$Mode;requested_seconds=$Seconds;interval=$Sample;source=$inputDir;binary=$bin.FullName;process=$proc.Id;arguments=$start.Arguments;inputs=$hash;utc=[DateTime]::UtcNow.ToString("o")}
$manifest | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $run 'manifest.json') -Encoding utf8
$events=Join-Path $run 'events.jsonl'
$processLog=Join-Path $run 'process.csv'
$first=Join-Path $run 'watchdog.txt'
$nextSample=0
while (!$proc.HasExited) {
    if ($watch.Elapsed.TotalSeconds -ge $nextSample) {
        $proc.Refresh()
        if ($proc.HasExited) {break}
        [pscustomobject]@{
            elapsed_s=[math]::Round($watch.Elapsed.TotalSeconds,2)
            pid=$proc.Id
            private_bytes=$proc.PrivateMemorySize64
            working_set_bytes=$proc.WorkingSet64
            cpu_s=[math]::Round($proc.TotalProcessorTime.TotalSeconds,3)
            handles=$proc.HandleCount
        } | Export-Csv -LiteralPath $processLog -Append -NoTypeInformation -Encoding utf8
        $nextSample=$watch.Elapsed.TotalSeconds+$Sample
    }
    if (Test-Path -LiteralPath (Join-Path $run 'stop.request')) {
        $reason='Operator stop requested'
    } elseif (!(Test-Path -LiteralPath $events) -and $watch.Elapsed.TotalSeconds -gt 90) {
        $reason='Missing startup heartbeat'
    } elseif ((Test-Path -LiteralPath $events) -and ([DateTime]::UtcNow-(Get-Item -LiteralPath $events).LastWriteTimeUtc).TotalSeconds -gt [Math]::Max(90,4*$Sample)) {
        $reason='No heartbeat'
    } elseif ($watch.Elapsed.TotalSeconds -gt (2*$Seconds+180)) {
        $reason='Runtime exceeded requested window plus margin'
    } else { $reason='' }
    if ($reason) {
        "$reason at $([DateTime]::UtcNow.ToString('o'))" | Set-Content -LiteralPath $first
        if (Test-Path -LiteralPath $events) { Get-Content -LiteralPath $events -Tail 2 | Add-Content -LiteralPath $first }
        if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Tail 25 | Add-Content -LiteralPath $first }
        if (!$proc.HasExited) { $proc.Kill() }
        break
    }
    $null=$proc.WaitForExit(500)
}
$proc.WaitForExit()
try {
    $copyOut.Wait()
    $copyErr.Wait()
} finally {
    $stdout.Dispose()
    $stderr.Dispose()
}
[ordered]@{code=$proc.ExitCode;elapsed_s=$watch.Elapsed.TotalSeconds;utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $run 'exit.json') -Encoding utf8
Write-Output "Godot PID $($proc.Id) exited $($proc.ExitCode), $([math]::Round($watch.Elapsed.TotalSeconds,2)) seconds elapsed"
if (!(Test-Path -LiteralPath $events) -or !(Test-Path -LiteralPath $log)) { throw "Run did not start correctly. See $run" }
$last=Get-Content -LiteralPath $events -Tail 1 | ConvertFrom-Json
$last | Select-Object kind,cycle,frame,wall_ms,clock,clock_delta,pairs,combos | Format-List
if ($proc.ExitCode -ne 0 -or $last.kind -ne 'end' -or (Test-Path -LiteralPath $first) -or
    (Select-String -LiteralPath $log,(Join-Path $run 'stdout.log'),(Join-Path $run 'stderr.log') -Pattern 'SCRIPT ERROR|^ERROR:|Fatal error|Unhandled exception' -Quiet) -or
    !(Select-String -LiteralPath $log -Pattern '^PASS D57 soak finished' -Quiet)) {
    throw "Incomplete or failed. See $run"
}
