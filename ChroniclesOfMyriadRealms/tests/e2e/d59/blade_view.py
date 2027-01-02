"""Measure whether hair blocks the full visible width inside an unsheathed blade.
Read the four expanded CSVs from a single snapshot. Keep raw rows in the local test directory.
"""
import csv,json,sys,itertools,hashlib,math,argparse
from collections import Counter
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
ap=argparse.ArgumentParser()
ap.add_argument('prefix',type=Path)
ap.add_argument('output',type=Path)
ap.add_argument('--limit',type=int,default=0)
ap.add_argument('--substeps',type=int,choices=range(1,17),default=2)
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
digest=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
reference=json.loads(args.prefix.with_name(args.prefix.name+'-expanded-summary.json').read_text('utf8'))
assert digest==reference['source']
cases=[]
for r in reference['runs']:
    f=args.prefix.parent/r['csv']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
    with f.open('r',encoding='utf-8-sig') as src:
        cases.extend(x for x in csv.DictReader(src) if int(x['HairBlade']))
assert len(cases)==reference['positive']['HairBlade']
cases.sort(key=lambda x:(x['action']!='Cut',x['hair'],x['action'],x['size'],x['gaze'],int(x['frame'])))
if args.limit:cases=cases[:args.limit]
parts={o['HairID']:k for k,o in q.meshes.items() if o.get('HairID')}
shapes=['Shoulders','Chest','Waist','Hips','Arms','Legs']
sizes={'standard':(0,100,2,0),'male':(1,100,2,0),'wide':(1,92,5,1),'thin':(0,108,1,-1)}
s=q.meshes['Sword']
blade={p.index for p in s.data.polygons if s.data.materials[p.material_index].name in ('silver','shade','edge')}
bidx=list({v for i in blade for v in s.data.polygons[i].vertices})
grip=list({v for p in s.data.polygons if s.data.materials[p.material_index].name=='wine' for v in p.vertices})
near=18.75*2.45
street=18.75*.87
step=1/(args.substeps*near)

def bvh(ob,dg):
    m=ob.evaluated_get(dg).matrix_world
    if np.allclose(np.array(m),np.eye(4),atol=1e-7):return BVHTree.FromObject(ob,dg)
    return BVHTree.FromPolygons(q.world(ob,dg),[tuple(p.vertices) for p in ob.evaluated_get(dg).data.polygons])

def evaluate(r):
    h=int(r['hair'])
    sex,height,build,g=sizes[r['size']]
    assert int(r['robe'])==6 and r['mode']=='sword'
    opts=dict(Face=sex,Height=height,Build=build,Hair=h,FaceType=0,Costume=5,
              Trinket=0,Mask=False,Hat=False,Hood=False,Bag=False,Quiver=False,
              Sword=True,Scabbard=True,R9Gaze=bool(int(r['gaze'])),Fringe=0,Hairpin=0,
              **{k:g for k in shapes})
    dg=q.frame(int(r['frame']),r['action'],**opts)
    active={k:o for k,o in q.meshes.items() if o.visible_get()}
    hs=active.pop(parts[h])
    assert active.pop('Sword')==s
    sword,hair=bvh(s,dg),bvh(hs,dg)
    overlaps=[(i,j) for i,j in sword.overlap(hair) if i in blade]
    assert len(overlaps)==int(r['HairBlade']),(r['hair'],r['action'],r['size'],r['frame'],len(overlaps))
    world=[bvh(o,dg) for o in active.values()]
    xyz=q.world(s,dg)
    # The sword is rigid. Orient its principal axis from the wrapped handle to the tip.
    axis=np.linalg.svd(xyz-xyz.mean(axis=0),full_matrices=False)[2][0]
    if (xyz[grip].mean(axis=0)-xyz.mean(axis=0))@axis>0:axis=-axis
    axis=Vector(axis).normalized()
    blade_xyz=xyz[bidx]
    coords=blade_xyz@np.array(axis)
    # Centre projected strips on the blade, including bevels.
    base=Vector(blade_xyz.mean(axis=0))+axis*float(coords.min()-coords.mean())
    for yaw in range(0,360,45):
        a,b=math.radians(yaw),math.radians(38)
        view=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
        u=(axis-view*axis.dot(view)).normalized()
        v=view.cross(u)
        x=(blade_xyz-np.array(base))@np.array(u)
        y=(blade_xyz-np.array(base))@np.array(v)
        rows=range(math.floor(float(y.min())/step),math.ceil(float(y.max())/step)+1)
        cols=range(math.floor(float(x.min())/step),math.ceil(float(x.max())/step)+1)
        ray=-view
        strip=[]
        for col in cols:
            start=base+u*(step*col)+view*8
            visible=blocked=0
            for row in rows:
                origin=start+v*(step*row)
                _,_,idx,d=sword.ray_cast(origin,ray,16)
                if idx not in blade:continue
                if any(tree.ray_cast(origin,ray,d-1e-5)[0] is not None for tree in world):continue
                visible+=1
                if hair.ray_cast(origin,ray,d-1e-5)[0] is not None:blocked+=1
            strip.append((visible,blocked))
        # + visible with hair, X fully hidden by hair, . otherwise occluded
        code=''.join('+' if n>z else 'X' if n else '.' for n,z in strip)
        runs=[(c,len(list(g))) for c,g in itertools.groupby(code)]
        cut=max([n for j,(c,n) in enumerate(runs) if c=='X' and 0<j<len(runs)-1 and
                 runs[j-1][0]==runs[j+1][0]=='+'] or [0])
        longest=max([n for c,n in runs if c=='X'] or [0])
        yield {'hair':h,'size':r['size'],'gaze':r['gaze'],'action':r['action'],'frame':r['frame'],
               'yaw':yaw,'substeps':args.substeps,'pairs':len(overlaps),'pre':sum(n for n,_ in strip),
               'hidden':sum(z for _,z in strip),'gap':cut,'complete':longest,
               'strip':''.join(c+str(n) for c,n in runs)}
with args.output.open('x',encoding='utf8',newline='') as out:
    writer=None
    for i,r in enumerate(cases,1):
        for y in evaluate(r):
            if writer is None:
                writer=csv.DictWriter(out,fieldnames=list(y))
                writer.writeheader()
            writer.writerow(y)
        if i%20==0:
            out.flush()
            print(i,r['hair'],r['action'],flush=True)
print(len(cases),digest,'sampling pitch',step,'street',step*street,'close',step*near)
