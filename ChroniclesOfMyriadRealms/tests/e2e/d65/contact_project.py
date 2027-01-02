"""Project the exported D65 meshes into the 480-square Godot contact crops, no rendering."""
from pathlib import Path
import json,sys,math,argparse
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from pose_glb import Export,rotate,np,tree,groups

def move(p,mat):return p@mat[:3,:3].T+mat[:3,3]
def xy(p,rot):
    world=move(p,rot)
    return np.stack([240+82.5*world[...,0],407.6-82.5*(.7880108*world[...,1]-.6156615*world[...,2])],axis=-1)
def view(d):return rotate('Y',-d*45)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('glb',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.output.exists()
    e=Export(a.glb)
    faces={k[4:] if len(k)>5 else k[4:]+'00':v[:1498] for k,(v,j,w,tris) in e.geom.items() if k.startswith('Face')}
    hair,_,_,tris=e.geom['HairH13']
    treeHair=tree(hair,tris)
    swordID=e.jn.index('Sword_R')
    rows={}
    for clip,frames in [('Cut',range(11,31)),('Sweep',range(41,48))]:
        for t in frames:
            e.solve(clip,t)
            blade=e.posed('Sword')
            grip=e.glob[swordID][:3,3]
            lens=np.linalg.norm(blade-grip,axis=-1)
            tip=blade[lens>lens.max()*.975]
            for group,lift,turn,views in groups():
                if not lift:continue
                head=e.head(turn,lift)
                inv=np.linalg.inv(head)
                check=move(tip,inv)
                for d,yaw,pitch in views:
                    rot=view(d)
                    ref=f'{clip.lower()}-{d}-{t}'
                    direction=inv[:3,:3]@rot[:3,:3].T@np.array([0,.6156615,.7880108])
                    hide=sum(treeHair.ray_cast(pt,direction)[0] is not None for pt in check)
                    pp=xy(tip.mean(axis=0),rot)
                    gg=xy(grip,rot)
                    r=rows[ref]=dict(tip=pp.round(3).tolist(),grip=gg.round(3).tolist(),tipCount=len(check),
                        tipHiddenByHair=hide,length=round(float(np.linalg.norm(pp-gg)),3),faces={})
                    for key,v in faces.items():
                        screen=xy(v,rot@head)
                        r['faces'][key]=np.r_[screen.min(axis=0),screen.max(axis=0)].round(3).tolist()
    assert len(rows)==216
    with a.output.open('x') as f:json.dump(dict(glb=e.digest,frames=rows),f)

if __name__=='__main__':main()
