"""Compare cheek contact and facial feature contact across Cut. Background Blender only."""
import argparse, sys, json, bpy
from pathlib import Path
from collections import Counter
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m

p=argparse.ArgumentParser()
p.add_argument('model',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not a.output.exists()
m.load(a.model)
anim=m.rig.animation_data
anim.action=bpy.data.actions['Cut']
anim.action_slot=anim.action.slots[0]
frames=list(range(20,31))
cases={}
for sex,maximum in enumerate(m.COUNT):
    obj=bpy.data.objects[m.NAMES[sex]]
    parts=m.components(obj.data)
    groups={'head':set(parts['head']),'features':set(parts['nose']+parts['lips']+parts['eyes'])}
    indices={k:[tuple(f.vertices) for f in obj.data.polygons if f.vertices[0] in ids] for k,ids in groups.items()}
    for gaze in (False,True):
        for frame in frames:
            m.scene.frame_set(frame)
            for n in range(1,maximum+1):
                key=m.label(sex,n)+'-g'+str(int(gaze))
                results=cases.setdefault(key,{})
                for k,v in (m.FIXED|dict(Face=sex,D65Face=n,R9Gaze=gaze)).items():
                    m.rig[k]=type(m.rig[k])(v)
                m.rig.update_tag()
                m.scene.frame_set(frame)
                bpy.context.view_layer.update()
                dg=bpy.context.evaluated_depsgraph_get()
                face=obj.evaluated_get(dg)
                pts=m.get_points(face)
                wear=bpy.data.objects['RobeWhite'].evaluated_get(dg)
                cloth=BVHTree.FromPolygons(m.get_points(wear),[tuple(f.vertices) for f in wear.data.polygons])
                def primary(index):
                    weights=Counter()
                    for i in wear.data.polygons[index].vertices:
                        for w in wear.data.vertices[i].groups:
                            weights[wear.vertex_groups[w.group].name]+=w.weight
                    return weights.most_common(1)[0][0]
                for group,faces in indices.items():
                    hits=BVHTree.FromPolygons(pts,faces).overlap(cloth)
                    if hits:
                        results.setdefault(frame,{})[group]=dict(Counter(primary(j) for _,j in hits))
print({k:v for k,v in cases.items() if v})
a.output.write_text(json.dumps(dict(source=m.checksum(a.model),frames=frames,cases=cases),indent=1),'utf8')

