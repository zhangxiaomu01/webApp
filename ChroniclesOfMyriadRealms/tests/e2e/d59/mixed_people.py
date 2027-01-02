"""Seeded Blender workflows, deliberately adding asymmetric slider extremes and accessories.
Run with the matching panel already registered, on a disposable .blend file.
The raw trace stays in the local test output directory.
"""
import bpy, sys, numpy as np, json, random, argparse, csv, hashlib, time, math
from pathlib import Path
from itertools import product
from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()

parser=argparse.ArgumentParser()
parser.add_argument('output',type=Path)
parser.add_argument('--first',type=int,default=110001)
parser.add_argument('--count',type=int,default=10000)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
assert 0 < args.first and args.first+args.count<=1000000
trace=args.output.with_suffix('.jsonl')
assert not trace.exists() and not args.output.exists()
start=time.monotonic()
book=json.loads(bpy.data.texts['D59 · 人族清单.json'].as_string())
ops=bpy.ops.d59
assert ops.original(sex=0,robe=0)=={'FINISHED'}
q.rig['PartLocks']=''
parts={ob.get('HairID'):name for name,ob in q.meshes.items() if ob.get('HairID')}
detail={name:ob['HairDetail'] for name,ob in q.meshes.items() if ob.get('HairDetail')}
base=list(book['choices'])
face=q.meshes['Portrait'].data
pigment=face.attributes['D59Pigment']
iris=sorted({(i if pigment.domain=='POINT' else face.loops[i].vertex_index)
             for i,item in enumerate(pigment.data) if item.value==3})
body=q.meshes['Body']
tags=[body.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in body.data.vertices]
digits=('hand_','thumb','index','middle','ring','little')
hands={p.index for p in body.data.polygons if tags[p.vertices[0]].startswith(digits)}
arms={p.index for p in body.data.polygons if tags[p.vertices[0]].startswith(('fore_','upper_'))}
vertices=np.array([i for i,part in enumerate(tags) if part.startswith((*digits,'fore_'))])
def materials(obj,labels):
    mesh=q.meshes[obj].data
    return {p.index for p in mesh.polygons if mesh.materials[p.material_index].name in labels}

blade=materials('Sword',('silver','edge','shade'))
arrow=materials('Quiver',('reed','tip','fletch','feather'))
assert blade and arrow and iris and hands and arms and len(vertices)==1986
actions={'Cut':[13,14,15,16,19,24,25,26,29,30,32,46,49],
         'Rise':[12,18,19,24,37,39,48,52],'Thrust':[5,19,20,26,27,28,31,55],
         'Sweep':[7,14,16,17,18,19,20,21,22,24,26,37,38,39]}
run_frames=[0,1,2,5,7,12,16,18,20,26,28,29,30,31,32,33,34,35]
local=['Shoulders','Chest','Waist','Hips','Arms','Legs']
face_axes=['FaceLength','BrowWidth','CheekWidth','CheekFull','JawWidth','JawAngle',
           'ChinLength','ChinRound','ChinDepth','EyeSpacing','EyeHeight','EyeLength','EyeOpen',
           'EyeTilt','LowerLid','IrisSize','BrowHeight','BrowWeight','BrowArch','BrowSpacing',
           'Bridge','NoseWing','NoseTip','MouthWidth','LipWeight','MouthCorner','MouthHeight',
           'EarSize','EarHeight','EarFlare','Lobe']
extras=['Mask','Hood','Hat','Bag','Sword','Scabbard','Quiver']
report={'source':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'first':args.first,
        'requested':args.count,'count':0,'states':0,'hand_vertices':len(vertices),'choice_keys':base,
        'local':local,'face_axes':face_axes,'run':run_frames,'attack':actions,'failures':[],
        'bins':defaultdict(Counter),'hits':Counter(),'affected_people':Counter(),'peaks':{},'worst_iris':None,
        'minimum_iris':10**6,'max_hand_shift':0.,'blocked_quiver':0,'actual_quiver':0,'actual_sword':0,
        'actual_pin':0,'actual_fringe':0,'hat_override':0}
unique=set()
unique_native=set()
cross=set()


def normal_keys():
    return {k:q.rig[k] for k in base}

def expected(opts):
    h=8 if opts['Hat'] else opts['Hair']
    active={'Body','Portrait',parts[h],q.CLOTHES[opts['Costume']]}
    active.update(k for k in extras if opts[k])
    if opts['Sword'] or opts['Scabbard']:active.discard('Quiver')
    if opts['Face']==1 and opts['Costume']<=2:active.add('MaleBinding')
    if opts['Trinket']:active.add(['','Pendant','Sachet'][opts['Trinket']])
    if h in book['adapted']:
        if opts['Fringe']==2:active.add(next(n for n,k in detail.items() if k=='Fringe'))
        pin={16:9,18:13}.get(h,h)
        if opts['Hairpin']==2:active.add(next(n for n,k in detail.items() if k=='Hairpin' and f'H{pin:02}' in n))
    return active

