"""Resolve the two near-face blade-contact frames against the ear shape keys."""
import sys,bpy,json,hashlib
from pathlib import Path
from collections import Counter
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
trace,reference,output=map(Path,sys.argv[sys.argv.index('--')+1:])
prior=json.loads(reference.read_text('utf8'))
assert hashlib.sha256(trace.read_bytes()).hexdigest()==prior['trace']
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==prior['source']
s,p=q.meshes['Sword'],q.meshes['Portrait']
blade={f.index for f in s.data.polygons if s.data.materials[f.material_index].name in ('silver','shade','edge')}
key=p.data.shape_keys.key_blocks
base=key[0].data
ear={i for k in ('耳位','耳大小','外张','耳垂') for i,v in enumerate(key[k].data) if (v.co-base[i].co).length>1e-6}
assert ear and len(ear)<len(base)/3
frames=list(map(int,prior['per_frame']['BladePortrait']))
report=dict(source=prior['source'],trace=prior['trace'],frames=frames,probes=0,hits=0,ear_only=0,other=0,
            gaze=Counter(),ears=Counter(),sides=Counter(),ear_vertices=len(ear),face_vertices=len(base),
            peak={},supplied_pose=0,positive_seeds=[])
with trace.open() as f:
    for l in f:
        r=json.loads(l)
        opts=r['options']
        if not opts['Sword']:continue
        for t in frames:
            dg=q.frame(t,'Cut',**opts if t==frames[0] else {})
            assert s.matrix_world==p.matrix_world
            events=BVHTree.FromObject(s,dg).overlap(BVHTree.FromObject(p,dg))
            report['probes']+=1
            contacts=[j for i,j in events if i in blade]
            if not contacts:continue
            if r['action']=='Cut' and t==r['t']:report['supplied_pose']+=1
            report['positive_seeds'].append(r['seed'])
            report['hits']+=1
            verts={i for j in contacts for i in p.data.polygons[j].vertices}
            label='ear_only' if verts<=ear else 'other'
            report[label]+=1
            group=label+str(int(opts['R9Gaze']))
            if group not in report['peak'] or len(contacts)>report['peak'][group][0]:
                report['peak'][group]=[len(contacts),r['seed'],t]
            report['ears'][opts['Ears']]+=1
            report['gaze'][int(opts['R9Gaze'])]+=1
            report['sides']['negative_x' if all(base[i].co.x<0 for i in verts) else 'other']+=1
assert report['hits']==prior['contacts']['BladePortrait']
assert len(set(report['positive_seeds']))==prior['incidence']['BladePortrait']
with output.open('x',encoding='utf8') as f:json.dump(report,f,indent=1)
print(report)
