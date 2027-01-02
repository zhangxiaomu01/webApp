"""Read-only D61 rig and panel comparison in a fresh Blender background process."""
from pathlib import Path
import argparse, collections, hashlib, itertools, json, runpy, sys
import bpy
import numpy as np

sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
root=here.parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--reference',type=Path,default=root/'assets/HumanWardrobe/Human.blend')
parser.add_argument('--model',type=Path,default=root/'assets/HumanWardrobe/Human-D61.blend')
parser.add_argument('--panel',type=Path,default=root/'docs/tech/d61/panel_d61.py')
parser.add_argument('--baseline',action='store_true',help='Only inspect the unchanged reference')
parser.add_argument('--output',type=Path)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
if args.output:
    assert args.output.resolve().is_relative_to(here) and not args.output.exists()

def sha(x):return hashlib.sha256(x).hexdigest()
def checksum(path):return sha(path.read_bytes())
def need(result,msg):
    if not result:raise AssertionError(msg)

def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    global rig,scene
    rig=bpy.data.objects['Human']
    scene=bpy.context.scene
    anim=rig.animation_data
    anim.action=bpy.data.actions['Idle']
    anim.action_slot=anim.action.slots[0]

def frame(**values):
    for k,v in values.items():rig[k]=type(rig[k])(v)
    rig.update_tag()
    scene.frame_set(0)
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()

def coords(obj):
    v=np.empty((len(obj.data.vertices),3),'f')
    obj.data.vertices.foreach_get('co',v.ravel())
    m=np.array(obj.matrix_world,'f')
    return v@m[:3,:3].T+m[:3,3]

def part(mesh):
    faces=mesh.polygons
    names=[m.name for m in mesh.materials]
    adj=[set() for v in mesh.vertices]
    mats=collections.defaultdict(set)
    for edge in mesh.edges:
        i,j=edge.vertices
        adj[i].add(j)
        adj[j].add(i)
    for f in faces:mats[names[f.material_index]].update(f.vertices)
    groups={}
    for name,ids in mats.items():
        left=set(ids)
        current=[]
        while left:
            linked={left.pop()}
            queue=list(linked)
            while queue:
                more=left.intersection(adj[queue.pop()])
                left-=more
                linked|=more
                queue.extend(more)
            current.append(sorted(linked))
        groups[name]=sorted(current,key=lambda x:(len(x),x[0]))
    return groups

def topology(mesh):
    h=hashlib.sha256()
    for f in mesh.polygons:
        h.update(mesh.materials[f.material_index].name.encode())
        h.update(np.asarray(tuple(f.vertices),'i').tobytes())
    return h.hexdigest()

def head(dg,sex):
    name=('FaceF','FaceM')[sex]
    obj=bpy.data.objects[name].evaluated_get(dg)
    palette=obj.data.attributes['Palette']
    colors=np.empty((len(palette.data),4),'f')
    palette.data.foreach_get('color',colors.ravel())
    return dict(xyz=coords(obj),topology=topology(obj.data),groups=part(obj.data),colors=sha(colors.tobytes()))

def wardrobe(dg):
    return {ob.name:sha(coords(ob.evaluated_get(dg)).tobytes()) for ob in bpy.data.objects
            if ob.type=='MESH' and ob.visible_get()}

def metric(delta):
    return round(float(np.linalg.norm(delta,axis=-1).max()),9)

def show(which,sex):
    chosen=('FaceF','FaceM')[sex]
    for k in ('FaceF','FaceM','Portrait'):
        ob=bpy.data.objects[k]
        need(ob.visible_get()==(not ob.hide_render)==(k==chosen),f'{which}: face visibility {k}')
    need(rig['Face']==sex and rig['FaceType']==0,f'{which}: wrong sex or face type')

def ids(groups,key):
    return sorted(set(itertools.chain.from_iterable(groups.get(key,[]))))