def setup(seed):
    rng=random.Random('D59mix1/'+str(seed))
    q.rig['LookSeed']=seed
    assert ops.shuffle(next_seed=False)=={'FINISHED'}
    native=normal_keys()
    assert native['FaceType'] and native['Hair']
    unique_native.add(tuple(native.values()))
    custom={k:rng.choice([-1.,1.,round(rng.uniform(-1,1),3)]) for k in local+face_axes}
    custom.update(Height=rng.choice([92.,108.,float(rng.randint(93,107))]),Build=rng.randint(1,5),
                  Fringe=rng.randrange(3),Hairpin=rng.randrange(3),BrowLink=bool(rng.getrandbits(1)),
                  R9Gaze=bool(rng.getrandbits(1)),HairTint=rng.randrange(6),BrowTint=rng.randrange(6),
                  SkinTint=rng.randrange(5),IrisTint=rng.randrange(5),Trinket=rng.randrange(3))
    custom.update({k:bool(rng.getrandbits(1)) for k in ('Mask','Bag','Hood')})
    custom['Hat']=rng.randrange(4)==0
    sw,sc,qu=rng.choice([(0,0,1),(0,0,1),(0,0,0),(1,1,0),(1,1,0),(1,1,1),(1,0,1),(0,1,1)])
    custom.update(Sword=bool(sw),Scabbard=bool(sc),Quiver=bool(qu))
    opts=native|custom
    unique.add(tuple(opts.values()))
    for k in ('Face','FaceType','Costume','Hair','Height','Build','R9Gaze','Fringe','Hairpin',*extras):
        report['bins'][k][int(opts[k])]+=1
    report['bins']['BodySigns'][''.join('+' if opts[k]>0 else '-' for k in local)]+=1
    report['bins']['BodyGear'][f'{sw}{sc}{qu}']+=1
    report['blocked_quiver']+=int(qu and (sw or sc))
    active=expected(opts)
    report['actual_quiver']+=int('Quiver' in active)
    report['actual_sword']+=int('Sword' in active)
    report['actual_pin']+=int(any(n in active and k=='Hairpin' for n,k in detail.items()))
    report['actual_fringe']+=int(any(n in active and k=='Fringe' for n,k in detail.items()))
    report['hat_override']+=int(opts['Hat'])
    clip=rng.choice(list(actions))
    run=rng.choice(run_frames)
    t=rng.choice(actions[clip])
    report['bins']['action'][clip]+=1
    destination=(opts['Costume']+rng.randint(1,9))%10
    cross.add((opts['Costume'],destination))
    return dict(seed=seed,options=opts,run=run,action=clip,t=t,alt=destination,events={})

def check_visible(record,dg,opts,phase,a,t):
    seen={k for k,v in q.meshes.items() if v.visible_get()}
    rendered={k for k,v in q.meshes.items() if not v.hide_render}
    target=expected(opts)
    report['states']+=1
    if target!=seen or target!=rendered:
        fail(record,phase,'visibility',dict(view=sorted(target^seen),render=sorted(target^rendered)))
    if q.scene.frame_current!=t or q.rig.animation_data.action.name!=a:
        fail(record,phase,'clip reset')
    drift=[k for k,v in opts.items() if abs(q.rig[k]-v)>1e-5]
    if drift:fail(record,phase,'property change',drift)
    return seen

def fail(record,phase,msg,extra=''):
    record.setdefault('errors',[]).append([phase,msg,extra])
    if len(report['failures'])<20:
        report['failures'].append([record['seed'],phase,msg,extra])

