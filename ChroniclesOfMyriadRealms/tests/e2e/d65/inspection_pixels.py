"""Cross-match each captured portrait with all three rendered actors independently of Godot's world state.
No new rendering, no image modification. Read-only RGB measurements from the full original PNGs.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import json,hashlib,argparse
p=argparse.ArgumentParser()
p.add_argument('images',type=Path)
p.add_argument('result',type=Path)
a=p.parse_args()
assert not a.result.exists()
ids=('front','run','queue')
paths={k:a.images/f'inspect-{k}.png'for k in ids}
digests={k:hashlib.sha256(f.read_bytes()).hexdigest()for k,f in paths.items()}
rgb={k:np.array(Image.open(f).convert('RGB'),dtype=np.int16)for k,f in paths.items()}
assert all(im.shape==(840,1440,3)for im in rgb.values())
def patch(im):
    region=im[141:361,1195:1411]
    inside=np.any(region!=region[0,0],axis=2)
    clean=np.zeros_like(inside)
    clean[3:-3,3:-3]=np.all(np.lib.stride_tricks.sliding_window_view(inside,(7,7)),axis=(-2,-1))
    return region,clean
def nearest(r,s):
    # central scene quad = 192 * 4.4 display pixels for a 1024² subviewport.
    return np.floor((np.arange(r)+.5)/.825+s).astype(int)
def offsets(im,pixels,clr):
    xs,ys=pixels
    x0=np.arange(590,724)
    best=(1e8,0,0)
    for y0 in range(207,315):
        error=np.abs(im[y0+ys[None,:],x0[:,None]+xs[None,:]]-clr[None,:,:]).sum(axis=(1,2))
        i=np.argmin(error)
        if error[i]<best[0]:best=(int(error[i]),int(x0[i]),y0)
    return best[1:]
def match(im,region,valid):
    xx=nearest(177,0)
    yy=nearest(180,0)
    y,x=np.nonzero(valid[yy[:,None],xx[None,:]])
    sub=np.linspace(0,len(x)-1,320).astype(int)
    left,top=offsets(im,(x[sub],y[sub]),region[yy[y[sub]],xx[x[sub]]])
    # Refine each translated patch by up to 1.65 screen px, to 1/40 texture px.
    test=np.arange(-2,2+.01,.025)
    jx=np.floor((x[sub]+.5)[None,:]/.825+test[:,None]).astype(int)
    jy=np.floor((y[sub]+.5)[None,:]/.825+test[:,None]).astype(int)
    ref=im[top+y[sub],left+x[sub]]
    cost=np.empty((len(test),len(test)))
    for n,yp in enumerate(jy):
        cost[n]=np.abs(region[yp[None,:],jx]-ref[None,:,:]).sum(axis=(1,2))
    i,j=np.unravel_index(np.argmin(cost),cost.shape)
    xx=nearest(177,test[j])
    yy=nearest(180,test[i])
    y,x=np.nonzero(valid[yy[:,None],xx[None,:]])
    diff=np.abs(region[yy[y],xx[x]]-im[top+y,left+x])
    peak=diff.max(axis=1)
    return {'origin':[left,top],'phase':[round(float(test[j]),3),round(float(test[i]),3)],
        'samples':len(x),'exact':int((peak==0).sum()),'within8Fraction':round(float((peak<=8).mean()),5),
        'meanAbsoluteChannelDelta':round(float(diff.mean()),4)}
matrix={}
for portrait in ids:
    region,valid=patch(rgb[portrait])
    row=matrix[portrait]={}
    for actor in ids:
        row[actor]=match(rgb[actor],region,valid)
        print(portrait,actor,row[actor])
    assert min(row,key=lambda k:row[k]['meanAbsoluteChannelDelta'])==portrait
a.result.write_text(json.dumps({'sha256':digests,'portraitVsActor':matrix},indent=1),'utf8')
