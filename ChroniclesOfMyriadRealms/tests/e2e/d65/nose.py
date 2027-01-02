"""Compare evaluated nose triangles between two consecutive D65 releases."""
import argparse,sys,json,bpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m
parser=argparse.ArgumentParser()
for key in ('prior','model','output'):
    parser.add_argument(key,type=Path)
p=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not p.output.exists()
def scan(path):
    m.load(path)
    result={}
    for sex,limit in enumerate(m.COUNT):
        for n in range(1,limit+1):
            dg=m.evaluate(**m.FIXED,Face=sex,D65Face=n)
            obj=bpy.data.objects[m.NAMES[sex]].evaluated_get(dg)
            verts=m.get_points(obj)
            ids=set(m.components(obj.data)['nose'])
            real=[tuple(f.vertices) for f in obj.data.loop_triangles if f.vertices[0] in ids]
            bvh=BVHTree.FromPolygons(verts,real,all_triangles=True)
            hits=sum(i<j and set(real[i]).isdisjoint(real[j]) for i,j in bvh.overlap(bvh))
            # Keep each quad's first diagonal fixed when comparing normals between versions.
            triangles=[(f.vertices[0],f.vertices[i],f.vertices[i+1]) for f in obj.data.polygons
                       if f.vertices[0] in ids for i in range(1,len(f.vertices)-1)]
            a,b,c=verts[np.array(triangles)].transpose(1,0,2)
            cross=np.cross(b-a,c-a)
            norms=np.linalg.norm(cross,axis=-1)
            assert np.min(norms)>1e-12
            result[m.label(sex,n)]=(triangles,cross/norms[:,None],norms/2,hits)
    return result
base=scan(p.prior)
new=scan(p.model)
cases={}
for code,(tri,norm,area,hits) in new.items():
    old,ref,prior,prev=base[code]
    assert tri==old
    dots=(norm*ref).sum(axis=-1)
    cases[code]=dict(count=len(tri),min_area_ratio=float(min(area/prior)),min_dot=float(min(dots)),
                     reversed=int((dots<=0).sum()),prior_overlaps=prev,overlaps=hits)
    print(code,cases[code])
p.output.write_text(json.dumps(dict(source=m.checksum(p.model),prior=m.checksum(p.prior),cases=cases),indent=1),'utf8')

