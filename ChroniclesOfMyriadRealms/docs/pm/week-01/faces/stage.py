"""Prepare an isolated Godot capture project using the same Main, rig and town scripts."""
from pathlib import Path
import json, shutil, hashlib, sys

here=Path(__file__).resolve().parent
root=here.parents[3]
motion='--motion' in sys.argv
contact='--contact' in sys.argv
assert not (motion and contact)
stage=root/'.godot/testing'/('d65contact' if contact else 'd65motion' if motion else 'd65pm')
stage.mkdir(parents=True,exist_ok=True)
originals={}
for item in ['Main.tscn','Daqianlu.csproj','project.godot','assets/region','assets/demo','src','tests/unit']:
    p=root/item
    for f in ([p] if p.is_file() else p.iterdir()):
        if f.suffix not in ('.cs','.tscn','.csproj','.godot','.json','.png'):continue
        r=f.relative_to(root)
        (stage/r.parent).mkdir(exist_ok=True,parents=True)
        shutil.copyfile(f,stage/r)
        originals[r.as_posix()]=hashlib.sha256(f.read_bytes()).hexdigest()

def patch(path,a,b):
    f=stage/path
    s=f.read_text(encoding='utf8')
    assert s.count(a)==1,(path,a)
    f.write_text(s.replace(a,b),encoding='utf8')

patch('project.godot','custom_user_dir_name="DaqianluDemo"','custom_user_dir_name="DaqianluFacesReview"')
patch('src/Realtime.cs','res://.godot/testing/d57','res://.godot/testing/d65')
patch('src/HumanRig.cs','name.StartsWith("Face") ? 3','(name.StartsWith("Face") || name == "MaleBinding") ? 3')
patch('src/HumanRig.cs','    public void Dress(HumanLook look)',r'''
    public void CompareFace(string id, bool armed) {
        bool male=id[0]=='M';
        string target=id.EndsWith("00")?"Face"+id[0]:"Face"+id;
        foreach (var (name, node) in parts) {
            node.Visible = name switch {
                "Body" or "RobeWhite" or "HairH13" => true,
                "MaleBinding" => male,
                "Sword" or "Scabbard" => armed,
                _ => name==target
            };
        }
        if(!parts[target].Visible || !parts["HairH13"].Visible ||
            parts.Values.Count(p=>p.Visible)!=(4+(male?1:0)+(armed?2:0)))
            throw new InvalidDataException($"D65 unexpected clothing for {id}");
    }
    public void Dress(HumanLook look)''')
f=stage/'src/RealtimeCapture.cs'
s=f.read_text(encoding='utf8')
capture=(here/'capture.cs.in').read_text(encoding='utf8')
if motion or contact:
    capture=capture[:capture.index('    static readonly string[] Views')]+(here/('motion.cs.in' if motion else 'contact.cs.in')).read_text(encoding='utf8')
    patch('src/HumanRig.cs','zoom < 1.9f ? 320 : 470;','zoom < 1.9f ? 320 : zoom < 2.7f ? 470 : zoom < 4.1f ? 720 : 1024;')
    patch('src/Realtime.cs','        DrawTown();','        var saved=camera; camera.Y -= 15 * Mathf.SmoothStep(2.45f, 4.4f, zoom); DrawTown(); camera=saved;')
    out=stage/'assets/HumanRealtime'
    out.mkdir(exist_ok=True,parents=True)
    for file in ('Human.glb','receipt.json'):
        shutil.copyfile(here/'runtime'/file,out/file)
    assert hashlib.sha256((out/'Human.glb').read_bytes()).hexdigest()==json.loads((out/'receipt.json').read_text())['glb']
f.write_text(s[:s.index('    void SetRigFrame(int index)')]+capture,encoding='utf8')
(stage/'originals.json').write_text(json.dumps(originals,indent=2),encoding='utf8')
print(stage, len(originals), 'files from the working copy')
