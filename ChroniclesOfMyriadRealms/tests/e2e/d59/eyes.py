"""Independent iris visibility probes. Ray hits are triage data, not proof of visible defects."""
from pathlib import Path
import bpy
import json
import math
import hashlib
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
result={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        'normal':[], 'extremes':[], 'hair':[]}
hairstyles={ob.get('HairID'):ob for ob in q.meshes.values() if ob.get('HairID')}


def indices(name):
    m=q.meshes[name].data
    a=m.attributes['D59Pigment']
    return sorted({(i if a.domain=='POINT' else m.loops[i].vertex_index)
                   for i,item in enumerate(a.data) if item.value==3})


probes={k:indices(k) for k in ('FaceM','FaceF','Portrait')}
assert all(probes.values())
result['iris_vertices']={k:len(v) for k,v in probes.items()}


def coverage(sex,f,e,extreme=0,style=0,tilt=0):
    opts={k:float(extreme) for k in ['EyeSpacing','EyeHeight','EyeLength','EyeOpen',
                                      'EyeTilt','LowerLid','IrisSize','BrowHeight','BrowWeight','BrowArch','BrowSpacing']}
    dg=q.frame(0,'Idle',Face=sex,FaceType=f,Eyes=e,Hair=style,R9Gaze=bool(tilt),**opts)
    k='Portrait' if f else ('FaceM' if sex else 'FaceF')
    face=q.meshes[k]
    h=hairstyles.get(style)
    assert face.visible_get() and (not h or h.visible_get())
    tree=BVHTree.FromObject(face,dg)
    hair=BVHTree.FromObject(h,dg) if h else None
    vertices=face.evaluated_get(dg).data.vertices
    ray=Vector((0,-math.cos(math.radians(tilt)),math.sin(math.radians(tilt))))
    visible=[0,0]
    covered=[0,0]
    for i in probes[k]:
        v=vertices[i].co
        side=int(v.x>0)
        eye=v+ray*.00015
        if tree.ray_cast(eye,ray,1.8)[0] is not None:
            continue
        visible[side]+=1
        if hair and hair.ray_cast(eye,ray,1.8)[0] is not None:
            covered[side]+=1
    return dict(sex=sex,f=f,e=e,extreme=extreme,style=style,tilt=tilt,visible=visible,covered=covered)


for sex in range(2):
    for f in range(1,7):
        for e in range(1,13):
            result['normal'].append(coverage(sex,f,e))
            for level in [-1,1]:
                result['extremes'].append(coverage(sex,f,e,level))
    for f in [0,1,2,6]:
        for style in range(1,25):
            for tilt in (0,38):
                result['hair'].append(coverage(sex,f,1,style=style,tilt=tilt))
for group in ['normal','extremes','hair']:
    rows=result[group]
    result[group+'_summary']=dict(n=len(rows),min_visible=min(min(r['visible']) for r in rows),
         max_covered=max(max(r['covered']) for r in rows),
         zero_eye=sum(min(r['visible'])==0 for r in rows))
    print(group,result[group+'_summary'],flush=True)
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
