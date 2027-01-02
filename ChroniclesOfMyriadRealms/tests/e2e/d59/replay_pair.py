"""Recheck a duplicate set of native catalogue choices without any added controls."""
import bpy, sys, json, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()

output,*seeds=sys.argv[sys.argv.index('--')+1:]
rig=q.rig
ops=bpy.ops.d59
assert len(seeds)>1
keys=list(json.loads(bpy.data.texts['D59 · 人族清单.json'].as_string())['choices'])
report={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'cases':[]}
assert ops.original(sex=0,robe=0)=={'FINISHED'}
rig['PartLocks']=''
for s in [*seeds,*reversed(seeds)]:
    rig['LookSeed']=int(s)
    assert ops.shuffle(next_seed=False)=={'FINISHED'}
    graph=q.frame(0,'Idle')
    h=hashlib.sha256()
    for name,ob in sorted(q.meshes.items()):
        if ob.visible_get():
            h.update(name.encode('utf8'))
            h.update(q.world(ob,graph).tobytes())
    report['cases'].append(dict(seed=s,base={k:rig[k] for k in keys},geometry=h.hexdigest()))
assert all(r['base']==report['cases'][0]['base'] for r in report['cases'])
assert all(r['geometry']==report['cases'][0]['geometry'] for r in report['cases'])
with Path(output).open('x',encoding='utf8') as f:json.dump(report,f,indent=1)
print(report['cases'][0])
