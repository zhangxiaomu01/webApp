# Operate on the generated sources in d69tech/live only. Called after D67's checked edits.
if ($live -ne "$root\.godot\testing\d69tech\live"){throw 'Isolated directory required.'}
Copy-Item "$root\docs\art\d69\masks.json" "$live\assets\HumanCrowd\masks.json"
function Edit-TintCopy([string]$file,[hashtable]$changes) {
    $path="$live\src\$file"
    $code=Edit-TintSource ([IO.File]::ReadAllText($path)) $changes
    [IO.File]::WriteAllText($path,$code,$utf8)
}
$shader=[IO.File]::ReadAllText("$root\docs\tech\d69\pigment.gdshader.inc").TrimEnd()
Edit-TintCopy 'HumanRig.cs' @{
    'doc.AppendFromFile(path, data)'='doc.AppendFromBuffer(PigmentBytes(path), Path.GetDirectoryName(path)!, data)'
    'void fragment() {'=($shader + ' void fragment() {')
    'max(COLOR.rgb, vec3(0.))'='max(tinted_rgb, vec3(0.))'
}
Edit-TintCopy 'Crowd.cs' @{
    'if(verify){VerifyCrowd();'='if(verify){VerifyTint();VerifyCrowd();'
    'if(crowdCapture)CaptureCrowd();'='if(crowdCapture)CaptureTint();'
    'shown.Clear();'='ApplyTint(rig,HeroLook); shown.Clear();'
    'bool changed=created||view.Outfit!=look;'='bool changed=created||view.Outfit!=look; bool painted=ApplyTint(a,look);'
    'if(!changed && view.Gallery'='if(!painted && !changed && view.Gallery'
    'GetWindow().Title='='GetWindow().Title=TintTitle; //'
}
Edit-TintCopy 'CrowdControls.cs' @{
    'switch(k.Keycode)'='if(HandleTint(k.Keycode))return; switch(k.Keycode)'
    'int hit=-1;float best='='if(tintPanel && new Rect2(1040,100,376,379).HasPoint(mouse.Position))return; int hit=-1;float best='
}
$uiPath="$live\src\CrowdControls.cs"
$ui=[IO.File]::ReadAllText($uiPath)
$from=$ui.IndexOf('Box(0,781,1440,59,Panel);')
$to=$ui.IndexOf('if(crowdSlot<0)return;')
if ($from -lt 0 -or $to -lt $from) {throw 'Unrecognized control bar'}
[IO.File]::WriteAllText($uiPath,$ui.Remove($from,$to-$from).Insert($from,'DrawTintBar(); if(lineup)return; '),$utf8)
