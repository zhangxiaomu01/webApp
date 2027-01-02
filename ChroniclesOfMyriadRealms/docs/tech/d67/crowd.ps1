param(
    [switch]$BuildOnly,
    [switch]$Verify,
    [switch]$Capture,
    [switch]$Paused
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..\..").Path
$stage="$root\.godot\testing\d67tech"
$live="$stage\live"
$model="$root\assets\HumanCrowd\Human.glb"
if (!$env:GODOT_HOME) { $env:GODOT_HOME='D:\Software\Godot_v4.8-stable_mono_win64' }
$godot=Get-ChildItem $env:GODOT_HOME -Filter '*mono*console.exe' | Select-Object -First 1
if (!$godot) { throw 'Godot 4.8 .NET required.' }
if (!$BuildOnly -and !(Test-Path $model)) {throw "Missing crowd model: $model"}
$utf8=New-Object System.Text.UTF8Encoding($false)
foreach ($dir in 'src','tests\unit','assets\HumanCrowd','profile') {
    New-Item -Path "$live\$dir" -ItemType Directory -Force | Out-Null
}
foreach ($file in 'Daqianlu.csproj','NuGet.Config','Main.tscn') {
    Copy-Item -LiteralPath "$root\$file" -Destination "$live\$file"
}
foreach ($dir in 'src','tests\unit') {
    Get-ChildItem -LiteralPath "$root\$dir" -File -Filter '*.cs' | Copy-Item -Destination "$live\$dir"
}
Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.cs.txt' | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination "$live\src\$($_.BaseName)"
}
if (Test-Path $model) {
    Copy-Item -LiteralPath $model -Destination "$live\assets\HumanCrowd\Human.glb"
    if (Test-Path "$root\assets\HumanCrowd\receipt.json"){
        Copy-Item -LiteralPath "$root\assets\HumanCrowd\receipt.json" -Destination "$live\assets\HumanCrowd\receipt.json"
        if ($Verify){
            $receipt=Get-Content "$live\assets\HumanCrowd\receipt.json" -Raw -Encoding UTF8 | ConvertFrom-Json
            if ((Get-FileHash "$live\assets\HumanCrowd\Human.glb").Hash -ne $receipt.glb) {throw 'GLB and receipt mismatch'}
        }
    }
    elseif ($Verify) {throw 'Missing asset receipt'}
}
# Only intercept the standalone copy. Abort on upstream layout changes.
function Write-CrowdCopy([string]$file,[hashtable]$changes) {
    $code=[IO.File]::ReadAllText("$root\$file")
    foreach ($key in $changes.Keys) {
        if ($code.IndexOf($key) -lt 0 -or $code.IndexOf($key) -ne $code.LastIndexOf($key)) { throw "Unrecognized upstream: $file / $key" }
        $code=$code.Replace($key,$changes[$key])
    }
    [IO.File]::WriteAllText("$live\$file",$code,$utf8)
}
Write-CrowdCopy 'project.godot' @{'DaqianluDemo'='DaqianluCrowdD67'}
Write-CrowdCopy 'src\Main.cs' @{
    'ProjectSettings.GlobalizePath($"res://assets/{dir}")'='Path.GetFullPath(Path.Combine(ProjectSettings.GlobalizePath("res://"), "../../../..", "assets", dir))'
    'if (args.Contains("--realtime")) BeginRealtime();'='if (args.Contains("--realtime")) BeginCrowd();'
    'ProcessRealtime(delta);'='ProcessCrowd(delta);'
    'InputRealtime(e);'='InputCrowd(e);'
    'rig?.Dispose();'='ReleaseCrowd(); rig?.Dispose();'
}
Write-CrowdCopy 'src\Hud.cs' @{'DrawRealtime();'='DrawCrowd();'}
Write-CrowdCopy 'src\TownView.cs' @{
    'var s = w.Locals[i]; var p = Citizen(i);'='if (realtime) { DrawResident(i); continue; } var s = w.Locals[i]; var p = Citizen(i);'
    # The river spans [64,69]. Its outer bank lanes are 63.5 and 69.5,
    # both outside the painted posts. Keep the avatar and the routes intact.
    '(62.2f + 8.6f*x)*S, (47.9f + 4.15f*y)*S, 8.6f*width*S, 4.15f*height*S'='(63.42f + 6.16f*x)*S, (48.2f + 3.6f*y)*S, 6.16f*width*S, 3.6f*height*S'
    'x <= 61.55f || x >= 71.45f'='x <= 63.5f || x >= 69.5f'
    'Mathf.SmoothStep(61.55f,62.85f,x) * (1-Mathf.SmoothStep(70.15f,71.45f,x))'='Mathf.SmoothStep(63.5f,64.1f,x) * (1-Mathf.SmoothStep(68.9f,69.5f,x))'
}
Write-CrowdCopy 'src\Realtime.cs' @{
    'w.AdvanceMinutes(122); MotionHome();'='w.AdvanceMinutes(699-w.Minute); MotionHome();'
    'pass += 2 * dt;'='pass += .5 * dt;'
    'DrawPolyline(ring, new Color("eed59aab"),'='if (!hideUi) DrawPolyline(ring, new Color("eed59aab"),'
    'if (!paused) camera = camera.Lerp(visual, a)'='if (!paused) camera = camera.Lerp(crowdSlot >= 0 ? Citizen(crowdSlot) : visual, a)'
}
Write-CrowdCopy 'src\Daylight.cs' @{
    '62.79f, 70.18f'='63.84f, 69.13f'
    '48.58f * S'='48.79f * S'
    'var feet = BridgePosition(visual) + new Vector2(0, 14);'='LightAt(rig, BridgePosition(visual) + new Vector2(0, 14)); } void LightAt(HumanRig subject, Vector2 feet) {'
    'rig.Light(nightFactor, duskFactor, shadeFactor, lampFactor, localLight);'='subject.Light(nightFactor, duskFactor, shadeFactor, lampFactor, localLight);'
}
Write-CrowdCopy 'src\HumanRig.cs' @{
    'internal sealed class HumanRig'='internal sealed partial class HumanRig'
    'public HumanRig(Node parent)'='public HumanRig(Node parent, HumanRig? source = null)'
    'res://assets/HumanRealtime/Human.glb'='res://assets/HumanCrowd/Human.glb'
    'if (status != Error.Ok)'='if (source == null && status != Error.Ok)'
    'var status = doc.AppendFromFile(path, data);'='var status = source == null ? doc.AppendFromFile(path, data) : Error.Ok;'
    'var model = doc.GenerateScene(data, 60, true, false)'='var model = source?.CloneModel() ?? doc.GenerateScene(data, 60, true, false)'
    'var shader = new Shader { Code = Toon };'='var shader = source?.inks[0].Shader ?? new Shader { Code = Toon };'
    'privateResources.Add(shader);'='if (source == null) privateResources.Add(shader);'
    'if (part.Mesh != null)'='if (source == null && part.Mesh != null)'
    'if (part.Skin != null)'='if (source == null && part.Skin != null)'
    'privateResources.Add(anim);'='if (source == null) privateResources.Add(anim);'
    'GD.Print("Human.glb: "'='if (source == null) GD.Print("Human.glb: "'
    'GD.Print("Secondary motion: "'='if (source == null) GD.Print("Secondary motion: "'
    'name.StartsWith("Face") ? 3'='(name == "MaleBinding" || IsHead(name)) ? 3'
    'HumanLook.ValidateRig(Skeleton, parts);'='InitCrowdParts(source);'
    'if (part.Mesh.Length != 0) parts[part.Mesh].Visible'='if (parts.TryGetValue(part.Mesh, out var p)) p.Visible'
    'zoom < 1.9f ? 320 : 470;'='zoom < 1.9f ? 304 : zoom < 3f ? 470 : 768;'
}
$env:DOTNET_CLI_HOME="$stage\sdk"
$env:NUGET_PACKAGES="$stage\packages"
$env:DOTNET_CLI_TELEMETRY_OPTOUT=1
$env:DOTNET_NOLOGO=1
$env:DOTNET_GENERATE_ASPNET_CERTIFICATE='false'
$env:DOTNET_ADD_GLOBAL_TOOLS_TO_PATH='false'
Push-Location $live
try {
    & dotnet build Daqianlu.csproj --nologo -v:q /p:UseSharedCompilation=false
    if ($LASTEXITCODE){throw 'Build failed'}
    if ($BuildOnly) {return}
    $env:APPDATA="$live\profile"
    $flags=@('--path',$live,'--resolution','1440x840','--log-file',"$stage\crowd.log")
    if ($Verify){$flags+='--headless'}
    $flags+=@('--','--realtime','--crowd')
    if ($Verify){$flags+='--crowd-verify'}
    elseif ($Capture){$flags+='--crowd-capture'}
    if ($Paused){$flags+='--paused'}
    & $godot.FullName @flags
    if ($LASTEXITCODE){throw "Godot failed with $LASTEXITCODE"}
}finally{Pop-Location}

