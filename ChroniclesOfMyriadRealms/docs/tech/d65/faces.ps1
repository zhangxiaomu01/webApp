param(
    [switch]$Verify,
    [switch]$Capture,
    [switch]$Inspect,
    [switch]$BuildOnly
)
$ErrorActionPreference='Stop'
if ($Inspect -and ($Verify -or $Capture -or $BuildOnly)) { throw 'Use -Inspect on its own.' }
$root = (Resolve-Path -LiteralPath "$PSScriptRoot\..\..\..").Path
$stage = "$root\.godot\testing\d65tech"
$live = "$stage\live"
$model = "$root\docs\pm\week-01\faces\runtime\Human.glb"
if (!$env:GODOT_HOME) { $env:GODOT_HOME = 'D:\Software\Godot_v4.8-stable_mono_win64' }
$godot = Get-ChildItem -LiteralPath $env:GODOT_HOME -Filter '*mono*console.exe' | Select-Object -First 1
if (!$godot) { throw 'Set GODOT_HOME to the directory of Godot 4.8 .NET.' }
if (!$BuildOnly -and !(Test-Path -LiteralPath $model -PathType Leaf)) { throw "Missing D65 model: $model" }

# Build a private copy. Game resources are loaded directly from the project;
# no imports, junctions, modifications to original files or player save reads.
$utf8 = New-Object System.Text.UTF8Encoding($false)
foreach ($sub in @('src','tests\unit','assets\HumanRealtime','user')) {
    New-Item -Path "$live\$sub" -ItemType Directory -Force | Out-Null
}
foreach ($file in @('Daqianlu.csproj','NuGet.Config','Main.tscn')) {
    Copy-Item -LiteralPath "$root\$file" -Destination "$live\$file"
}
foreach ($folder in @('src','tests\unit')) {
    Get-ChildItem -LiteralPath "$root\$folder" -File -Filter '*.cs' | Copy-Item -Destination "$live\$folder"
}
Copy-Item -LiteralPath "$PSScriptRoot\Faces.cs.txt" -Destination "$live\src\Faces.cs"
if ($Inspect) { Copy-Item -LiteralPath "$PSScriptRoot\inspect.gd.txt" -Destination "$live\inspect.gd" }
if (Test-Path -LiteralPath $model -PathType Leaf) {
    Copy-Item -LiteralPath $model -Destination "$live\assets\HumanRealtime\Human.glb"
    if ($Verify) {
        $meta = Get-Content -LiteralPath "$root\docs\pm\week-01\faces\runtime\receipt.json" -Raw -Encoding UTF8 | ConvertFrom-Json
        $copied = (Get-FileHash -LiteralPath "$live\assets\HumanRealtime\Human.glb").Hash
        $source = (Get-FileHash -LiteralPath "$root\assets\HumanWardrobe\Human-D65.blend").Hash
        if ($meta.glb -ne $copied -or $meta.blend -ne $source) { throw 'D65 model and receipt do not match.' }
        if (($meta.heads.PSObject.Properties.Value | Sort-Object -Unique).Count -ne 15) { throw 'D65 requires 15 distinct head shapes.' }
        Write-Host "Master $source / GLB $copied"
    }
}
function Write-FaceVariant([string]$relative, [hashtable]$changes) {
    $source = [IO.File]::ReadAllText("$root\$relative")
    foreach ($key in $changes.Keys) {
        if ($source.IndexOf($key) -lt 0 -or $source.IndexOf($key) -ne $source.LastIndexOf($key)) {
            throw "Unrecognized source layout: $relative / $key"
        }
        $source = $source.Replace($key, $changes[$key])
    }
    [IO.File]::WriteAllText("$live\$relative",$source,$utf8)
}
Write-FaceVariant 'project.godot' @{
    'DaqianluDemo'='DaqianluFacesD65'
}
Write-FaceVariant 'src\Main.cs' @{
    'ProjectSettings.GlobalizePath($"res://assets/{dir}")'='Path.GetFullPath(Path.Combine(ProjectSettings.GlobalizePath("res://"), "../../../..", "assets", dir))'
    'if (args.Contains("--realtime")) BeginRealtime();'='if (args.Contains("--realtime")) BeginFaces();'
    'ProcessRealtime(delta);'='ProcessFaces(delta);'
    'InputRealtime(e);'='InputFaces(e);'
}
Write-FaceVariant 'src\Hud.cs' @{ 'DrawRealtime();'='DrawFaces();' }
Write-FaceVariant 'src\HumanRig.cs' @{
    # D57 authored the shoulder trim in FaceM. Keep the same shader on the
    # separate D65 trim as the D59, D61 and D65 comparison renders.
    'name.StartsWith("Face") ? 3'='(name.StartsWith("Face") || name == "MaleBinding") ? 3'
    'zoom < 1.9f ? 320 : 470;'='zoom < 1.9f ? 320 : zoom < 2.7f ? 470 : zoom < 4.1f ? 720 : 1024;'
}
$env:DOTNET_CLI_HOME="$stage\sdk"
$env:NUGET_PACKAGES="$stage\packages"
$env:DOTNET_CLI_TELEMETRY_OPTOUT=1
$env:DOTNET_NOLOGO=1
$env:DOTNET_GENERATE_ASPNET_CERTIFICATE='false'
$env:DOTNET_ADD_GLOBAL_TOOLS_TO_PATH='false'
Push-Location -LiteralPath $live
try {
    & dotnet build Daqianlu.csproj --nologo -v:q /p:UseSharedCompilation=false
    if ($LASTEXITCODE) { throw 'D65 build failed. Check the .NET 10 SDK and GODOT_HOME.' }
    if ($BuildOnly) { return }
    $env:APPDATA = "$live\user"
    $flags = @('--path', $live, '--resolution', '1440x840', '--log-file', "$stage\faces.log")
    if ($Verify) { $flags += '--headless' }
    if ($Inspect) { $flags += @('--script','res://inspect.gd','--fixed-fps','60','--quit-after','900') }
    $flags += @('--', '--realtime')
    if ($Verify) { $flags += '--faces-verify' }
    elseif ($Capture) { $flags += '--faces-capture' }
    elseif ($Inspect) { $flags += '--paused' }
    & $godot.FullName @flags
    if ($LASTEXITCODE) { throw "Godot failed with exit code $LASTEXITCODE" }
    if ($Inspect -and !(Select-String -LiteralPath "$stage\faces.log" -SimpleMatch 'D65 INSPECTION PASS' -Quiet)) {
        throw 'Incomplete inspection run.'
    }
} finally { Pop-Location }

