"""Screen clothed body and sword over a pose/size matrix. Counts need visual triage."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path
from hashlib import sha256
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0, str(Path(__file__).parent))
import verify as q

samples = {'Fit':[0], 'Idle':[0], 'Walk':[13,39], 'Run':[7,16,27],
           'Draw':[7,10,16], 'Cut':[16,21,27], 'Rise':[37,39,48],
           'Thrust':[5,27,31,55], 'Sweep':[25,37,39], 'Return':[6,19]}
shape = ['Shoulders','Chest','Waist','Hips','Arms','Legs']


def categories(ob):
    tags = []
    for v in ob.data.vertices:
        g = ob.vertex_groups[max(v.groups,key=lambda s:s.weight).group].name
        z = v.co.z
        if g in ('hips','chest','spine') and z<2.39:
            tag = 'torso'
        elif g.startswith('upper_') and z>1.99:
            tag = 'arm'
        elif g.startswith('shin_'):
            tag = 'shin'
        elif z > 2.37:
            tag = 'neck'
        else:
            tag = 'other'
        tags.append(tag)
    return tags


def run():
    p = argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--costumes',default='1,2,3,4,5,6,7,8,9,10')
    p.add_argument('--sizes',default='standard')
    p.add_argument('--frames',type=json.loads,default=samples)
    p.add_argument('--full',action='store_true')
    p.add_argument('--locate',action='store_true',help='print exposed mesh points and viewing angles')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    q.get()
    rig=q.rig
    stats = []
    source=sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    cases=dict(standard=(0,100,2,0), male=(1,100,2,0), short=(0,92,4,0), tall=(1,108,1,0),
               wide=(1,92,5,1), thin=(0,108,1,-1), short_m=(1,92,4,0), tall_f=(0,108,1,0))
    sword=q.meshes['Sword']
    blades={f.index for f in sword.data.polygons if sword.data.materials[f.material_index].name in ('silver','edge','shade')}
    assert blades, 'check sword material names'
    body=q.meshes['Body']
    tags=categories(body)
    masks={f.index:tags[f.vertices[0]] for f in body.data.polygons}
    directions=[Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),.47)).normalized()
                for a in range(0,360,45)]
    for size in args.sizes.split(','):
        sex,h,build,level=cases[size]
        settings=dict(Face=sex, Hair=(7 if sex else 1) if 'FaceType' in rig else sex, Trinket=1,
                      Sword=True,Scabbard=True)
        if size not in ('standard','male'):
            settings.update(Height=h, Build=build, **{c:float(level) for c in shape})
        for cut in map(int,args.costumes.split(',')):
            robe=q.meshes[q.CLOTHES[cut-1]]
            rows=[]
            for name, subset in args.frames.items():
                if name=='Fit' and name not in bpy.data.actions:
                    continue
                frames=range(q.CLIPS[name]+1) if args.full and name in q.CLIPS else subset
                for t in frames:
                    dg=q.frame(t,name,Costume=cut-1,**settings)
                    assert robe.visible_get() and body.visible_get() and sword.visible_get()
                    b=body.evaluated_get(dg)
                    assert len(b.data.polygons)==len(masks)
                    for ob in (sword,robe):
                        assert ob.evaluated_get(dg).matrix_world==b.matrix_world, 'mesh transforms differ'
                    body_tree=BVHTree.FromObject(body,dg)
                    sword_tree=BVHTree.FromObject(sword,dg)
                    garment=BVHTree.FromObject(robe,dg)
                    overlap=body_tree.overlap(garment)
                    sword_overlap=sword_tree.overlap(garment)
                    zones=Counter(masks[i] for i,_ in overlap)
                    # Flag vertices around a real crossing that are exposed in at least one direction.
                    # Hair and ornaments are deliberately ignored. This is a shortlist for render review.
                    suspects={v for i,_ in overlap for v in b.data.polygons[i].vertices
                              if tags[v] in ('torso','arm')}
                    exposed=Counter()
                    for vid in suspects:
                        pt=b.data.vertices[vid].co
                        for i,direction in enumerate(directions):
                            start=pt+direction*.001
                            if (garment.ray_cast(start,direction,3)[0] is None and
                                body_tree.ray_cast(start,direction,3)[0] is None):
                                if args.locate:
                                    print(robe.name, name, t, tags[vid], vid, tuple(round(a,3) for a in pt),
                                          'angle',i*45,flush=True)
                                exposed[tags[vid]]+=1
                                break
                    row=dict(size=size,robe=robe.name,action=name,frame=t,torsoHits=zones['torso'],
                             armHits=zones['arm'],shinHits=zones['shin'],neckHits=zones['neck'],
                             otherHits=zones['other'],torsoExposed=exposed['torso'],armExposed=exposed['arm'],
                             swordHits=len(sword_overlap),bladeHits=sum(i in blades for i,_ in sword_overlap),
                             bladeBody=sum(i in blades for i,_ in sword_tree.overlap(body_tree)),sha256=source)
                    rows.append(row)
            stats.extend(rows)
            peaks={}
            for k in ['torsoExposed','armExposed','shinHits','swordHits','bladeHits','bladeBody']:
                worst=max(rows,key=lambda r:r[k])
                if worst[k]:
                    peaks[k]=f"{worst[k]} {worst['action']}/{worst['frame']}"
            print(size,robe.name,len(rows),peaks,flush=True)
            with args.output.open('w',encoding='utf-8',newline='') as f:
                w=csv.DictWriter(f,fieldnames=stats[0].keys())
                w.writeheader()
                w.writerows(stats)


run()
