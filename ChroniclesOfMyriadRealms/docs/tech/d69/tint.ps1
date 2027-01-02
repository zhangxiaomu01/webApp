param(
    [switch]$BuildOnly,
    [switch]$Verify,
    [switch]$Capture,
    [switch]$Paused
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..\..").Path
$base="$root\docs\tech\d67"
$stage="$root\.godot\testing\d69tech"
# Generate a standalone launcher. Never call the original launcher or write its live tree.
$utf8=New-Object System.Text.UTF8Encoding($false)
function Edit-TintSource([string]$code,[hashtable]$changes) {
    foreach ($key in $changes.Keys) {
        if ($code.IndexOf($key) -lt 0 -or $code.IndexOf($key) -ne $code.LastIndexOf($key)) {throw "Upstream changed: $key"}
        $code=$code.Replace($key,$changes[$key])
    }
    return $code
}
$code=Edit-TintSource ([IO.File]::ReadAllText("$base\crowd.ps1")) @{
    '\testing\d67tech'='\testing\d69tech'
    'DaqianluCrowdD67'='DaqianluTintD69'
    'crowd.log'='tint.log'
    '$env:DOTNET_CLI_HOME='='. "$root\docs\tech\d69\hooks.ps1"
$env:DOTNET_CLI_HOME='
}
if ($code.Contains('d67tech')){ throw 'Unexpected staging path.' }
New-Item -ItemType Directory -Force -Path $stage | Out-Null
foreach ($dir in $base,$PSScriptRoot) {
    Get-ChildItem -LiteralPath $dir -Filter '*.cs.txt' | Copy-Item -Destination $stage
}
[IO.File]::WriteAllText("$stage\standalone.ps1",$code,$utf8)
& "$stage\standalone.ps1" @PSBoundParameters
