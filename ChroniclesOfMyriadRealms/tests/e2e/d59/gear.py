"""Geometric screen for D59. Actual visible meshes only. Confirm candidates separately."""
import sys
import json
import csv
import time
import argparse
import hashlib
from pathlib import Path
from itertools import product
from collections import Counter
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from math import sin,cos,radians
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
parser=argparse.ArgumentParser()
parser.add_argument('output',type=Path)
parser.add_argument('--suite',choices=['combat','hair','faces','cross','mixed','long','details','expanded','risk40'],required=True)
parser.add_argument('--limit',type=int,default=None)
parser.add_argument('--profiles',default='standard,male,thin,wide')
parser.add_argument('--stride',type=int,default=1)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
hair={v.get('HairID'):k for k,v in q.meshes.items() if v.get('HairID')}
blades={p.index for p in q.meshes['Sword'].data.polygons if
        q.meshes['Sword'].data.materials[p.material_index].name in ('silver','edge','shade')}
arrows={p.index for p in q.meshes['Quiver'].data.polygons if
        q.meshes['Quiver'].data.materials[p.material_index].name in ('reed','tip','fletch','feather')}
assert blades and arrows and len(hair)==24
body=q.meshes['Body']
parts=[body.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in body.data.vertices]
fingers=('hand_','thumb','index','middle','ring','little')
hands={p.index for p in body.data.polygons if parts[p.vertices[0]].startswith(fingers)}
arms={p.index for p in body.data.polygons if parts[p.vertices[0]].startswith(('upper_','fore_'))}
assert hands and arms
poses=[(k,i) for k,n in q.CLIPS.items() for i in range(0,n+1,args.stride)]
critical=[('Idle',0),('Walk',13),('Run',7),('Run',26),('Draw',10),('Draw',15),
          ('Cut',13),('Cut',19),('Cut',27),('Rise',37),('Rise',48),('Thrust',5),
          ('Thrust',27),('Sweep',26),('Sweep',39),('Return',10)]
risk40=critical+[(k,i) for k,values in (
    ('Walk',[10,42]),('Run',[5,31,33,35]),('Draw',[8]),
    ('Cut',[14,15,16,17,24,25,26,29,30]),('Rise',[19,39]),('Thrust',[20]),
    ('Sweep',[18,19,21,22]),('Return',[24])) for i in values]
assert len(set(risk40))==len(risk40)==40
iris={}
for name in ['Portrait','FaceF','FaceM']:
    m=q.meshes[name].data
    pigment=m.attributes['D59Pigment']
    iris[name]=list(sorted({(i if pigment.domain=='POINT' else m.loops[i].vertex_index)
                       for i,s in enumerate(pigment.data) if s.value==3}))
    assert iris[name]
sizes=dict(standard=(0,100,2,0),male=(1,100,2,0),short=(0,92,4,0),
           tall=(1,108,1,0),wide=(1,92,5,1),thin=(0,108,1,-1))
cosmetics=['CheekFull','CheekWidth','JawWidth','JawAngle','ChinLength','ChinDepth','ChinRound']
sliders=['Shoulders','Chest','Waist','Hips','Arms','Legs']


