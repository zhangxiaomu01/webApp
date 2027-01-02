param(
    [string]$GodotHome = $(if ($env:GODOT_HOME) { $env:GODOT_HOME } else { 'D:\Software\Godot_v4.8-stable_mono_win64' }),
    [ValidateRange(1,12)][int]$Repeat = 3,
    [ValidateSet('All','Default','Free')][string]$Pacing = 'All',
    [switch]$Smoke,
    [switch]$ParseOnly,
    [switch]$CollectMemory
)
$ErrorActionPreference = 'Stop'

# Use the PID written by the engine, never that of the console redirector.
if ($CollectMemory) {
    $output = $env:D57_RENDER_OUT
    $pidFile = Join-Path $output 'process.txt'
    $finished = Join-Path $output 'finished'
    $limit = [DateTime]::UtcNow.AddSeconds(90)
    $idText = ''
    do {
        if (Test-Path -LiteralPath $finished) { return }
        if (Test-Path -LiteralPath $pidFile) { $idText = [IO.File]::ReadAllText($pidFile).Trim() }
        if (!$idText) { Start-Sleep -Milliseconds 25 }
    } while (!$idText -and [DateTime]::UtcNow -lt $limit)
    if (!$idText) { throw 'No engine PID received' }
    $process = [Diagnostics.Process]::GetProcessById([int]$idText)
    $writer = [IO.StreamWriter]::new((Join-Path $output 'process.csv'))
    $writer.WriteLine('unix_ms,working_bytes,private_bytes,peak_working_bytes,cpu_ms')
    [long]$cpu=0
    try {
        $startTime=[DateTimeOffset]::new($process.StartTime).ToUnixTimeMilliseconds()
        [IO.File]::WriteAllText((Join-Path $output 'process-start.txt'),[string]$startTime)
        while (!$process.HasExited -and ![IO.File]::Exists($finished) -and [DateTime]::UtcNow -lt $limit) {
            try {
                $process.Refresh()
                $cpu=[long]$process.TotalProcessorTime.TotalMilliseconds
                $writer.WriteLine(([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds(),$process.WorkingSet64,$process.PrivateMemorySize64,$process.PeakWorkingSet64,$cpu -join ','))
            } catch {
                if (!$process.HasExited) { throw }
            }
            [Threading.Thread]::Sleep(50)
        }
    } finally {
        $writer.Dispose()
        $process.Dispose()
    }
    return
}

function Get-FrameMedian([double[]]$Numbers) {
    $values = @($Numbers | Sort-Object)
    $a = [Math]::Floor(($values.Count-1)/2)
    $b = [Math]::Floor($values.Count/2)
    return ($values[$a]+$values[$b])/2
}

# Source accounting is offline. PNG byte length and the RGBA8 pyramid are
# different quantities from Godot renderer counters and process working set.
function Measure-AtlasPyramid([string]$Folder) {
    [long]$fileBytes=0
    [long]$pixels=0
    $images=Get-ChildItem -LiteralPath $Folder -Filter '*.png'
    foreach ($image in $images) {
        $fileBytes+=$image.Length
        $stream=$image.OpenRead()
        try {
            $header=[byte[]]::new(24)
            if ($stream.Read($header,0,24) -ne 24) { throw "Invalid PNG $image" }
            $width=$header[16]*16777216+$header[17]*65536+$header[18]*256+$header[19]
            $height=$header[20]*16777216+$header[21]*65536+$header[22]*256+$header[23]
            if ($width -le 0 -or $height -le 0) { throw "Invalid dimensions $image" }
            while ($true) {
                $pixels+=$width*$height
                if ($width -eq 1 -and $height -eq 1) { break }
                $width=[Math]::Max(1.0,[Math]::Floor($width/2))
                $height=[Math]::Max(1.0,[Math]::Floor($height/2))
            }
        } finally { $stream.Dispose() }
    }
    [pscustomobject]@{path=$Folder;count=$images.Count;disk_bytes=$fileBytes;rgba8_mip_estimate_bytes=4*$pixels}
}

$oldProfile=$env:APPDATA
$oldOutput=$env:D57_RENDER_OUT
Push-Location -LiteralPath (Join-Path $PSScriptRoot '../..')
try {
    $engine=(Get-ChildItem -LiteralPath $GodotHome -Filter '*mono*console.exe' | Select-Object -First 1).FullName
    if (!$engine) { throw 'Godot .NET console executable not found' }
    $script='res://tests/unit/render_bench.gd'
    $dll='.godot/mono/temp/bin/Debug/Daqianlu.dll'
    $glb='assets/HumanRealtime/Human.glb'
    if (!(Test-Path -LiteralPath $dll)) { throw 'Build the game before measuring' }
    $outputName=([DateTime]::Now.ToString('yyyyMMdd-HHmmss')+'-'+[guid]::NewGuid().ToString('N').Substring(0,6))
    $out=(New-Item -Path ".godot/testing/d57/bench/$outputName" -ItemType Directory).FullName
    Write-Output "Benchmark path $out"
    if ($ParseOnly) {
        $env:APPDATA=$out
        & $engine --headless --path . --check-only --script $script
        if ($LASTEXITCODE) { throw 'Parser failed' }
        return
    }
    $binaryHash=(Get-FileHash -LiteralPath $dll).Hash
    $modelHash=(Get-FileHash -LiteralPath $glb).Hash
    $hostBinary=(Get-Process -Id $PID).Path
    if ($Smoke) { $Repeat=1; $Pacing='Free' }
    $metadata=[ordered]@{
        engine=$engine
        dll_sha256=$binaryHash
        glb_sha256=$modelHash
        glb_bytes=(Get-Item -LiteralPath $glb).Length
        processor=$env:PROCESSOR_IDENTIFIER
        logical_cpus=[Environment]::ProcessorCount
        repeat=$Repeat
        profile=$Pacing
        smoke=[bool]$Smoke
    }
    $metadata | ConvertTo-Json | Set-Content -LiteralPath "$out/manifest.json" -Encoding utf8
    $runs=@()
    $records=@()
    $profiles=if ($Pacing -eq 'All') {'Default','Free'} else {$Pacing}
    foreach ($index in 1..$Repeat) {
        foreach ($preset in $profiles) {
            $modes=if (($index%2 -eq 1) -eq ($preset -eq 'Default')) {'bailu-motion','realtime'} else {'realtime','bailu-motion'}
            foreach ($mode in $modes) {
                if ((Get-FileHash -LiteralPath $dll).Hash -ne $binaryHash -or (Get-FileHash -LiteralPath $glb).Hash -ne $modelHash) { throw 'Frozen inputs changed' }
                $label="$index-$preset-$mode"
                $folder=(New-Item -Path "$out/$label" -ItemType Directory).FullName
                $env:D57_RENDER_OUT=$folder
                $env:APPDATA=(New-Item -Path "$folder/profile" -ItemType Directory).FullName
                $log="$folder/run.log"
                $userArgs=@("--$mode")
                if ($preset -eq 'Free') { $userArgs+='--bench-free' }
                if ($Smoke) { $userArgs+='--bench-smoke' }
                $observerArgs=@('-NoProfile','-ExecutionPolicy','Bypass','-File',('"'+$PSCommandPath+'"'),'-CollectMemory')
                $observer=Start-Process -FilePath $hostBinary -ArgumentList $observerArgs -WindowStyle Hidden -RedirectStandardError "$folder/observer-error.txt" -PassThru
                try {
                    Write-Output "Running $label"
                    & $engine --path . --resolution 1440x840 --quit-after 250000 --log-file $log --script $script -- @userArgs
                    $result=$LASTEXITCODE
                } finally {
                    [IO.File]::WriteAllText("$folder/finished",'done')
                    $stopped=$observer.WaitForExit(5000)
                    $sampleCode=$observer.ExitCode
                    $observer.Dispose()
                }
                if (!$stopped -or $sampleCode -ne 0) { throw "Memory sampler failed in $folder" }
                if ($result -ne 0 -or !(Select-String -LiteralPath $log -Pattern '^PASS rendered benchmark' -Quiet) -or
                    (Select-String -LiteralPath $log -Pattern '^ERROR:|FATAL|SCRIPT ERROR|Unhandled exception' -Quiet)) { throw "Engine failed in $folder" }
                $report=Get-Content -LiteralPath "$folder/report.json" -Raw -Encoding utf8 | ConvertFrom-Json
                $memory=@(Import-Csv -LiteralPath "$folder/process.csv")
                $launched=[long][IO.File]::ReadAllText("$folder/process-start.txt")
                if (!$report.ok -or $memory.Count -lt 2) { throw "Missing measurements in $folder" }
                if ($preset -eq 'Free' -and ($report.fps_cap -ne 0 -or $report.vsync -ne 0)) { throw 'Failed to release frame cap' }
                $runs+=[pscustomobject]@{
                    id=$label; trial=$index; profile=$preset; mode=$mode; cap=$report.fps_cap; vsync=$report.vsync
                    process_to_draw_ms=[Math]::Round($report.first_epoch_ms-$launched,2)
                    engine_to_draw_ms=$report.engine_first_draw_ms; load_ready_ms=$report.scene_ready_ms
                    scene_to_draw_ms=$report.scene_first_draw_ms
                    process_highwater_mib=[Math]::Round(($memory | Measure-Object peak_working_bytes -Maximum).Maximum/1MB,2)
                    private_peak_mib=[Math]::Round(($memory | Measure-Object private_bytes -Maximum).Maximum/1MB,2)
                }
                foreach ($row in $report.phases) {
                    $part=@($memory | Where-Object { [long]$_.unix_ms -ge $row.start_ms -and [long]$_.unix_ms -le $row.end_ms })
                    if ($part.Count -lt 2 -and !$Smoke) { throw "Insufficient memory samples for $($row.phase) in $folder" }
                    $cpuRatio=if ($part.Count -ge 2) {([long]$part[-1].cpu_ms-[long]$part[0].cpu_ms)/([long]$part[-1].unix_ms-[long]$part[0].unix_ms)} else {0}
                    $records+=[pscustomobject]@{
                        trial=$index; profile=$preset; mode=$mode; phase=$row.phase
                        frames=$row.frames; fps=$row.fps; p50_ms=$row.p50_ms; p95_ms=$row.p95_ms; p99_ms=$row.p99_ms; max_ms=$row.max_ms
                        over_20ms=$row.over_20ms; over_33ms=$row.over_33ms; focus_misses=$row.focus_misses
                        process_samples=$part.Count; cpu_cores=[Math]::Round($cpuRatio,3)
                        working_peak_mib=[Math]::Round(($part | Measure-Object working_bytes -Maximum).Maximum/1MB,2)
                        private_peak_mib=[Math]::Round(($part | Measure-Object private_bytes -Maximum).Maximum/1MB,2)
                        texture_mib=[Math]::Round($row.texture_peak_bytes/1MB,3); buffers_mib=[Math]::Round($row.buffer_peak_bytes/1MB,3)
                        godot_video_mib=[Math]::Round($row.video_peak_bytes/1MB,3); static_mib=[Math]::Round($row.engine_static_peak_bytes/1MB,3)
                        objects=$row.objects_peak; nodes=$row.nodes_peak; resources=$row.resources_peak; draw_calls=$row.draw_calls_peak; primitives=$row.primitives_peak
                        changes=$row.change_count; change_p50_ms=$row.change_p50_ms; change_p95_ms=$row.change_p95_ms; change_max_ms=$row.change_max_ms
                    }
                }
                $runs | Export-Csv -LiteralPath "$out/startup.csv" -Encoding utf8 -NoTypeInformation
                $records | Export-Csv -LiteralPath "$out/phases.csv" -Encoding utf8 -NoTypeInformation
            }
        }
    }
    foreach ($group in ($records | Group-Object profile,mode,phase)) {
        $rows=$group.Group
        $summary=[ordered]@{profile=$rows[0].profile;mode=$rows[0].mode;phase=$rows[0].phase;trials=$rows.Count}
        foreach ($field in 'fps','p50_ms','p95_ms','p99_ms','max_ms','working_peak_mib','private_peak_mib','cpu_cores','texture_mib','buffers_mib','godot_video_mib','draw_calls','primitives') {
            $summary[$field]=[Math]::Round((Get-FrameMedian -Numbers $rows.$field),3)
        }
        $summary['worst_frame_ms']=($rows | Measure-Object max_ms -Maximum).Maximum
        $summary['focus_misses']=($rows | Measure-Object focus_misses -Sum).Sum
        [pscustomobject]$summary | Export-Csv -LiteralPath "$out/medians.csv" -NoTypeInformation -Append -Encoding utf8
    }
    foreach ($folder in 'assets/demo','assets/region','assets/BailuMotion') {
        Measure-AtlasPyramid $folder | Export-Csv -LiteralPath "$out/atlases.csv" -NoTypeInformation -Append -Encoding utf8
    }
    Write-Output "Benchmark complete $out"
} finally {
    $env:APPDATA=$oldProfile
    $env:D57_RENDER_OUT=$oldOutput
    Pop-Location
}

