"""Identify the front-most mesh and material at points in the Run 16 rear-foot close-up."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,radians
from collections import Counter
from pathlib import Path
from hashlib import sha256
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
print(sha256(Path(bpy.data.filepath).read_bytes()).hexdigest())
for i in [4,5,10]:
    graph=q.frame(16,'Run',Costume=i-1,Face=1,Hair=7 if 'FaceType' in q.rig else 1,
                  Sword=False,Scabbard=False,Trinket=0)
    tree={}
    for n in ['Body',q.CLOTHES[i-1]]:
        m=q.meshes[n].evaluated_get(graph)
        tree[n]=BVHTree.FromObject(q.meshes[n],graph),m.matrix_world.inverted(),m.data
    for a in [0,25,38]:
        t=radians(a)
        toward=Vector((0,cos(t),sin(t)))
        up=Vector((0,-sin(t),cos(t)))
        C=Vector((0,0,.55))+toward*12
        def surface(x,y):
            v=C+(Vector((244.5-x,0,0))+up*(244.5-y))*1.66/490
            hits=[]
            for n,(b,m,data) in tree.items():
                p,norm,idx,d=b.ray_cast(m@v,m.to_3x3()@(-toward))
                if p is not None:
                    hits.append((d,n,data.materials[data.polygons[idx].material_index].name))
            return min(hits)[1:] if hits else ()
        seen=Counter()
        dots=[]
        for x in range(135,343):
            for y in range(195,490):
                item=surface(x,y)
                if item:
                    seen[item]+=1
                    if item[0]=='Body':
                        dots.append((x,y))
        print(f'W{i:02} Run 16 rear {a} Body visible {len(dots)} sample {dots[:6]}',dict(seen),flush=True)
