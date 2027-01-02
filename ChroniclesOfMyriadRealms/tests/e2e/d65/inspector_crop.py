"""Check the R5 portrait bounds with D65 GLB meshes and actual 60Hz native frame keys.
One Blender background process in read-only CPU mode. No image output.
"""
import sys,math,argparse,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from pose_glb import Export,np,rotate,groups,ACTIONS

def main():
    p=argparse.ArgumentParser()
    p.add_argument('glb',type=Path)
    p.add_argument('result',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.result.exists()
    e=Export(a.glb)
    # Source subviewport is 1024 square, extent 192, 18.75 world pixels/unit.
    to_screen=np.array([[100.,0.,0.],[0.,-78.80108,61.56615]])
    head_id=e.jn.index('head')
    center=np.array([0.,.6,0.,1.])
    subsets={'H13':e.geom['HairH13'][0]}
    faces=[k for k in e.geom if k.startswith('Face')]
    assert len(faces)==15
    for group,items in [('new',[k for k in faces if len(k)>5]),('ref',[k for k in faces if len(k)==5])]:
        subsets[group]=np.concatenate([e.geom[k][0]for k in items])
    out={}
    coverage=0
    def record(key,values):
        if key not in out:
            out[key]={'count':0,'cross':[0]*len(values),'minima':[None]*len(values)}
        r=out[key]
        r['count']+=1
        for i,val in enumerate(values):
            if val<0:r['cross'][i]+=1
            if not r['minima'][i] or val<r['minima'][i][0]:
                r['minima'][i]=[round(float(val),5),clip,t,d]
    for clip in ACTIONS:
        for t in range(e.clips[clip]+1):
            e.solve(clip,t)
            for name,lift,turn,views in groups():
                if not lift:continue
                head=e.head(turn,lift)
                pivot=head@np.linalg.inv(e.inv[head_id])@center
                for d,yaw,pitch in views:
                    rot=rotate('Y',-45*d)
                    anchor=np.rint(512+to_screen@(rot@pivot)[:3])
                    x,y=anchor
                    record('source',[x-108,1024-x-108,y-94,1024-y-126])
                    projection=to_screen@(rot@head)[:3]
                    for key,verts in subsets.items():
                        pts=projection[:,:3]@verts.T+(512+projection[:,3]-anchor)[:,None]
                        left=-pts[0].min()
                        right=pts[0].max()
                        top=-pts[1].min()
                        bottom=pts[1].max()
                        record(key,[85-left,85-right,94-top,126-bottom,108-left,108-right])
                    coverage+=1
    assert coverage==477*8
    s={'sha256':e.digest,'directions':coverage,'sourceOrder':['left','right','top','bottom'],
       'meshOrder':['left85','right85','top94','bottom126','left108','right108'],
       'groups':out}
    print(out)
    a.result.write_text(json.dumps(s,indent=1),'utf8')

if __name__=='__main__':main()
