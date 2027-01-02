"""Read lossless 480x480 in-engine crops, independently check changes and shot coverage."""
from pathlib import Path
from PIL import Image
from collections import Counter
import argparse,json,hashlib,numpy as np
p=argparse.ArgumentParser()
p.add_argument('captures',type=Path)
p.add_argument('projection',type=Path)
p.add_argument('report',type=Path)
a=p.parse_args()
assert not a.report.exists()
src=json.loads(a.projection.read_text())
expected={f'{c}-{d}-{i}'for c,t in [('cut',range(11,31)),('sweep',range(41,48))] for d in range(8)for i in t}
assert set(src['frames'])==expected
facekeys={f'{s}{i:02}'for s,n in [('F',8),('M',7)] for i in range(n)}
agg=hashlib.sha256()
threshold=16
margin=4 # 1.892px stroke + two pixels for sampling
records=[];peaks=[];out=[];sub=[]
for ref,shot in sorted(src['frames'].items()):
    frame=a.captures/ref
    assert {f.stem for f in frame.glob('*.png')}==facekeys,frame
    images={}
    for key in sorted(facekeys):
        file=frame/(key+'.png')
        with Image.open(file) as im:
            assert im.size==(480,480),file
            arr=np.asarray(im.convert('RGB'))
        images[key]=arr
        agg.update((ref+'/'+key).encode('ascii'))
        agg.update(arr.tobytes())
    for key,im in images.items():
        if key.endswith('00'):continue
        old=key[0]+'00'
        diff=np.abs(im.astype(np.int16)-images[old])
        changed=np.max(diff,axis=2)>=threshold
        y,x=np.nonzero(changed)
        bb=np.asarray([shot['faces'][key],shot['faces'][old]])
        lo=np.min(bb[:,:2],axis=0)
        hi=np.max(bb[:,2:],axis=0)
        under=(x+.5<lo[0]-margin)|(x+.5>hi[0]+margin)|(y+.5<lo[1]-margin)|(y+.5>hi[1]+margin)
        if under.any():
            out.append([ref,key,int(under.sum()),int(x[under][0]),int(y[under][0])])
        peaks.append([len(x),ref,key])
    tip=np.array(shot['tip'])
    if tip.min()<0 or tip.max()>479:sub.append(ref)
    if ref.startswith('cut-4-') and 20<=int(ref.split('-')[-1])<=26:
        pt=np.rint(tip).astype(int)
        row=images['M06'][pt[1]-2:pt[1]+3,pt[0]-2:pt[0]+3]
        records.append([ref,shot['length'],shot['tipCount'],shot['tipHiddenByHair'],round(float(np.max(row.mean(axis=-1))),1)])
summary=dict(GLB=src['glb'],RGBhash=agg.hexdigest(),poseDirections=len(expected),frames=len(facekeys)*len(expected),deltaThreshold=threshold,strokeAndSampleMargin=margin,comparisons=len(peaks),
    noPixelsOverThreshold=sum(not v[0] for v in peaks),noPixelsByDirection=Counter(v[1].split('-')[1]for v in peaks if not v[0]),
    maxChanges=sorted(peaks,reverse=True)[:12],outsideProjectedHead=len(out),firstExceptions=out[:12],
    northCut20to26_GripToTipPx_tipSamples_hiddenByHair_brightestNearby=records,tipBeyondCrop=sub)
a.report.write_text(json.dumps(summary,indent=1),'utf8')
print(summary)
