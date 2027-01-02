"""Repeat native Blender choices, verify evaluated geometry and controls. One actor at a time."""
from collections import Counter
import bpy as B
import hashlib, math, time, sys, json
from pathlib import Path
from array import array

assert B.app.background
base=Path(__file__).resolve().parent
root=base.parents[3]
args=sys.argv[sys.argv.index('--')+1:]
dest=Path(args[0]).resolve()
assert dest.is_relative_to(root)
count=int(args[1]) if len(args)>1 else 10000
book=json.loads(B.data.texts['D59 · 人族清单.json'].as_string())
rig=B.data.objects['Human']
scene=B.context.scene
ops=B.ops.d59
start=time.monotonic()
props=list(book['choices'])
samples={}
counts={key:Counter() for key in props}
pairs=Counter()
outputs=set()
rechecks=0
geometry=0
meshset={o.name:o for o in scene.objects if o.type=='MESH'}
bodies=book['robes']
clips=['Idle','Walk','Run','Draw','Cut','Thrust','Rise','Sweep','Return','Fit']
assert ops.original(sex=0,robe=0)=={'FINISHED'}
rig['PartLocks']=''
def evaluate(seed,probe=False):
    global geometry
    rig['LookSeed']=seed
    assert ops.shuffle(next_seed=False)=={'FINISHED'}
    B.context.view_layer.update()
    actual=tuple(rig[p] for p in props)
    show=[o for o in meshset.values() if not o.hide_render]
    assert len([o for o in show if o.name in bodies])==1,seed
    assert bodies[rig['Costume']] in [o.name for o in show],seed
    assert len([o for o in show if o.get('HairID')])==1,seed
    assert any(o.get('HairID')==rig['Hair'] for o in show),seed
    assert 'Portrait' in [o.name for o in show] and not any(o.name in ('FaceF','FaceM') for o in show),seed
    assert all(o.hide_viewport==o.hide_render for o in meshset.values()),seed
    if not probe:return actual,None
    clip=clips[(seed//17)%len(clips)]
    assert ops.action(action=clip)=={'FINISHED'}
    frame=(seed*79)%(scene.frame_end+1)
    scene.frame_set(frame)
    dg=B.context.evaluated_depsgraph_get()
    h=hashlib.sha256()
    for ob in sorted(show,key=lambda o:o.name):
        obj=ob.evaluated_get(dg)
        vertices=obj.data.vertices
        assert len(vertices), (seed,ob.name)
        buf=array('f',[0.])*len(vertices)*3
        vertices.foreach_get('co',buf)
        assert all(math.isfinite(x) and abs(x)<20 for x in buf),(seed,ob.name)
        h.update(ob.name.encode())
        h.update(buf)
        geometry+=1
    return actual,h.hexdigest()
for seed in range(1,count+1):
    probe=seed%17==0 or seed in (1,count,1701,2720)
    actual,digest=evaluate(seed,probe)
    outputs.add(actual)
    for k,v in zip(props,actual):counts[k][v]+=1
    pairs[rig['Face'],rig['Costume'],rig['Hair']]+=1
    if probe:samples[seed]=(actual,digest)
    if seed%500==0:print('Generated',seed,len(outputs),round(time.monotonic()-start,1),flush=True)
for seed,expected in reversed(samples.items()):
    assert evaluate(seed,True)==expected,('replay',seed)
    rechecks+=1
def locktest():
    saved=tuple(rig[p] for p in props)
    for k,v in zip(props,saved):
        rig[k]=v
        rig['PartLocks']=k
        for seed in range(801,821):
            rig['LookSeed']=seed
            assert ops.shuffle(next_seed=False)=={'FINISHED'}
            assert rig[k]==v,(k,seed)
    rig['PartLocks']=''
locktest()
assert ops.original(sex=0,robe=0)=={'FINISHED'}
report={'blend':hashlib.sha256(Path(B.data.filepath).read_bytes()).hexdigest(),'version':B.app.version_string,
    'count':count,'uniqueSelections':len(outputs),'sexHairClothes':len(pairs),'bins':counts,'reverseReplay':rechecks,
    'evaluatedMeshes':geometry,'lockTests':len(props)*20,'seconds':round(time.monotonic()-start,2)}
dest.parent.mkdir(exist_ok=True,parents=True)
dest.write_text(json.dumps(report,indent=2),encoding='utf8')
print('Completed',count,'selections,',rechecks,'replays,',geometry,'mesh evaluations')
