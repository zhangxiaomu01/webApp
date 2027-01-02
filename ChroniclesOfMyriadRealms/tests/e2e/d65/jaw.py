"""Orthographic jaw-line sampling, excludes hair, clothes and ears. Read-only Blender."""
import sys,bpy,json,argparse
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not a.output.exists()
m.load(a.source)
report={}
def sample(edges,q0,axis):
    a,b=edges[:,0],edges[:,1]
    ok=(a[:,axis]<=q0)!=(b[:,axis]<=q0)
    a,b=a[ok],b[ok]
    return a[:,1-axis]+(b[:,1-axis]-a[:,1-axis])*(q0-a[:,axis])/(b[:,axis]-a[:,axis])
def curve(points,edges,yaw,pitch,W):
    r,t=np.radians([yaw,pitch])
    right=np.array([np.cos(r),np.sin(r),0])
    down=np.array([np.sin(t)*np.sin(r),-np.sin(t)*np.cos(r),-np.cos(t)])
    P=(points-[0,-.055,3.085])@np.stack([right,down],axis=1)*(W/1.98)+W*.5
    lo,hi=P[edges].min(axis=(0,1)),P[edges].max(axis=(0,1))
    highest=hi[1]
    jaw=P[edges]
    jaw=jaw[(jaw[:,:,1].max(axis=1)>highest-125)]
    # Follow the bottom envelope in image columns, identify curvature away from the hidden sides.
    rowdata={}
    for offset in (2,5,10,15,20,25,30,40,50,60,70,80):
        xs=sample(jaw,highest-offset,1)
        rowdata[offset]=[round(float(xs.min()),1),round(float(xs.max()),1)]
    right_edge=sample(jaw,highest-80,1).max()
    left_edge=sample(jaw,highest-80,1).min()
    center=(hi[0]+lo[0])*.5
    x=np.arange(np.ceil(left_edge),np.floor(right_edge))
    y=np.array([sample(jaw,x0,0).max() for x0 in x])
    # One segment each side of a sampled pixel, 7 px per side at 600px, peak angle rounded.
    d=int(round(7*W/600))
    slopes=np.degrees(np.arctan((y[d:]-y[:-d])/d))
    turn=slopes[:-d]-slopes[d:]
    def entry(i):return [round(float(turn[i]),2),int(x[i+d]),round(float(y[i+d]),1)]
    roller=(x[d:-d]-center)/(hi[0]-lo[0])*2
    section={}
    for title,mask in {'chin':abs(roller)<=.35,'jaw':(abs(roller)>.35)&(abs(roller)<=.81),'outer':abs(roller)>.81}.items():
        if not mask.any(): continue
        ind=np.flatnonzero(mask)
        section[title]=[entry(ind[np.argmax(turn[mask])]),entry(ind[np.argmin(turn[mask])])]
    return dict(ybottom=round(float(highest),2),width10=round(float(np.ptp(sample(jaw,highest-10,1))),2),rowdata=rowdata,section=section)
for sex,limit in enumerate(m.COUNT):
    for i in range(limit+1):
        key=m.label(sex,i)
        dg=m.evaluate(**(m.FIXED|dict(Face=sex,D65Face=i)))
        obj=bpy.data.objects[m.NAMES[sex]].evaluated_get(dg)
        ids=set(m.components(obj.data)['head'])
        edges=np.array([tuple(e.vertices)for e in obj.data.edges if e.vertices[0] in ids])
        points=m.get_points(obj)
        report[key]={}
        for name,yaw,pitch,W in [('front',0,20,600),('angle',55,10,512),('side',89,0,512)]:
            report[key][name]=curve(points,edges,yaw,pitch,W)
        print(key,[(g,r['width10'],r['section']['jaw'][0])for g,r in report[key].items()])
a.output.write_text(json.dumps(dict(source=m.checksum(a.source),cases=report),separators=(',',':')),'utf8')