def tag(points):
    return sha(np.round(points,6).tobytes())[:16]

def eye_measurements(x,groups):
    d={}
    for k in ('iris','ink','cream','lash','brow'):
        for comp in groups.get(k,[]):
            label=k+str(len(comp))
            p=x[comp]
            d.setdefault(label,[]).append([round(float(z),6) for z in np.ptp(p,axis=0)])
    return d

def originals():
    load(args.reference)
    faces=[]
    bodies={}
    for sex in (0,1):
        for robe in (0,1,2):
            dg=frame(Face=sex,FaceType=0,Costume=robe,Height=100,Build=2,Hair=(1,7)[sex],
                     Trinket=(1,0,2)[robe] if sex else 1,Sword=True,Scabbard=True,R9Gaze=False)
            show('reference',sex)
            bodies[sex,robe]=wardrobe(dg)
            if not robe:
                f=head(dg,sex)
                faces.append(f)
                info=dict(vertices=len(f['xyz']),topology=f['topology'],palette=f['colors'],
                    components={k:list(map(len,v)) for k,v in f['groups'].items()},
                    dimensions=eye_measurements(f['xyz'],f['groups']))
                report['reference_faces'].append(info)
                print('components',sex,info['components'])
    return faces,bodies

def choose(prop,value):
    need(ops.choose(prop=prop,value=value)=={'FINISHED'},f'choose {prop} {value}')
    need(rig[prop]==value and rig['FaceType']==0,f'choose value {prop} {value}')

def op_original(sex,robe):
    need(ops.original(sex=sex,robe=robe)=={'FINISHED'},'original')
    need(rig['D61Look']==0 and rig['FaceType']==0,'full restore')

def variants(sex,ref):
    op_original(sex,0)
    rows={}
    old=ref['xyz']
    group=ref['groups']
    lid_size=(114,146)[sex]
    lids=[p for p in group['lash'] if len(p)==lid_size]
    need(len(lids)==2,'two upper lids')
    brows=ids(group,'brow')
    lids=sorted(itertools.chain.from_iterable(lids))
    rest=sorted(set(range(len(old)))-set(lids)-set(brows))
    eyes=sorted(set().union(*(ids(group,k) for k in ('lash','ink','iris','cream')))-set(lids))
    non_eye=sorted(set(rest)-set(eyes))
    poses={}
    for look in [0,4,2,1,3,1,3,0]:
        choose('D61Look',look)
        dg=frame()
        show(look,sex)
        v=head(dg,sex)
        need(v['topology']==ref['topology'] and v['groups']==group,'face topology or materials changed')
        need(v['colors']==ref['colors'],'default palette changed')
        x=v['xyz']
        need(np.isfinite(x).all(),'non-finite')
        if look in poses:need(np.array_equal(x,poses[look]),'unstable repeat')
        poses[look]=x
        rows[look]=dict(non_eye_max=metric(x[non_eye]-old[non_eye]),eye=tag(x[eyes]),
                        brow=tag(x[brows]),lid=tag(x[lids]),vs_old=metric(x-old))
    for look,x in poses.items():
        need(rows[look]['non_eye_max']<=1e-6,'outside eye change')
        if look==0:need(np.array_equal(x,old),'original changed')
        else:
            need(np.array_equal(x[rest],poses[1][rest]),'new presets changed something outside brow/lid')
            need(metric(x[eyes]-old[eyes])>1e-5,'identical old eyes')
            need(all(metric(x[k]-old[k])>1e-5 for k in [lids,brows]),'missing new brow/upper lid')
    for key in ['lid','brow']:
        need(len({rows[k][key] for k in range(1,5)})==4,'repeated '+key)
    return dict(states=rows,non_eye_count=len(non_eye),eye_count=len(eyes),
                lid_count=len(lids),brow_count=len(brows),new_dimensions=eye_measurements(poses[1],group))