def overlaps(record,phase,seen,dg):
    trees={}
    hits={}
    hair=parts[8 if 'Hat' in seen else q.rig['Hair']]
    def tree(k):
        if k not in trees:
            obj=q.meshes[k]
            assert obj.matrix_world==body.matrix_world
            trees[k]=BVHTree.FromObject(obj,dg)
        return trees[k]
    def contact(i,j,fi=None,fj=None):
        if i not in seen or j not in seen:return 0
        return sum(1 for u,v in tree(i).overlap(tree(j)) if (fi is None or u in fi) and (fj is None or v in fj))
    if phase=='idle':
        ray=Vector((0,-1,0)) if not q.rig['R9Gaze'] else Vector((0,-math.cos(math.radians(38)),math.sin(math.radians(38))))
        face=tree('Portrait')
        samples=q.meshes['Portrait'].evaluated_get(dg).data.vertices
        blockers=[tree(k) for k in seen if k in ('Mask','Hat',hair) or k in detail]
        available=[0,0]
        visible=[0,0]
        for index in iris:
            v=samples[index].co
            startpoint=v+ray*.00015
            if face.ray_cast(startpoint,ray,1.8)[0] is not None:continue
            side=int(v.x>0)
            available[side]+=1
            if not any(obj.ray_cast(startpoint,ray,1.8)[0] is not None for obj in blockers):visible[side]+=1
        record['iris']=[available,visible]
        if min(available)==0:hits['iris_missing']=1
        if min(visible)==0:hits['iris_obscured']=1
        if sum(available)>sum(visible):hits['iris_partial']=sum(available)-sum(visible)
        if min(visible)<report['minimum_iris']:
            report['minimum_iris']=min(visible)
            report['worst_iris']=record['seed']
    if phase!='idle':
        for k in ('Bag','Quiver','Scabbard'):
            if k in seen:
                hits[k+'Hand']=contact(k,'Body',fj=hands)
                hits[k+'Arm']=contact(k,'Body',fj=arms)
        if 'Sword' in seen:
            hits['BladeBody']=contact('Sword','Body',blade)
            hits['BladeHair']=contact('Sword',hair,blade)
            for k in ('Mask','Hat','Bag'):
                hits['Sword'+k]=contact('Sword',k)
                if hits['Sword'+k]:hits['Blade'+k]=contact('Sword',k,blade)
        if 'Quiver' in seen:
            hits['ArrowHair']=contact('Quiver',hair,arrow)
            hits['QuiverHair']=contact('Quiver',hair)
        for name in seen.intersection(detail):
            key=detail[name]
            for gear in ('Sword','Quiver','Scabbard'):
                hits[key+gear]=contact(name,gear)
    record['events'][phase]={k:v for k,v in hits.items() if v}
    for k,v in hits.items():
        if not v:continue
        label=phase+'-'+k
        report['hits'][label]+=1
        if label not in report['peaks'] or v>report['peaks'][label][0]:
            report['peaks'][label]=[v,record['seed']]

def digest(seen,dg):
    hash_=hashlib.sha256()
    for name in sorted(seen):
        v=q.world(q.meshes[name],dg)
        assert np.isfinite(v).all() and len(v)>0
        hash_.update(name.encode('utf8'))
        hash_.update(v.tobytes())
    return hash_.hexdigest()

def evaluate(record):
    opts=record['options']
    a,t=record['action'],record['t']
    for phase,clip,frame in [('run','Run',record['run']),('idle','Idle',0),('strike',a,t)]:
        dg=q.frame(frame,clip,**(opts if phase=='run' else {}))
        seen=check_visible(record,dg,opts,phase,clip,frame)
        overlaps(record,phase,seen,dg)
    before=q.world(body,dg)[vertices]
    reference=digest(seen,dg)
    for phase,n in [('swap',record['alt']),('back',opts['Costume'])]:
        assert ops.choose(prop='Costume',value=n)=={'FINISHED'}
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        seen=check_visible(record,dg,opts|{'Costume':n},phase,a,t)
        move=float(np.linalg.norm(before-q.world(body,dg)[vertices],axis=1).max())
        report['max_hand_shift']=max(report['max_hand_shift'],move)
        if move>1e-5:fail(record,phase,'hand displacement',move)
    if digest(seen,dg)!=reference:fail(record,'back','mesh changed')
    for k in {k for row in record['events'].values() for k in row}:report['affected_people'][k]+=1
    if record.get('errors'):report['error_seeds']+=1

report['error_seeds']=0
with trace.open('x',encoding='utf8') as f:
    for seed in range(args.first,args.first+args.count):
        row=setup(seed)
        try:evaluate(row)
        except Exception as exc:
            row['exception']=str(exc)
            f.write(json.dumps(row)+'\n')
            print('FATAL',seed,exc,flush=True)
            raise
        report['count']+=1
        f.write(json.dumps(row,separators=(',',':'))+'\n')
        if report['count']%100==0:
            f.flush()
            print('seed',seed,'errors',report['error_seeds'],'seconds',round(time.monotonic()-start,2),
                  'min iris',report['minimum_iris'],flush=True)
report['distinct_native']=len(unique_native)
report['distinct_configured']=len(unique)
report['robe_transitions']=len(cross)
report['trace_sha256']=hashlib.sha256(trace.read_bytes()).hexdigest()
report['seconds']=round(time.monotonic()-start,2)
args.output.write_text(json.dumps(report,indent=1),'utf8')
print('people',report['count'],'states',report['states'],'hits',report['affected_people'],
      'errors',report['error_seeds'],report['failures'][:3],flush=True)
