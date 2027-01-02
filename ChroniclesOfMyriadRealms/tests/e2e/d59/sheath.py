"""Whole sheath surface-to-robe clearance, including fixtures. Run on the QA copy."""
import hashlib,itertools,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
import bpy
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
out=Path(sys.argv[sys.argv.index('--')+1])
report=dict(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),poses=0,
            groups={},focus={})
sc=q.meshes['Scabbard']
tri=np.array([list(f.vertices) for f in sc.data.loop_triangles])
assert len(tri)
p=np.array([tuple(v.co) for v in sc.data.vertices])[tri]
area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
tri=tri[area>.0002]
# Sweep a barycentric grid on long triangles including their edges. Minimum is an upper bound.
grid=np.array([(a,b,20-a-b) for a in range(21) for b in range(21-a)])/20.
for c,h in ((6,15),(5,17),(9,19)):
    robe=q.meshes[q.CLOTHES[c-1]]
    for clip,end in q.CLIPS.items():
        q.frame(0,clip,Costume=c-1,Hair=h,Face=0,FaceType=1,Eyes=1,Brows=2,Trinket=0,R9Gaze=False,
                Sword=True,Scabbard=True,Hairpin=2,Fringe=2)
        samples=[]
        for t in range(end+1):
            q.scene.frame_set(t)
            dg=bpy.context.evaluated_depsgraph_get()
            assert robe.visible_get() and robe.matrix_world==sc.matrix_world
            tree=BVHTree.FromObject(robe,dg)
            hit=tree.overlap(BVHTree.FromObject(sc,dg))
            if hit:dist=0.
            else:
                # Reverse direction gives a low-cost bound using robe vertices on the back.
                sv=q.world(sc,dg)
                top=sv[tri]
                subset=top[np.max(np.linalg.norm(top-top[:,[1,2,0]],axis=-1),axis=1)>.25]
                coords=grid@subset
                check=np.concatenate([sv,coords.reshape(-1,3)])
                ids=np.unique(np.around(check,4),axis=0,return_index=True)[1]
                dist=min(tree.find_nearest(v)[3] for v in check[ids])
            samples.append(round(float(dist),6))
            if t in [7,15,25] and clip in ['Idle','Cut']:
                report['focus'][f'W{c:02}-{clip}{t}']=[len(hit),round(float(dist),6)]
            report['poses']+=1
        key=f'W{c:02}-{clip}'
        report['groups'][key]=dict(n=end+1,gaps=sum(d>0 for d in samples),max_gap=max(samples),
                                   peak=samples.index(max(samples)))
        print(key,report['groups'][key],flush=True)
        out.write_text(json.dumps(report,indent=1),'utf8')
