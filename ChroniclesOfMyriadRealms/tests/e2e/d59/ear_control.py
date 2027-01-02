"""Compare the same seeds as near_face.py, with all manual edits removed."""
import sys,bpy,json,hashlib
from pathlib import Path
from collections import Counter
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
args=sys.argv[sys.argv.index('--')+1:]
trace,earzone,out,cams=map(Path,args[:4])
raised='--gaze' in args[4:]
ref=json.loads(earzone.read_text('utf8'))
assert hashlib.sha256(trace.read_bytes()).hexdigest()==ref['trace']
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==ref['source']
s,p=q.meshes['Sword'],q.meshes['Portrait']
blade={f.index for f in s.data.polygons if s.data.materials[f.material_index].name in ('silver','shade','edge')}
book=json.loads(bpy.data.texts['D59 · 人族清单.json'].as_string())
ops=bpy.ops.d59
rig=q.rig
def clear():
    assert ops.original(sex=0,robe=0)=={'FINISHED'}
    rig['PartLocks']=''
    rig['R9Gaze']=False
def seed(r):
    rig['LookSeed']=r['seed']
    assert ops.shuffle(next_seed=False)=={'FINISHED'}
    assert rig['Sword'] and rig['Scabbard']
    assert all(rig[k]==r['options'][k] for k in book['choices'] if k not in ('Trinket','Build'))
    return {k:rig[k] for k in r['options']}
def probe(frame,options):
    dg=q.frame(frame,'Cut',**options)
    assert s.visible_get() and p.visible_get()
    hits=BVHTree.FromObject(s,dg).overlap(BVHTree.FromObject(p,dg))
    return (len(hits),sum(i in blade for i,j in hits))
def register(group,r,frame,values):
    slot=report[group]
    slot['probes']+=1
    for k,n in zip(['sword','blade'],values):
        if n:
            slot[k]+=1
            item=slot['peak'].get(k)
            if item is None or n>item[0]:slot['peak'][k]=[n,r['seed'],frame]
def unit():
    return dict(probes=0,sword=0,blade=0,peak={})
report=dict(source=ref['source'],trace=ref['trace'],all_clear_gaze=raised,examples={},matched=unit(),all_clear=unit(),
            gaze_clear=unit(),manual=unit(),ear_reset=unit(),chin_reset=unit(),seeds=0)
rows=[]
choices=[]
with trace.open() as f:
    for line in f:
        r=json.loads(line)
        if r['options']['Sword']:rows.append(r)
for r in rows:
    if r['seed'] not in ref['positive_seeds']:continue
    clear()
    initial=seed(r)
    pressure=r['options']
    ear=('EarSize','EarHeight','EarFlare','Lobe')
    cheek=('CheekWidth','CheekFull','JawWidth','JawAngle','ChinLength','ChinRound','ChinDepth')
    configurations={'matched':initial|{'R9Gaze':pressure['R9Gaze']},'gaze_clear':initial|{'R9Gaze':True},
                    'manual':pressure,'ear_reset':pressure|{k:initial[k] for k in ear},
                    'chin_reset':pressure|{k:initial[k] for k in cheek}}
    for group,opts in configurations.items():
        for t in (14,15):
            values=probe(t,opts)
            register(group,r,t,values)
            if r['seed']==117246:
                report['examples'][group+str(t)]=values
                if t==14:
                    for yaw in (0,225,270,315):
                        pitch=38 if opts['R9Gaze'] else 13
                        h=opts['Height']*.01
                        choices.append([f'ear-{group}-{yaw}','Cut',t,yaw,pitch,opts,
                                        [0,0,2.93*h,2.15*h,362,362]])
assert report['manual']['blade']==ref['hits']
with cams.open('x',encoding='utf8') as f:json.dump(choices,f,separators=(',',':'))
print('cases',report,flush=True)
clear()
rig['R9Gaze']=raised
for r in rows:
    opts=seed(r)
    assert bool(opts['R9Gaze'])==raised
    assert all(abs(opts[k])<1e-5 for k in ('EarSize','EarFlare','CheekWidth','ChinDepth','JawWidth'))
    for t in (14,15,24,25):
        register('all_clear',r,t,probe(t,{}))
    report['seeds']+=1
    if report['seeds']%500==0:print(report['seeds'],report['all_clear'],flush=True)
with out.open('x',encoding='utf8') as f:json.dump(report,f,indent=1)
print('done',report['all_clear'])
