param([ValidateRange(4,5000)][int]$Cycles=800)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..\..").Path
$stage="$root\.godot\testing\d65tech"
$live="$stage\live"
$run="$stage\soak-$([DateTime]::Now.ToString('yyyyMMdd-HHmmss'))-$([guid]::NewGuid().ToString('N').Substring(0,6))"
$receipt=Get-Content -LiteralPath "$root\docs\pm\week-01\faces\runtime\receipt.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$glb='assets\HumanRealtime\Human.glb'
$bin='.godot\mono\temp\bin\Debug'
if (!$env:GODOT_HOME) { $env:GODOT_HOME = 'D:\Software\Godot_v4.8-stable_mono_win64' }
# Launch the engine itself. The Windows console wrapper is a separate process.
$godot=Get-ChildItem -LiteralPath $env:GODOT_HOME -Filter '*mono*win64.exe' | Select-Object -First 1
if (!$godot) { throw 'Godot 4.8 .NET required.' }
if ((Get-FileHash "$live\$glb").Hash -ne $receipt.glb -or
    (Get-FileHash "$live\src\Faces.cs").Hash -ne (Get-FileHash "$PSScriptRoot\Faces.cs.txt").Hash) {
    throw 'Run faces.ps1 -Verify first.'
}
Write-Output $run
New-Item -ItemType Directory -Path "$run\profile" | Out-Null
foreach ($item in @('project.godot','Main.tscn','Daqianlu.csproj','src',$bin,$glb)) {
    $to="$run\$item"
    New-Item -ItemType Directory -Force -Path (Split-Path $to -Parent) | Out-Null
    Copy-Item -LiteralPath "$live\$item" -Destination $to -Recurse
}
Copy-Item -LiteralPath "$PSScriptRoot\faces_soak.gd.txt" -Destination "$run\soak.gd"
$start=New-Object System.Diagnostics.ProcessStartInfo
$start.FileName=$godot.FullName
$start.WorkingDirectory=$run
$start.CreateNoWindow=$true
$start.WindowStyle='Hidden'
$start.UseShellExecute=$false
$start.RedirectStandardError=$true
$start.RedirectStandardOutput=$true
$start.EnvironmentVariables['APPDATA']="$run\profile"
$start.EnvironmentVariables['D65_CYCLES']=[string]$Cycles
$start.Arguments="--headless --fixed-fps 60 --disable-render-loop --path . --log-file engine.log --script res://soak.gd --quit-after $($Cycles*270+300) -- --realtime --paused"
$watch=[Diagnostics.Stopwatch]::StartNew()
$proc=[System.Diagnostics.Process]::Start($start)
$out=$proc.StandardOutput.ReadToEndAsync()
$err=$proc.StandardError.ReadToEndAsync()
$csv=[IO.StreamWriter]::new("$run\private.csv",$false)
$csv.WriteLine("wall_ms,private_bytes,working_bytes,handles")
try {
    while (!$proc.WaitForExit(250)) {
        $proc.Refresh()
        if ($proc.HasExited) { break }
        $csv.WriteLine("$($watch.ElapsedMilliseconds),$($proc.PrivateMemorySize64),$($proc.WorkingSet64),$($proc.HandleCount)")
        $csv.Flush()
    }
} finally { $csv.Close() }
$proc.WaitForExit()
$out.Result | Set-Content -LiteralPath "$run\stdout.log" -Encoding UTF8
$err.Result | Set-Content -LiteralPath "$run\stderr.log" -Encoding UTF8
[ordered]@{
    process_id=$proc.Id;engine_id=[int](Get-Content -LiteralPath "$run\engine.pid" -Raw)
    cycles=$Cycles;elapsed_ms=$watch.ElapsedMilliseconds;code=$proc.ExitCode;args=$start.Arguments
    model=(Get-FileHash "$run\$glb").Hash
    dll=(Get-FileHash "$run\$bin\Daqianlu.dll").Hash
    script=(Get-FileHash "$run\soak.gd").Hash
} | ConvertTo-Json | Set-Content -LiteralPath "$run\manifest.json" -Encoding utf8
Write-Output $out.Result
if ($proc.Id -ne [int](Get-Content -LiteralPath "$run\engine.pid" -Raw)) { throw "Measured a different process" }
if ($proc.ExitCode -or $out.Result -notmatch 'D65 SOAK PASS' -or $err.Result -match 'ERROR|FATAL|Exception') {
    throw "D65 soak failed. $($err.Result)"
}
