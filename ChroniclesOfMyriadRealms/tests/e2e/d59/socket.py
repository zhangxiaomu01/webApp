"""Check whether each visible ornament is actually seated on hair, across poses."""
from pathlib import Path
from itertools import product
from collections import Counter
from hashlib import sha256
from mathutils.bvhtree import BVHTree
import json, sys, bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
out=Path(sys.argv[sys.argv.index('--')+1])
catalog=json.loads(bpy.data.texts['D59 · 人族清单.json'].as_string())
styles={o.get('HairID'):o for o in q.meshes.values() if o.get('HairID')}
parts=[o for o in q.meshes.values() if o.get('HairDetail')]
report=dict(sha256=sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),poses=0,totals=Counter(),
            disjoint=Counter(),gap={},examples=[],minimum_overlap={})
poses=[('Idle',0),('Walk',13),('Run',5),('Run',31),('Draw',9),('Cut',15),('Cut',25),
       ('Cut',28),('Cut',29),('Cut',30),('Rise',19),('Thrust',20),('Sweep',22),('Return',24)]
for h,sex,gaze in product(catalog['adapted'],range(2),range(2)):
    q.frame(0,'Idle',Face=sex,FaceType=1,Hair=h,Costume=5,Hairpin=2,Fringe=2,R9Gaze=bool(gaze),Sword=True,Scabbard=True)
    base=styles[h]
    visible={o['HairDetail']:o for o in parts if o.visible_get()}
    assert set(visible)=={'Fringe','Hairpin'} and base.visible_get()
    for a,t in poses:
        dg=q.frame(t,a)
        tree=BVHTree.FromObject(base,dg)
        report['poses']+=1
        for key,ob in visible.items():
            assert ob.matrix_world==base.matrix_world
            key=f'H{h:02}-{key}'
            report['totals'][key]+=1
            pairs=BVHTree.FromObject(ob,dg).overlap(tree)
            report['minimum_overlap'][key]=min(len(pairs),report['minimum_overlap'].get(key,len(pairs)))
            if not pairs:
                report['disjoint'][key]+=1
                nearest=min(tree.find_nearest(v)[3] for v in q.world(ob,dg))
                if key not in report['gap'] or report['gap'][key][0]<nearest:
                    report['gap'][key]=[round(nearest,6),sex,gaze,a,t]
                if len(report['examples'])<9:
                    report['examples'].append([key,sex,gaze,a,t,round(nearest,6)])
out.write_text(json.dumps(report,indent=1),'utf8')
print(report['poses'],report['minimum_overlap'], report['gap'])