def panel():
    global ops
    runpy.run_path(str(args.panel),run_name='__main__')
    ops=bpy.ops.d59
    need(not any(hasattr(bpy.types,k) for k in ('D59_PT_trials','D59_OT_trial','D59_PT_face')),'legacy UI')
    op_original(0,0)
    rig['PartLocks']=''
    for key in ('FaceType','Eyes','Brows','Nose','Mouth','Ears','D61Look'):
        n=5 if key=='D61Look' else 2
        before=rig[key]
        need(ops.choose(prop=key,value=n)=={'CANCELLED'} and before==rig[key],'blocked choice '+key)
    for look in (3,0,1,4,2):
        choose('D61Look',look)
        for sex in (1,0,1):
            choose('Face',sex)
            frame()
            show(look,sex)
            need(rig['D61Look']==look,'sex reset expression')
    choose('Hair',13)
    choose('Costume',8)
    choose('D61Look',0)
    need(rig['Costume']==8 and rig['Hair']==13 and rig['Face']==1,'eye reset changed outfit')
    dims=['Face','D61Look']
    snapshots={}
    result=[]
    for flags in ((),('Face',),('D61Look',),tuple(dims),()):
        for k in dims:
            if (k in flags)!=(k in rig['PartLocks'].split()):
                need(ops.lock(prop=k)=={'FINISHED'},'lock')
        need(set(rig['PartLocks'].split())==set(flags),'wrong lock set')
        choose('Face',1)
        choose('D61Look',3)
        states=set()
        for seed in (*range(1,25),24,3,1):
            rig['LookSeed']=seed
            need(ops.shuffle(next_seed=False)=={'FINISHED'},'shuffle')
            frame()
            sex,look=rig['Face'],rig['D61Look']
            show('shuffle',sex)
            need(1<=look<=4,'unexpected random expression')
            states.add((sex,look))
            for k,v in zip(dims,(sex,look)):
                if k in flags:need(v==dict(Face=1,D61Look=3)[k],'lost lock')
                else:need(snapshots.setdefault((seed,k),v)==v,'seed drift')
        for i,k in enumerate(dims):
            expected=1 if k in flags else (2,4)[i]
            need(len({p[i] for p in states})==expected,'insufficient variation '+k)
        result.append(dict(locks=flags,states=sorted(states)))
    choose('D61Look',0)
    ops.lock(prop='D61Look')
    for seed in [1,3,9]:
        rig['LookSeed']=seed
        need(ops.shuffle(next_seed=False)=={'FINISHED'} and rig['D61Look']==0,'locked original')
    ops.lock(prop='D61Look')
    return dict(shuffle_cases=len(result)*27+3,sets=result,blocked_selectors=7,sex_switches=15)

def evaluate():
    refs,bodies=originals()
    if args.baseline:return
    load(args.model)
    report['candidate']=checksum(args.model)
    report['panel']=checksum(args.panel)
    report['shared']=checksum(root/'assets/HumanWardrobe/appearance/panel.py')
    need('D61Look' in rig and rig['FaceType']==0,'candidate controls')
    report['controls']=panel()
    restored=[]
    for sex,robe in bodies:
        choose('D61Look',4)
        op_original(sex,robe)
        dg=frame(R9Gaze=False)
        show('restore',sex)
        a,b=bodies[sex,robe],wardrobe(dg)
        need(a==b,f'base geometry differs {sex} {robe} '+str([k for k in set(a)|set(b) if a.get(k)!=b.get(k)]))
        restored.append([sex,robe,len(a)])
    report['restored']=restored
    report['variants']=[variants(i,r) for i,r in enumerate(refs)]

report=dict(reference=checksum(args.reference),reference_faces=[],version=bpy.app.version_string)
try:
    evaluate()
    report['result']='reference only' if args.baseline else 'passed'
except Exception as error:
    report['result']='failure'
    report['error']=repr(error)
    raise
finally:
    if args.output:args.output.write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
    print('D61',report['result'])
