"""Read the producer's capture pack; cross-check slot identity versus independent processes.
Verify world positions against the original R9 simulation; keep track of the bridge offset separately.
"""
from pathlib import Path
import json,hashlib,argparse
from PIL import Image
import numpy as np
p=argparse.ArgumentParser()
for x in ('album','scene','stock','out'):p.add_argument(x,type=Path)
p.add_argument('--build',type=Path)
a=p.parse_args()
assert not a.out.exists()
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
book=json.loads((a.album/'book.js').read_text('utf-8-sig').strip().removeprefix('const book=').rstrip(';'))
qa=read(a.scene/'audit1.json')
assert qa==read(a.scene/'audit2.json')
manifest=read(a.scene/'manifest.json')
assert manifest['assets\\HumanCrowd\\Human.glb'].lower()==book['model'].lower()
spots=dict(bridge=(62,49),wide=(64,49),clinic=(54,45),inn=(55,58),wharf=(82,46),evening=(63,49),lamp=(63,49))
assert book['world']==1701
res=dict(model=book['model'],people=len(book['people']),views=len(book['views']),residuals={},snapshots={})
if a.build:
    files=read(a.album/'sources.json')
    for rel,digest in files.items():
        path=(a.build/rel).resolve()
        assert path.is_relative_to(a.build.resolve())
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,rel
        if rel.replace('/','\\') in manifest:
            assert manifest[rel.replace('/','\\')].lower()==digest,rel
    res['verifiedCaptureSources']=files
citizens={}
digest=hashlib.sha256()
def image(key):
    path=a.album/'images'/(key+'.png')
    h=hashlib.sha256(path.read_bytes())
    digest.update(key.encode('ascii'))
    digest.update(h.digest())
    return Image.open(path)
for actor in book['people']:
    idx=actor['slot'];variant=actor['variant']
    assert (variant,idx)not in citizens
    row=qa[['original','alternate'][variant]][str(idx)]
    assert row==[actor['id'],actor['code']],(variant,idx,actor['code'],row)
    citizens[variant,idx]=actor
assert len(citizens)==128
for n in range(64):
    old,new=(citizens[j,n] for j in (0,1))
    for key in ('id','name','job','male','taste','age'):
        assert old[key]==new[key],(key,n)
for v in (0,1):
    for side in (0,1):
        seen={}
        pairs=[]
        margins=[]
        for idx in range(64):
            name=f'p{v}-{idx:02}-{side}'
            im=image(name)
            assert im.mode=='RGBA'
            box=im.getbbox()
            assert box
            margins.append([box[0],box[1],im.width-box[2],im.height-box[3]])
            item=hashlib.sha256(im.tobytes()).hexdigest()
            if item in seen:pairs.append([seen[item],idx])
            seen[item]=idx
        res['snapshots'][f'v{v}-side{side}']=dict(count=len(margins),unique=len(seen),matches=pairs,minMargins=np.min(margins,axis=0).tolist())
byview={}
points=0
for shot in book['views']:
    tag=shot['key'];seq=shot['variant']
    assert shot['seed']==1701+seq
    rows=read(a.stock/f"stock-{shot['minute']}.json")
    camera=spots[tag]
    bridge=[]
    max_y=max_x=0.
    for point in shot['points']:
        slot=point['slot'];original=rows['slots'][slot]
        assert original['person']==point['id'] and original['walking']==point['moving'],(tag,slot)
        x,y=original['x'],original['y'];zoom=shot['scale']
        px=(x-camera[0]*36-18)*zoom+720
        py=(y-camera[1]*36-18)*zoom+420
        max_x=max(max_x,abs(px-point['x']))
        diff=point['y']-py
        if abs(diff)>.002 and 61*36<x<72*36 and 49*36<y<53*36:
            bridge.append([slot,round(diff,3)])
        else:max_y=max(max_y,abs(diff))
        points+=1
    assert max_x<.002 and max_y<.002,(tag,max_x,max_y)
    pic=image(tag+'-'+str(seq))
    assert pic.size==(1440,840)
    if seq==0:
        byview[tag]=(shot['points'],np.asarray(pic.convert('RGB')))
    else:
        earlier,arr=byview[tag]
        assert earlier==shot['points'],tag
        delta=(np.abs(arr.astype('i2')-np.asarray(pic.convert('RGB')))>12).any(axis=2)
        assert delta.sum()>0,tag
        res['residuals'][tag]=dict(count=len(earlier),bridge=bridge,maxX=max_x,maxYOutsideBridge=max_y,
                pixelsAbove12=int(delta.sum()))
assert len(res['residuals'])==len(spots)
res.update(contacts=points,bundle=digest.hexdigest())
a.out.write_text(json.dumps(res,indent=1),'utf8')
print('verified',points,res['snapshots'])
print('bridge',[(k,v['bridge']) for k,v in res['residuals'].items() if v['bridge']])
