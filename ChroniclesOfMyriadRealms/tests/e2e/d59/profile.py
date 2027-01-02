"""Isolate eyelid and iris behavior before hair or accessory occlusion."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,radians
import hashlib
import bpy
import sys
import json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
face=q.meshes['Portrait']
base=face.data
zone=base.attributes['D59Pigment']
ids=sorted({i if zone.domain=='POINT' else base.loops[i].vertex_index for i,s in enumerate(zone.data) if s.value==3})
assert ids
rows={}
angles=[0,45,65,75,85,90]
report=dict(source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),iris_vertices=len(ids),
            tested=0,definition='Each count is one sex / face / paired eyes / side / angle. No hair.',groups=rows)
for gaze in (False,True):
    pitch=38 if gaze else 0
    for sex in (0,1):
        for f in range(1,7):
            for e in range(1,13):
                dg=q.frame(0,'Idle',Face=sex,FaceType=f,Eyes=e,Hair=0,R9Gaze=gaze)
                geo=face.evaluated_get(dg).data
                points=[geo.vertices[i].co.copy() for i in ids]
                tree=BVHTree.FromObject(face,dg)
                for y in angles:
                    for sign in (1,-1):
                        key=f'{pitch}-{y}'
                        rec=rows.setdefault(key,dict(n=0,missing_near=0,visible_far=0,low_near=len(ids),
                                                    max_far=0,first_missing=None,peak_far=None))
                        a=radians(sign*y)
                        p=radians(pitch)
                        ray=Vector((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))
                        counts=[0,0]
                        for v in points:
                            if tree.ray_cast(v+ray*.00015,ray,2)[0] is None:
                                counts[int(sign*v.x<0)]+=1
                        close,remote=counts
                        rec['n']+=1
                        rec['low_near']=min(rec['low_near'],close)
                        if close==0:
                            rec['missing_near']+=1
                            if not rec['first_missing']:rec['first_missing']=[sex,f,e,sign]
                        if remote:
                            rec['visible_far']+=1
                            if rec['max_far']<remote:
                                rec['max_far']=remote
                                rec['peak_far']=[sex,f,e,sign]
                        report['tested']+=1
for k,v in rows.items():print(k,v['missing_near'],v['visible_far'],v['max_far'])
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2),'utf8')
