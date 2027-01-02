"""D65 Godot still-image audit from PM's isolated capture directory, no live game controls."""
from pathlib import Path
from PIL import Image
import argparse,hashlib,json,numpy as np,itertools

p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
assert not a.output.exists()
pm=a.folder
plates=pm/'plates'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def image(group,label):
    path=plates/group/(label+'.png')
    raw[path.relative_to(pm).as_posix()]=digest(path)
    with Image.open(path) as im:return np.asarray(im.convert('RGB'),dtype='i2')
def rect(d):
    y,x=np.nonzero(d)
    return [int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(y) else None
raw={}
record=dict(mesh=digest(pm/'Human.glb'),source=digest(pm/'Human-D65.blend'),views={},
            metrics=['pair','count>=16','count>=48','sum','peak'],linked=0)
record['roi']={'near':[78,58,128,94],'street':[46,51,66,64]}
record['outside_roi']={}
groups=['near','street','sunset','lamp','hall']+[f'idle{i}' for i in range(1,8)]
groups+=[f'walk{i}' for i in range(8)]+['run','cut','rise','thrust','sweep']
for group in groups:
    wh=(436,444) if group in groups[-4:] else (112,112) if group=='street' else (206,212)
    info={}
    for sex,n in [('F',7),('M',6)]:
        imgs={sex+f'{i:02}':image(group,sex+f'{i:02}') for i in range(n+1)}
        assert all(im.shape==(wh[1],wh[0],3) for im in imgs.values())
        if group in ['near','street']:
            for key,sample in imgs.items():
                town=image(group+'Town',key)
                dx,dy=(257,130) if group=='near' else (304,188)
                assert town.shape==(456,720,3)
                assert np.array_equal(sample,town[dy:dy+wh[1],dx:dx+wh[0]])
                record['linked']+=1
                if key in ('F03','M04'):
                    scene=image(group+'Full',key)
                    assert np.array_equal(town,scene[152:608,360:1080])
                    record['linked']+=1
        pairs=[]
        region=record['roi'].get(group)
        codes=list(imgs)[1:]
        all_delta=np.ptp(np.array([imgs[i] for i in codes]),axis=0).max(axis=-1)
        if region:
            x0,y0,x1,y1=region
            outside=all_delta.copy()
            outside[y0:y1,x0:x1]=0
            record['outside_roi'][group+sex]=dict(any=int((outside>0).sum()),over16=int((outside>=16).sum()))
        for x,y in itertools.combinations(codes,2):
            d=np.abs(imgs[x]-imgs[y]).max(axis=-1)
            if region:d=d[y0:y1,x0:x1]
            pairs.append([x+'-'+y,int((d>=16).sum()),int((d>=48).sum()),int(d.sum()),int(d.max())])
        pairs.sort(key=lambda row:(row[1],row[3]))
        info[sex]=dict(bounds=rect(all_delta),salient=rect(all_delta>=16),changed=int((all_delta>=16).sum()),
                       same=[x[0] for x in pairs if not x[3]],min_count=pairs[0][1],
                       median_count=float(np.median([row[1] for row in pairs])),max_count=pairs[-1][1],
                       pairs=pairs if group in ('near','street') else pairs[:3])
    record['views'][group]=info
    print(group,[(s,d['bounds'],d['pairs'][0][:3],len(d['same'])) for s,d in info.items()])
record['files']=len(raw)
record['all_files_sha256']=hashlib.sha256(json.dumps(raw,sort_keys=True).encode()).hexdigest()
a.output.write_text(json.dumps(record,indent=1),'utf8')
print(record['files'],record['linked'])
