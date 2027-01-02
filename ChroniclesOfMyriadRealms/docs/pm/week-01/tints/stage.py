"""Prepare a separate copy of an already built D69 preview for PM photography."""
from pathlib import Path
import hashlib,json,shutil
here=Path(__file__).resolve().parent
root=here.parents[3]
test=root/'.godot/testing'
source=test/'d69tech/live'
out=test/'d69pm/live'
out.mkdir(exist_ok=True,parents=True)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
logs={}
for mask in ['*.csproj','NuGet.Config','Main.tscn','project.godot','src/*.cs','tests/unit/*.cs','assets/HumanCrowd/*']:
    for f in source.glob(mask):
        if not f.is_file():continue
        rel=f.relative_to(source)
        (out/rel).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(f,out/rel)
        logs[rel.as_posix()]=sha(f)
assert logs['assets/HumanCrowd/Human.glb']==sha(root/'assets/HumanCrowd/Human.glb')
for f in (root/'docs/tech/d69').glob('*.cs.txt'):
    assert sha(f)==logs['src/'+f.stem],f'Rebuild D69 before capture, {f.name} changed.'
src=out/'src/Main.cs'
s=src.read_text(encoding='utf8')
assert s.count('ProcessCrowd(delta);')==1
src.write_text(s.replace('ProcessCrowd(delta);','if(args.Contains("--album")) Album(); else ProcessCrowd(delta);'),encoding='utf8')
shutil.copyfile(here/'Album.cs.in',out/'src/Album.cs')
(out/'photo').mkdir(exist_ok=True)
(out/'profile').mkdir(exist_ok=True)
(out/'photo'/'source.json').write_text(json.dumps(logs,indent=2)+'\n',encoding='utf8')
print('D69',len(logs),'source files included.',logs['assets/HumanCrowd/Human.glb'][:12])
