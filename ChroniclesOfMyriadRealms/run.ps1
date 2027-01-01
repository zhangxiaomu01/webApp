param(
  [string]$GodotHome = $(if ($env:GODOT_HOME) {$env:GODOT_HOME} else {"D:\Software\Godot_v4.8-stable_mono_win64"}),
  [switch]$SelfTest,
  [switch]$Capture,[switch]$NoBuild
)
$ErrorActionPreference = "Stop"
Push-Location -LiteralPath $PSScriptRoot
try {
  $env:GODOT_HOME = $GodotHome
  $exe = Get-ChildItem -LiteralPath $GodotHome -Filter "*mono*console.exe" | Select-Object -First 1
  if (!$exe) {throw "Set -GodotHome to your Godot 4.8 .NET installation directory"}
  if (!$NoBuild) {
    $env:DOTNET_CLI_HOME="$PSScriptRoot\.godot\sdk"
    $env:NUGET_PACKAGES="$PSScriptRoot\.godot\packages"
    $env:DOTNET_CLI_TELEMETRY_OPTOUT=1
    $env:DOTNET_NOLOGO=1
    $env:DOTNET_GENERATE_ASPNET_CERTIFICATE="false"
    $env:DOTNET_ADD_GLOBAL_TOOLS_TO_PATH="false"
    dotnet build Daqianlu.csproj --nologo -v:q /p:UseSharedCompilation=false
    if ($LASTEXITCODE -ne 0) {throw "Build failed"}
  }
  if ($SelfTest) { & $exe.FullName --headless --path . -- --selftest }
  elseif ($Capture) { & $exe.FullName --path . -- --capture }
  else { & $exe.FullName --path . }
  if ($LASTEXITCODE -ne 0) {throw "Godot exit $LASTEXITCODE"}
} finally { Pop-Location }


