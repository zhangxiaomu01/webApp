"""Summarise blade_view.py and emit paired camera settings for views.py."""
from pathlib import Path
import argparse,itertools,csv,hashlib,json
from collections import Counter,defaultdict
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('output',type=Path)
p.add_argument('cameras',type=Path)
a=p.parse_args()
with a.source.open('r',encoding='utf8') as f:
    rows=[{k:v if k in ('size','action','strip') else int(v) for k,v in r.items()} for r in csv.DictReader(f)]
def grouping(r):
    return f"H{r['hair']:02d}-{r['action']}"
def pose(r):
    return (r['hair'],r['size'],r['gaze'],r['action'],r['frame'])
assert len(rows)%8==0
cases=defaultdict(set)
for r in rows:
    cases[pose(r)].add(r['yaw'])
assert len(cases)*8==len(rows) and all(views==set(range(0,360,45)) for views in cases.values())
n,={r['substeps'] for r in rows}
def stats(rows):
    samples=len({pose(r) for r in rows})
    gaps=[r for r in rows if r['gap']]
    return dict(samples=samples,views=len(rows),exposed=sum(r['pre']>0 for r in rows),
                partly_hidden=sum(r['hidden']>0 for r in rows),hidden_entirely=sum(0<r['pre']==r['hidden'] for r in rows),
                internal_break=len(gaps),worst_break_px=max(r['gap'] for r in rows)/n,
                max_blocked_section_px=max(r['complete'] for r in rows)/n,
                frames=sorted({r['frame'] for r in rows}),groups=sorted({r['gaze'] for r in rows}))
groups={k:stats(list(v)) for k,v in itertools.groupby(sorted(rows,key=grouping),grouping)}
groups_gaze={k:stats([r for r in rows if r['gaze']==k]) for k in [0,1]}
suites={k:stats([r for r in rows if r['action']==k]) for k in sorted({r['action'] for r in rows})}
report=dict(csv_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),
            pitch=38,close_ppu=18.75*2.45,street_ppu=18.75*.87,samples_per_close_pixel=n,
            combined=stats(rows),gaze=groups_gaze,actions=suites,groups=groups,gaps=[r for r in rows if r['gap']])
with a.output.open('x',encoding='utf8') as f:json.dump(report,f,indent=1)
print(report['combined'],report['gaze'])
cams=[]
keys=set()
def review(hair,action,t,size,gaze,yaw,detail=False):
    sex,height,build,level={'standard':(0,100,2,0),'male':(1,100,2,0),'wide':(1,92,5,1),'thin':(0,108,1,-1)}[size]
    cfg=dict(Face=sex,Height=height,Build=build,Hair=hair,FaceType=0,Costume=5,
             Trinket=0,Mask=False,Hat=False,Hood=False,Bag=False,Quiver=False,
             Sword=True,Scabbard=True,R9Gaze=bool(gaze),Fringe=0,Hairpin=0,
             **{k:level for k in ['Shoulders','Chest','Waist','Hips','Arms','Legs']})
    for label,w,z,scale in [('street',96,2.25,96/(18.75*.87)),('close',272,2.25,272/(18.75*2.45)),
                           *([('detail',420,3.03 if action=='Cut' else 2.25,2.18)] if detail else [])]:
        for variant in ['full','bare']:
            name=f'h{hair:02}-{action}{t}-{size}-g{gaze}-y{yaw}-{label}-{variant}'
            if name in keys:continue
            keys.add(name)
            cams.append([name,action,t,yaw,38,cfg if variant=='full' else cfg|{'Hair':0},
                         [0,0,z*height*.01,scale,w,w]])
for k in groups:
    group=[r for r in rows if grouping(r)==k]
    top=max(group,key=lambda r:(r['gap'],r['complete'],r['hidden']))
    review(top['hair'],top['action'],top['frame'],top['size'],top['gaze'],top['yaw'])
    if top['action']=='Cut':
        review(top['hair'],'Cut',26,'standard',1,135)
for r in report['gaps']:
    review(r['hair'],r['action'],r['frame'],r['size'],r['gaze'],r['yaw'],True)
for hair in [4,9,13]:
    for gaze in [0,1]:
        for t in [25,26,27]:
            review(hair,'Cut',t,'thin',gaze,135,True)
for hair,t in [(5,24),(11,25)]:
    review(hair,'Cut',t,'standard',1,135,True)
for h,act,t,y in [(2,'Idle',26,180),(2,'Walk',10,180),(2,'Draw',2,180),(2,'Return',28,180),(11,'Walk',47,180)]:
    review(h,act,t,'wide',0,y,True)
for y in range(0,360,45):review(9,'Cut',26,'thin',1,y)
with a.cameras.open('x',encoding='utf8') as f:json.dump(cams,f,separators=(',',':'))
print('render selections',len(cams))
