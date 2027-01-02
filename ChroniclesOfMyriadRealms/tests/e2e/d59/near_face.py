"""Replay the near-face part of Cut. Separate sword guard from blade and mask from face."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import bpy, sys, json
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
source,output=[Path(arg) for arg in sys.argv[sys.argv.index('--')+1:]]
assert not output.exists()
manifest=json.loads(source.read_text('utf8'))
trace=source.with_suffix('.jsonl')
assert sha256(trace.read_bytes()).hexdigest()==manifest['trace_sha256']
data=sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert data==manifest['source']
sword=q.meshes['Sword']
blade={p.index for p in sword.data.polygons
       if sword.data.materials[p.material_index].name in ('silver','edge','shade')}
assert blade
times=[12,13,14,15,16,23,24,25,26]
report={'source':data,'trace':manifest['trace_sha256'],'action':'Cut','frames':times,
        'cases':Counter(),'contacts':Counter(),'incidence':Counter(),'peak':{},
        'per_frame':defaultdict(Counter),'first':{},'same_pose':0}
with trace.open() as f:
    for line in f:
        r=json.loads(line)
        opts=r['options']
        if not opts['Sword']:continue
        seen=set()
        labels=['Portrait']
        if opts['Mask']:labels.append('Mask')
        if opts['Hat']:labels.append('Hat')
        report['cases'].update(labels)
        for t in times:
            graph=q.frame(t,'Cut',**opts if t==times[0] else {})
            assert sword.visible_get()
            active=BVHTree.FromObject(sword,graph)
            for name in labels:
                ob=q.meshes[name]
                assert ob.visible_get() and ob.matrix_world==sword.matrix_world
                hits=active.overlap(BVHTree.FromObject(ob,graph))
                metrics={'Sword'+name:len(hits),'Blade'+name:sum(i in blade for i,_ in hits)}
                if r['action']=='Cut' and r['t']==t and name!='Portrait':
                    report['same_pose']+=1
                    assert all(r['events']['strike'].get(k,0)==v for k,v in metrics.items())
                for k,v in metrics.items():
                    if v==0:continue
                    report['contacts'][k]+=1
                    report['per_frame'][k][t]+=1
                    seen.add(k)
                    if k not in report['first']:report['first'][k]=[r['seed'],t]
                    if k not in report['peak'] or v>report['peak'][k][0]:
                        report['peak'][k]=[v,r['seed'],t]
        report['incidence'].update(seen)
        if report['cases']['Portrait']%500==0:
            print(report['cases']['Portrait'],dict(report['incidence']),flush=True)
assert report['cases']['Portrait']==manifest['actual_sword']
output.write_text(json.dumps(report,indent=1),'utf8')
print(report['contacts'],report['peak'],report['same_pose'])
