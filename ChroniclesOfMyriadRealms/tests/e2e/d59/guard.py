"""D59 shoulder shell check. Hit counts alone do not prove visibility."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib
import json
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()

ob=q.meshes['RobeGuard']
mesh=ob.data
group=list(range(len(mesh.vertices)))


def root(a):
    while group[a]!=a:
        group[a]=group[group[a]]
        a=group[a]
    return a


for e in mesh.edges:
    a,b=e.vertices
    group[root(a)]=root(b)
parts=defaultdict(list)
for f in mesh.polygons:
    parts[root(f.vertices[0])].append(f)
plates={-1:[],1:[]}
lining={-1:defaultdict(list),1:defaultdict(list)}
for fs in parts.values():
    ids={i for f in fs for i in f.vertices}
    mats={mesh.materials[f.material_index].name for f in fs}
    xyz=np.array([mesh.vertices[i].co[:] for i in ids])
    side=1 if xyz[:,0].mean()>0 else -1
    if xyz[:,2].max()<2.04 or (xyz[:,0]*side).min()<.01:continue
    if {'forged','oxide','toffee'}<=mats:
        plates[side].append((xyz[:,2].max(),fs))
    elif 'brick' in mats:
        lining[side]['sleeve' if 'claret' in mats else 'seam'].extend(fs)
assert all(len(plates[s])==2 and all(lining[s].get(k) for k in ['sleeve','seam']) for s in [-1,1])
lookup={}
for s,key in [(1,'L'),(-1,'R')]:
    for i,(_,fs) in enumerate(sorted(plates[s],key=lambda p:p[0])):
        lookup[key+('lower' if i==0 else 'upper')]=fs
    for label,fs in lining[s].items():lookup[key+label]=fs
# Each connected component is closed over its own vertex list.
regions={}
for k,fs in lookup.items():
    ids=sorted({i for f in fs for i in f.vertices})
    indices={n:i for i,n in enumerate(ids)}
    regions[k]=ids,[[indices[i] for i in f.vertices] for f in fs]
coords=np.empty((len(mesh.vertices),3),np.float32)
report=dict(source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
            regions={k:len(fs) for k,fs in lookup.items()},poses=0,groups={})
args=sys.argv[sys.argv.index('--')+1:]
clips={'Fit':0}|q.CLIPS
for size,sex,h,b,d in [('standard',0,100,2,0),('male',1,100,2,0),('short',0,92,4,0),
                       ('tall',1,108,1,0),('wide',1,92,5,1),('thin',0,108,1,-1)]:
    bad=Counter()
    counts=Counter()
    worst={}
    samples={}
    total=0
    for action,last in clips.items():
        for t in range(last+1):
            if '--sample' in args and t not in (0,7,13,19,26,39):continue
            dg=q.frame(t,action,Costume=8,Height=h,Build=b,Face=sex,
                       **{k:d for k in ['Shoulders','Chest','Waist','Hips','Arms','Legs']})
            evaluated=ob.evaluated_get(dg)
            assert len(evaluated.data.vertices)==len(coords)
            evaluated.data.vertices.foreach_get('co',coords.ravel())
            tree={k:BVHTree.FromPolygons(coords[ids],polys) for k,(ids,polys) in regions.items()}
            hits={side+layer+'-'+liner:len(tree[side+layer].overlap(tree[side+liner]))
                  for side in 'LR' for layer in ('lower','upper') for liner in ('sleeve','seam')}
            total+=1
            report['poses']+=1
            if any(hits.values()):bad[action]+=1
            if (action,t) in [('Idle',0),('Cut',19),('Run',26),('Sweep',39)]:
                samples[f'{action}{t}']=hits
            for pair,n in hits.items():
                if n:
                    counts[pair]+=1
                    if pair not in worst or worst[pair][0]<n:worst[pair]=[n,action,t]
    report['groups'][size]=dict(poses=total,hit_poses=sum(bad.values()),actions=bad,counts=counts,
                                peak=worst,samples=samples)
    print(size,total,sum(bad.values()),counts,flush=True)
Path(args[0]).write_text(json.dumps(report,indent=2),'utf8')
