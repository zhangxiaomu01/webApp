"""Orthographic body front-surface test on W09. Checks only the visible arm region."""
import bpy
from pathlib import Path
import sys
import math
import hashlib
import json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from collections import Counter

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
settings,target=sys.argv[sys.argv.index('--')+1:]
cases=json.loads(Path(settings).read_text('utf-8-sig'))
report=dict(source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),views={})
body=q.meshes['Body']
bone=[body.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in body.data.vertices]
region=[k.startswith('upper_') for k in bone]
faces={f.index for f in body.data.polygons if all(region[i] for i in f.vertices)}
assert faces
last=None
for tag,action,t,yaw,pitch,controls,params in cases:
    spec=(action,t,controls)
    if spec!=last:
        last=spec
        dg=q.frame(t,action,**controls)
        arm=body.evaluated_get(dg)
        mat=arm.matrix_world.inverted()
        rot=mat.to_3x3()
        pts=q.world(body,dg)
        trees={}
        for name,ob in q.meshes.items():
            if not ob.visible_get():continue
            assert ob.evaluated_get(dg).matrix_world==arm.matrix_world
            trees[name]=BVHTree.FromObject(ob,dg)
        skin=trees.pop('Body')
        assert 'RobeGuard' in trees
    cx,cy,cz,span,w,h=params
    focus=Vector((cx,cy,cz))
    y=math.radians(yaw)
    p=math.radians(pitch)
    toward=Vector((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)))
    right=Vector((math.cos(y),math.sin(y),0))
    up=toward.cross(right)
    projection=np.array([right,-up])
    origin=mat@(focus+toward*12)
    scale=span/max(w,h)
    xstep=rot@right*scale
    ystep=rot@(-up)*scale
    ray=rot@(-toward)
    visited=set()
    uncovered=[]
    arms=Counter()
    for side in ('upper_L','upper_R'):
        arr=pts[[k==side for k in bone]]
        pix=(arr-np.array(focus))@projection.T/scale+[w*.5-.5,h*.5-.5]
        lx,ly=np.maximum(np.floor(pix.min(axis=0))-1,0).astype(int)
        hx,hy=np.minimum(np.ceil(pix.max(axis=0))+2,[w,h]).astype(int)
        for u in range(lx,hx):
            start=origin+xstep*(u-w*.5+.5)
            for v in range(ly,hy):
                if (u,v) in visited:continue
                visited.add((u,v))
                point=start+ystep*(v-h*.5+.5)
                _,_,i,distance=skin.ray_cast(point,ray)
                if i not in faces:continue
                arms['checked']+=1
                if any(b.ray_cast(point,ray,distance)[0] is not None for b in trees.values()):continue
                uncovered.append((int(u),int(v),i))
    report['views'][tag]=dict(arm=arms['checked'],visible=len(uncovered),examples=uncovered[:3])
report['arm_probes']=sum(x['arm'] for x in report['views'].values())
report['exposed']=sum(x['visible'] for x in report['views'].values())
print('checked',report['arm_probes'],'visible',report['exposed'],len(report['views']),flush=True)
Path(target).write_text(json.dumps(report,indent=2),'utf8')
