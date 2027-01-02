"""Fingerprint noncombat hair across two frozen files. Sweep angular transitions at four substeps."""
import argparse, hashlib, itertools, json, sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
p=argparse.ArgumentParser()
p.add_argument('output',type=Path)
p.add_argument('--compare',type=Path)
p.add_argument('--profiles',nargs='+',default=['standard','wide'])
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not args.output.exists()
profiles={'wide':(1,92,5,1),'standard':(0,100,2,0),'thin':(0,108,1,-1),'male':(1,100,2,0)}
shapes=['Shoulders','Chest','Waist','Hips','Arms','Legs']
hair={o.get('HairID'):o for o in q.meshes.values() if o.get('HairID')}
base=json.loads(args.compare.read_text('utf8')) if args.compare else None
stats={'source':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
       'reference':base['source'] if base else None,'profiles':args.profiles,
       'neutral':{},'combat':{},'neutral_samples':0,'combat_samples':0,'changed':[]}
sw=q.meshes['Sword']
sc=q.meshes['Scabbard']
qu=q.meshes['Quiver']
blade={f.index for f in sw.data.polygons if sw.data.materials[f.material_index].name in ('silver','shade','edge')}
arrow={f.index for f in qu.data.polygons if qu.data.materials[f.material_index].name in ('reed','tip','feather','fletch')}
assert blade and arrow
daily=['Fit','Idle','Walk','Run','Draw','Return']

def coords(ob,dg):
    obj=q.rig.evaluated_get(dg)
    inv=np.array((obj.matrix_world@obj.pose.bones['head'].matrix).inverted())
    v=q.world(ob,dg)
    return v,v@inv[:3,:3].T+inv[:3,3]

def collisions(ob,dg,weapons):
    tree=BVHTree.FromObject(ob,dg)
    out={}
    for prop in weapons:
        assert prop.visible_get() and prop.matrix_world==ob.matrix_world
        ov=tree.overlap(BVHTree.FromObject(prop,dg))
        if ov:
            out[prop.name]=len(ov)
            if prop==sw:out['Blade']=sum(j in blade for _,j in ov)
            if prop==qu:out['Arrow']=sum(j in arrow for _,j in ov)
    return out

for profile,h,gaze in itertools.product(args.profiles,(11,19,21),range(2)):
    sex,height,build,s=profiles[profile]
    ob=hair[h]
    packed=h!=21
    label=f'{profile}-H{h}-g{gaze}'
    q.frame(0,'Fit',Face=sex,FaceType=0,Costume=5,Height=height,Build=build,
            **{k:s for k in shapes},Hair=h,Trinket=0,Sword=not packed,
            Scabbard=not packed,Quiver=packed,R9Gaze=bool(gaze))
    assert ob.visible_get() and qu.visible_get()==packed and sw.visible_get()!=packed
    weapons=[qu] if packed else [sw,sc]
    for a in daily+list(q.ATTACK):
        q.frame(0,a)
        mode='neutral' if a in daily else 'combat'
        rate=1 if mode=='neutral' else 4
        key=label+'-'+a
        steps=q.CLIPS.get(a,0)*rate+1
        row={'steps':steps,'contacts':{}}
        digest=hashlib.sha256()
        distances=[]
        prev=None
        for i in range(steps):
            q.scene.frame_set(i//rate,subframe=(i%rate)/rate)
            dg=bpy.context.evaluated_depsgraph_get()
            v,local=coords(ob,dg)
            assert np.isfinite(v).all()
            digest.update(v.tobytes())
            if prev is not None:
                distances.append(float(np.linalg.norm(local-prev,axis=1).max()))
            prev=local
            for k,n in collisions(ob,dg,weapons).items():
                if n:
                    c=row['contacts'].setdefault(k,dict(n=0,peak=[0,0],first=i/rate))
                    c['n']+=1
                    if n>c['peak'][0]:c['peak']=[n,i/rate]
                    c['last']=i/rate
        row['hash']=digest.hexdigest()
        row['peak_motion']=[round(max(distances),7),(1+int(np.argmax(distances)))/rate] if distances else [0.,0.]
        stats[mode+'_samples']+=steps
        stats[mode][key]=row
        if base and row['hash']!=base[mode][key]['hash']:
            stats['changed'].append(key)
    print(label,stats['neutral_samples'],stats['combat_samples'],flush=True)
if base:
    for group in ('neutral','combat'):assert set(stats[group])==set(base[group])
args.output.write_text(json.dumps(stats,indent=1),'utf8')
print('Changed noncombat',sum(k in stats['neutral'] for k in stats['changed']))
print('Attack contacts',[(k,r['contacts']) for k,r in stats['combat'].items() if r['contacts']])
