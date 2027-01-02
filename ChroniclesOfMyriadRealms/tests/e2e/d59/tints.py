"""Measure evaluated colors, authored palette preservation, link state, isolation, visible output."""
from pathlib import Path
import sys
import json
import hashlib
import numpy as np
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
result=dict(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
            targets={}, errors=[], link_checks=0)
count=0
zero=dict(SkinTint=0,HairTint=0,IrisTint=0,BrowTint=0,BrowLink=False)


def verify(test,label):
    if not test:
        result['errors'].append(label)
        print('FAIL',label,flush=True)


def read(mesh):
    p=mesh.color_attributes['Palette']
    values=np.empty((len(p.data),4),np.float32)
    p.data.foreach_get('color',values.ravel())
    return values


def acquire(ob,**values):
    global count
    count+=1
    graph=q.frame(0,'Idle',**(zero | values))
    v=ob.evaluated_get(graph)
    assert ob.visible_get() and not ob.hide_render and v.type=='MESH'
    return read(v.data)


def trials(key, obj, settings, targets):
    initial=read(obj.data)
    base=acquire(obj,**settings)
    areas=np.empty(len(initial),np.int32)
    obj.data.attributes['D59Pigment'].data.foreach_get('value',areas)
    verify(np.array_equal(initial,base),f'{key} original changed')
    records={}
    for tag,prop,limit in targets:
        subset=areas==tag
        verify(np.any(subset),f'{key} empty {prop}')
        checks=[]
        signatures=set()
        for i in [*range(limit+1),limit,1,0]:
            a=acquire(obj,**settings,**{prop:i})
            verify(np.array_equal(a[~subset],base[~subset]),f'{key} leakage {prop}/{i}')
            verify(np.array_equal(a[:,3],base[:,3]),f'{key} alpha {prop}/{i}')
            if i==0:
                verify(np.array_equal(a,base),f'{key} restore {prop}')
            changes=int(np.count_nonzero(np.any(a!=base,axis=1)))
            if i:
                verify(changes>0,f'{key} unchanged {prop}/{i}')
            if tag==4:
                linked=acquire(obj,**settings,HairTint=i,BrowTint=(i+3)%6,BrowLink=True)
                verify(np.array_equal(a[subset],linked[subset]),f'{key} wrong link {i}')
                hidden=acquire(obj,**settings,HairTint=i,BrowTint=0,BrowLink=False)
                verify(np.array_equal(hidden[subset],base[subset]),f'{key} wrong unlink {i}')
                result['link_checks']+=1
            signatures.add(hashlib.sha256(a[subset].tobytes()).hexdigest())
            checks.append(changes)
        verify(len(signatures)==limit+1,f'{key} duplicate {prop}')
        verify(np.array_equal(read(obj.data),initial),f'{key} source changed')
        records[prop]=dict(region=int(subset.sum()),changed=checks,unique=len(signatures))
    result['targets'][key]=records


skin=[(1,'SkinTint',4)]
hair=[(2,'HairTint',5)]
face=skin+[(3,'IrisTint',4),(4,'BrowTint',5)]
for sex in [0,1]:
    for kind in range(7):
        ob=q.meshes['Portrait' if kind else ('FaceM' if sex else 'FaceF')]
        trials(f'F{kind}-S{sex}',ob,dict(FaceType=kind,Face=sex,Hair=0),face)
for i in range(1,25):
    ob=next(ob for ob in q.meshes.values() if ob.get('HairID')==i)
    trials(f'H{i:02}',ob,dict(Hair=i,FaceType=1),hair)
for n,costume in [('Body',0),('RobeHerb',6),('RobeFerry',9)]:
    trials(n,q.meshes[n],dict(Costume=costume),skin)
result['samples']=count
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf8')
print(len(result['targets']),count,result['link_checks'],'errors',len(result['errors']))
assert not result['errors']
