"""Rank likely look-alike haircuts. Orthographic eye rays, no window and no rendering.
Compare first-hit visibility against F01L1, W01 and Body. Do not count materials or tints.
"""
import argparse,sys,json,itertools,time
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from inspect_asset import Crowd,tree,rotate
def surface(e,key):return tree(e.only(key),e.geom[key][3])
def profile(e,d,scale):
    toward=e.angle(d)
    pos=e.skin[e.jn.index('head')]@np.linalg.inv(e.inv[e.jn.index('head')])
    center=pos[:3,3]
    rot=rotate('Y',45*d)[:3,:3]
    x=rot[:,0]
    y=rot@np.array([0.,.7880108,-.6156615])
    u=np.arange(-1.17,1.17,1/scale)
    v=np.arange(-1.9,1.31,1/scale)
    grid=center+x*u[:,None,None]+y*v[None,:,None]+toward*8
    o=[Vector(pt)for pt in grid.reshape(-1,3)]
    ray=Vector(-toward)
    def distance(name):
        obj=surface(e,name)
        return np.fromiter((obj.ray_cast(p,ray)[3] or 100 for p in o),float,len(o))
    figure=np.min(np.stack([distance(k)for k in ('F01L1','RobeWhite','Body')]),axis=0)
    silhouettes=[]
    for h in range(1,21):
        front=distance('Hair%02d'%h)<figure
        silhouettes.append(front)
    arr=np.array(silhouettes)
    pair={}
    for i,j in itertools.combinations(range(20),2):
        delta=int(np.count_nonzero(arr[i]^arr[j]))
        allpixels=int(np.count_nonzero(arr[i]|arr[j]))
        pair['H%02d-H%02d'%(i+1,j+1)]=(delta,round(delta/allpixels,5))
    return pair
def main():
    p=argparse.ArgumentParser()
    p.add_argument('glb',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.out.exists()
    e=Crowd(a.glb)
    report={'glb':e.digest,'combinations':190,'views':{}}
    e.solve('Idle',0)
    for zoom in (.92,2.2,3.8):
        candidates={}
        for d in (0,1,2,4,6,7):
            data=profile(e,d,zoom*18.75)
            for k,v in data.items():candidates.setdefault(k,[]).append(v)
        avg={key:round(float(np.mean([b for a,b in pairs])),5)for key,pairs in candidates.items()}
        front={k:v[0][0] for k,v in candidates.items()}
        weak=sorted(avg,key=avg.get)[:12]
        near=sorted(front,key=front.get)[:12]
        r=dict(pairsWithEqualFront=sum(v==0 for v in front.values()),pairsEqualEveryView=sum(v==0 for v in avg.values()),
               leastDifferent={k:avg[k]for k in weak},closestFrontPixels={k:front[k]for k in near},
               examples={k:candidates[k]for k in sorted(set(weak+near))})
        report['views'][zoom]=r
        print(zoom,list(r['leastDifferent'].items())[:4],list(r['closestFrontPixels'].items())[:4],r['pairsWithEqualFront'],flush=True)
    a.out.write_text(json.dumps(report,indent=1),'utf8')
if __name__=='__main__':main()
