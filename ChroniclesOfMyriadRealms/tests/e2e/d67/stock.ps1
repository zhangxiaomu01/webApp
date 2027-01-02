# PowerShell 7.6 / .NET 10. Read the stock R9 world model in memory, without launching Godot.
param([string]$Reference='.godot/mono/temp/bin/Debug/Daqianlu.dll',[int]$Minute=699)
$ErrorActionPreference='Stop'
if([System.Environment]::Version.Major -lt 10){throw 'Requires .NET 10 host'}
$sha=(Get-FileHash -LiteralPath $Reference).Hash
if($sha -ne '8E63FFCDBABDB3E87321ED411499571B2CD77A8A568E358A11CAD21403DECFD9'){throw 'R9 reference not present; use the archived stock.json'}
$assembly=[Reflection.Assembly]::LoadFrom((Resolve-Path -LiteralPath $Reference).ProviderPath)
$model=$assembly.GetType('World',$true)
$world=$model::Create(1701)
$world.AdvanceMinutes($Minute-$world.Minute,$false)
$people=foreach($i in 0..63){
    $cell=$world.Villagers[$i]
    $day=$world.Locals[$i]
    [ordered]@{
        slot=$i
        person=$world.People[$day.Person].Id
        x=$model::X($cell)*36+18
        y=$model::Y($cell)*36+18
        phase=$day.Phase
        walking=(!$day.Blocked -and $world.Now -lt $day.Arrive)
        destination=$day.Goal
        job=$world.People[$day.Person].Job
    }
}
[ordered]@{reference=$sha;seed=$world.Seed;minute=$world.Minute;slots=$people}|ConvertTo-Json -Depth 5