def cases():
    if args.suite=='faces':
        for mode,sex,face,level,gaze in product(['mask','hat','both'],range(2),range(7),[-1,0,1],[0,1]):
            yield (mode,'male' if sex else 'standard',5,8,face,level,gaze,[('Idle',0)])
    elif args.suite=='combat':
        for size,c,gaze in product(sizes,[8],[0,1]):
            yield ('combat',size,c,8,0,0,gaze,poses)
    elif args.suite=='hair':
        for size,mode,h in product(['standard','male'],['pack','loose'],range(25)):
            yield (mode,size,6,h,0,0,0,critical)
    elif args.suite=='mixed':
        for i,(size,c) in enumerate(product(sizes,range(1,11))):
            h=[1,2,3,6,8,19,20,11,5,24][(i+i//10)%10]
            for mode in ['pack','loose']:
                yield (mode,size,c,h,0,0,0,[*critical,('Walk',10),('Walk',42)])
    elif args.suite=='long':
        for h,mode in product(range(1,25),['sword','quiver']):
            yield (mode,'standard',6,h,0,0,0,poses)
    elif args.suite in ('expanded','details','risk40'):
        profiles=args.profiles.split(',') if args.suite!='risk40' else ['standard','male']
        styles=json.loads(bpy.data.texts['D59 · 人族清单.json'].as_string())['adapted'] if args.suite=='details' else range(1,25)
        robes=range(1,11) if args.suite=='risk40' else [6]
        gaze_levels=[0] if args.suite=='risk40' else [0,1]
        frames=risk40 if args.suite=='risk40' else poses
        for size,h,c,gaze,mode in product(profiles,styles,robes,gaze_levels,['sword','quiver']):
            yield (mode,size,c,h,0,0,gaze,frames)
    elif args.suite=='cross':
        for size,h,c in product(['standard','male'],range(1,25),range(1,11)):
            for mode in ['sword','quiver']:
                yield (mode,size,c,h,0,0,0,critical)


def config(mode,size,c,h,f,level,gaze):
    sx,ht,build,factor=sizes[size]
    pack=mode in ('pack','quiver')
    extra=mode in ('pack','loose','combat')
    return dict(Face=sx,Height=ht,Build=build,Costume=c-1,FaceType=f,Hair=h,Trinket=0,
                Mask=extra or mode in ('mask','both'),Hat=mode in ('combat','hat','both'),
                Bag=extra,Hood=extra,Quiver=pack,Sword=not pack,Scabbard=not pack,R9Gaze=bool(gaze),
                **{k:level for k in cosmetics},**{k:factor for k in sliders})


def eyes(row,dg,tree,name,gaze,active):
    angle=radians(38 if gaze else 0)
    look=Vector((0,-cos(angle),sin(angle)))
    covered=Counter()
    mesh=q.meshes[name].evaluated_get(dg).data
    for idx in iris[name]:
        pt=mesh.vertices[idx].co
        ray=pt+look*.00015
        if tree[name].ray_cast(ray,look,2)[0] is not None:continue
        suffix='L' if pt.x>0 else 'R'
        covered['base'+suffix]+=1
        hit=False
        for item in ('Mask','Hat'):
            if item in active and tree[item].ray_cast(ray,look,2)[0] is not None:
                covered[item+suffix]+=1
                hit=True
        if not hit:covered['eye'+suffix]+=1
    for tag in ['base','Mask','Hat','eye']:
        for side in 'LR':row[tag+side]=covered[tag+side]


def inspect(mode,size,c,h,f,level,gaze,a,t):
    settings=config(mode,size,c,h,f,level,gaze)
    if args.suite=='details':settings.update(Fringe=2,Hairpin=2)
    dg=q.frame(t,a,**settings)
    vis={k for k,v in q.meshes.items() if v.visible_get()}
    expected=8 if settings['Hat'] and h else h
    assert [i for i,n in hair.items() if n in vis]==([expected] if expected else [])
    for key in ('Mask','Hat','Bag','Hood','Quiver','Sword','Scabbard'):
        assert settings[key]==(key in vis)
    face='Portrait' if f else 'FaceM' if settings['Face'] else 'FaceF'
    selected=dict(Body='Body',Robe=q.CLOTHES[c-1],Face=face,Hair=hair.get(expected))
    active=['Mask','Hat','Bag','Hood','Quiver','Sword','Scabbard']
    if args.suite=='combat':
        selected.pop('Robe')
    if args.suite=='faces':
        selected={'Face':face}
    else:
        selected.pop('Face')
    selected.update({k:k for k in active if k in vis and
                    (args.suite!='faces' or k in ('Mask','Hat'))})
    if args.suite=='details':
        selected.update({q.meshes[k].get('HairDetail'):k for k in vis if q.meshes[k].get('HairDetail')})
        assert 'Fringe' in selected and 'Hairpin' in selected
    base=q.meshes['Body'].evaluated_get(dg).matrix_world
    tree={}
    for key,name in selected.items():
        if not name:continue
        obj=q.meshes[name]
        assert name in vis and obj.evaluated_get(dg).matrix_world==base,(name,key)
        tree[key]=BVHTree.FromObject(obj,dg)
    row=dict(mode=mode,size=size,robe=c,hair=h,face=f,level=level,gaze=gaze,action=a,frame=t,
             brim=round(q.meshes['Hat'].data.shape_keys.key_blocks[1].value,5))
    if args.suite=='faces':eyes(row,dg,tree|{face:tree['Face']},face,gaze,vis)
    first=['Hat','Mask','Hood','Bag','Quiver','Hair']
    for i,k in enumerate(first):
        for j in ['Body','Face','Sword','Scabbard','Robe',*first[i+1:]]:
            ov=tree[k].overlap(tree[j]) if k in tree and j in tree else []
            row[k+j]=len(ov)
            if j=='Body':
                row[k+'Hand']=sum(b in hands for _,b in ov)
                row[k+'Arm']=sum(b in arms for _,b in ov)
            if j=='Sword':row[k+'Blade']=sum(b in blades for _,b in ov)
    if args.suite=='details':
        for k,j in product(['Fringe','Hairpin'],['Sword','Quiver','Scabbard','Robe','Body']):
            contact=tree[k].overlap(tree[j]) if j in tree else []
            row[k+j]=len(contact)
            if j=='Sword':row[k+'Blade']=sum(i in blades for _,i in contact)
            if j=='Body':
                row[k+'Arm']=sum(i in arms for _,i in contact)
                row[k+'Hand']=sum(i in hands for _,i in contact)
    if args.suite in ('cross','long','expanded','details','risk40'):
        for key in ['Scabbard','Sword']:
            contact=tree[key].overlap(tree['Body']) if key in tree else []
            row[key+'Hand']=sum(i in hands for _,i in contact)
            row[key+'Arm']=sum(i in arms for _,i in contact)
            if key=='Sword':
                row['BladeHand']=sum(i in hands and j in blades for j,i in contact)
                row['BladeArm']=sum(i in arms and j in blades for j,i in contact)
    if args.suite in ('long','expanded','details','risk40'):
        row['ArrowHair']=sum(idx in arrows for idx,_ in tree['Quiver'].overlap(tree['Hair'])) if 'Quiver' in tree else 0
    return row


begin=time.monotonic()
n=0
with args.output.open('x',encoding='utf8',newline='') as handle:
    for case in cases():
        for action,t in case[-1]:
            row=inspect(*case[:-1],action,t)
            if n==0:
                writer=csv.DictWriter(handle,fieldnames=row.keys())
                writer.writeheader()
            writer.writerow(row)
            n+=1
            if n%512==0:
                handle.flush()
                print(n,round(time.monotonic()-begin,2),flush=True)
            if args.limit and n>=args.limit:break
        if args.limit and n>=args.limit:break
summary=dict(suite=args.suite,source=source,rows=n,seconds=round(time.monotonic()-begin,2),
             sha256=hashlib.sha256(args.output.read_bytes()).hexdigest(),sizes=sizes,
             axes=sliders,cosmetics=cosmetics,critical=risk40 if args.suite=='risk40' else critical)
args.output.with_suffix('.json').write_text(json.dumps(summary,indent=2),'utf8')
print(source,args.suite,n,summary['seconds'],flush=True)
