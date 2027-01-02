"""Audit D67 GLB versus D65 and compute frontal visibility with the imported bind matrices.
Run in a single background Blender process. The geometry check is not a rendered screen test.
"""
from pathlib import Path
import argparse,json,math,sys,itertools
from collections import Counter,defaultdict
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'d65'))
from pose_glb import Export,rotate,tree,ACTIONS
from mathutils import Vector
def about(matrix,p):
    out=matrix.copy()
    out[:3,3]=p-out[:3,:3]@p
    return out
class Crowd(Export):
    def angle(self,d):
        heading=-math.radians(45*d)
        side=math.sin(heading)
        turn=-side*(10+12*side*side)
        head,hair=(self.jn.index(k) for k in ('head','hair'))
        global_pose=self.glob.copy()
        for idx,offset in ((head,rotate('Y',turn)@rotate('X',-13)),(hair,rotate('X',11.44))):
            pivot=global_pose[idx,:3,3]
            rel=about(offset,pivot)
            target=self.joints[idx]
            for i,j in enumerate(self.joints):
                while j!=target and j in self.parent:
                    j=self.parent[j]
                if j==target:global_pose[i]=rel@global_pose[i]
        self.skin=global_pose@self.inv
        return rotate('Y',d*45)[:3,:3]@np.array([0.,.6156615,.7880108])
    def only(self,key):
        v,_,_,f=self.geom[key]
        if key[0] in 'FM':
            mat=self.skin[self.jn.index('head')]
            return v@mat[:3,:3].T+mat[:3,3]
        return self.posed(key)
def audit(e,source):
    required={k[:-2] for k in source.files if k.endswith('_v')}
    extras=set(e.geom)-required
    assert not (required-set(e.geom)) and extras<=set(['BodyFerry'])
    assert len(e.joints)==74 and set(e.clips)==set(ACTIONS)
    same=[];drift={};sizes={}
    for key,(v,j,w,f) in sorted(e.geom.items()):
        assert np.all(np.isfinite(v)) and np.all(np.isfinite(w)) and f.max()<len(v)
        if key[0] in 'FM' and key!='MaleBinding':
            assert np.all(j[w>0]==e.jn.index('head'))
        sizes[key]=[len(v),len(f)]
        if key not in required:continue
        p0=source[key+'_v'][:,[0,2,1]]
        p0[:,2]*=-1
        p0=p0[source[key+'_f']]
        p1=v[f]
        if np.array_equal(p0,p1):same.append(key)
        elif p0.shape==p1.shape:
            delta=np.linalg.norm(p0-p1,axis=-1)
            drift[key]=dict(changedCorners=int((delta>0).sum()),max=float(delta.max()))
        else:drift[key]=['triangles',len(p0),len(p1)]
    return dict(same=same,drift=drift,extra=sorted(extras),sizes=sizes)
def visibility(e,data,d):
    ray=e.angle(d)
    vec=Vector(ray)
    hair={k:tree(e.only(k),e.geom[k][3])for k in e.geom if k.startswith('Hair')}
    traces={}
    for sex in 'FM':
        for look in range(1,5):
            key=sex+'01L'+str(look)
            f=e.only(key)
            shell=e.geom[key][3]
            ids=data[sex+'_head']
            face=tree(f,shell[np.isin(shell[:,0],ids)])
            for name in ['iris','brow','lash']:
                for sign in [-1,1]:
                    parts=data[sex+'_'+name]
                    origins=f[parts[(e.geom[key][0][parts,0]*sign)>0]]+ray*2e-5
                    ix=np.linspace(0,len(origins)-1,min(96,len(origins)),dtype=int)
                    points=[Vector(origins[i]) for i in ix if face.ray_cast(Vector(origins[i]),vec)[0] is None]
                    if not points:continue
                    for k,bvh in hair.items():
                        blocked=sum(bvh.ray_cast(p,vec)[0] is not None for p in points)
                        if blocked:
                            tag=key+'/'+name+('/L'if sign==1 else '/R')
                            traces.setdefault(k,{})[tag]=round(blocked/len(points),4)
    return traces
def garment(e):
    jaw={};sleeves={};fronts={}
    for direction in [0,1,2,3,4,5,6,7]:
        e.angle(direction)
        faces={k:tree(e.only(k),e.geom[k][3][e.geom[k][3][:,0]<1498])for k in e.geom if k.endswith('L1')}
        hairs={k:tree(e.only(k),e.geom[k][3])for k in e.geom if k.startswith('Hair')}
        for robe in [k for k in e.geom if k.startswith('Robe') or k=='MaleBinding']:
            coat=tree(e.posed(robe),e.geom[robe][3])
            for k,face in faces.items():
                if k.startswith('F') and robe=='MaleBinding':continue
                n=len(face.overlap(coat))
                if n:jaw.setdefault(robe,{}).setdefault(k,{})[direction]=n
            for k,hair in hairs.items():
                n=len(hair.overlap(coat))
                if n:fronts.setdefault(robe,{}).setdefault(k,{})[direction]=n
    return jaw,fronts
def main():
    ap=argparse.ArgumentParser()
    for k in ('glb','source','result'):ap.add_argument(k,type=Path)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.result.exists()
    e=Crowd(a.glb)
    src=np.load(a.source)
    analysis=audit(e,src)
    print('master',len(analysis['same']),'drift',list(analysis['drift']),'add',analysis['extra'],flush=True)
    e.solve('Idle',0)
    result=dict(glb=e.digest,parts=analysis,clips=e.clips)
    result['hairAgainstFeatures']={d:visibility(e,src,d)for d in (0,1,7)}
    for d,items in result['hairAgainstFeatures'].items():
        for cat in ('iris','brow','lash'):
            cases=[(n,k,o)for k,z in items.items()for o,n in z.items()if '/'+cat+'/'in o]
            print(d,cat,len(cases),max(cases)if cases else None,flush=True)
    jaw,fronts=garment(e)
    print('jaw',str(jaw)[:400])
    result['jaw']=jaw;result['hairOutfit']=fronts
    a.result.write_text(json.dumps(result,indent=1),'utf8')
if __name__=='__main__':main()
