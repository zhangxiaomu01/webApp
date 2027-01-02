"""Independent exported GLB check. Run in Blender with one CPU thread, no scene opened.
Re-evaluate joint channels and actual export triangles rather than Blender quads.
"""
import json,struct,argparse,sys,time,hashlib
from pathlib import Path
from mathutils import Matrix,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np
from collections import Counter
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from poses import groups,ACTIONS
def mat(m):return np.array(m,dtype='float64')
def rotate(axis,angle):return mat(Matrix.Rotation(np.radians(angle),4,axis))
class Export:
    def __init__(self,path):
        data=path.read_bytes()
        self.digest=hashlib.sha256(data).hexdigest()
        magic,ver,size,length,kind=struct.unpack_from('<4s4I',data)
        assert magic==b'glTF' and ver==2 and len(data)==size
        g=json.loads(data[20:20+length])
        self.nodes=g['nodes']
        self.names={n['name']:i for i,n in enumerate(self.nodes)}
        def arr(i):
            acc=g['accessors'][i]
            bv=g['bufferViews'][acc['bufferView']]
            assert 'byteStride' not in bv
            offset=28+length+bv.get('byteOffset',0)+acc.get('byteOffset',0)
            count=acc['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[acc['type']]
            dtype={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[acc['componentType']]
            return np.frombuffer(data,dtype=dtype,offset=offset,count=count).reshape(acc['count'],-1)
        self.anim={}
        self.clips={}
        for clip in g['animations']:
            if clip['name'] not in ACTIONS:continue
            tracks={}
            for channel in clip['channels']:
                sampler=clip['samplers'][channel['sampler']]
                trg=channel['target']
                t=arr(sampler['input']).ravel().astype('float64')*60
                assert np.max(abs(t-np.rint(t)))<.0001
                t=np.rint(t).astype(int)
                v=arr(sampler['output'])
                tracks[trg['node'],trg['path']]=(t,v,sampler.get('interpolation','LINEAR'))
            self.anim[clip['name']]=tracks
            self.clips[clip['name']]=max(int(t[-1]) for t,_,_ in tracks.values())
        assert sum(n+1 for n in self.clips.values())==477
        skin=g['skins'][0]
        self.joints=skin['joints']
        self.inv=arr(skin['inverseBindMatrices']).astype('float64').reshape(-1,4,4).transpose(0,2,1)
        self.jn=[self.nodes[i]['name']for i in self.joints]
        self.parent={k:i for i,b in enumerate(self.nodes) for k in b.get('children',[])}
        assert all(self.parent[i] in set(self.joints)|{self.names['Human']}for i in self.joints)
        self.geom={}
        for node in self.nodes:
            if 'mesh' not in node:continue
            key=node['name']
            p=g['meshes'][node['mesh']]['primitives'][0]
            attrs=p['attributes']
            v=arr(attrs['POSITION']).astype('float64')
            j=arr(attrs['JOINTS_0']).astype('int32')
            w=arr(attrs['WEIGHTS_0']).astype('float64')
            assert np.max(np.abs(w.sum(axis=1)-1))<1e-5
            tris=arr(p['indices']).reshape(-1,3).astype('int32')
            if key.startswith('Face') or key=='HairH13':
                assert np.all(j[w>0]==self.jn.index('head'))
            self.geom[key]=(v,j,w,tris)
        self.dock=None
        self.solve('Idle',0)
    def solve(self,clip,t):
        transform={}
        def get(i,k):
            keys,v,kind=self.anim[clip][i,k]
            z=int(np.searchsorted(keys,t,side='right'))-1
            assert z>=0
            x=v[z]
            if keys[z]!=t and z+1<len(keys) and kind=='LINEAR':
                w=float(t-keys[z])/(keys[z+1]-keys[z])
                if k=='rotation':
                    a=Quaternion(np.roll(x,1));b=Quaternion(np.roll(v[z+1],1))
                    return np.roll(np.array(a.slerp(b,w)),-1)
                x=x+w*(v[z+1]-x)
            return x
        def world(i):
            if i in transform:return transform[i]
            if i==self.names['Human']:return np.eye(4)
            p=get(i,'translation')
            q=Quaternion(np.roll(get(i,'rotation'),1)).normalized()
            scale=get(i,'scale')
            local=mat(q.to_matrix().to_4x4())
            local[:3,3]=p
            local[:3,:3]*=scale
            transform[i]=world(self.parent[i])@local
            return transform[i]
        glob=np.stack([world(i)for i in self.joints])
        self.glob=glob
        blade,sheath=(self.jn.index(k)for k in ('Sword_R','sheath'))
        if self.dock is None:self.dock=np.linalg.inv(glob[sheath])@glob[blade]
        if clip in ('Idle','Walk','Run') or clip=='Draw' and t<7 or clip=='Return' and t>=20:
            glob[blade]=glob[sheath]@self.dock
        self.skin=glob@self.inv
    def head(self,turn,lift):
        i=self.jn.index('head')
        original=self.glob[i].copy()
        if lift:original[:3,:3]=(rotate('Y',turn)@rotate('X',-13))[:3,:3]@original[:3,:3]
        return original@self.inv[i]
    def posed(self,key):
        v,j,w,_=self.geom[key]
        mats=(self.skin[j]*w[:,:,None,None]).sum(axis=1)
        return np.einsum('nij,nj->ni',mats[:,:3,:3],v)+mats[:,:3,3]
def tree(v,tris):return BVHTree.FromPolygons(v,tris.tolist(),all_triangles=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('file',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--sample',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.out.exists()
    st=time.monotonic();e=Export(a.file)
    anchors={}
    for k,(v,j,w,tri) in e.geom.items():
        if k.startswith('Face'):
            name=k[4:] if len(k)>5 else k[4:]+'00'
            skin=tri[:,0]<1498
            assert (tri[skin]<1498).all() and (tri[~skin]>=1498).all()
            # Slots 1498.. and second side are fixed in the D65 export. Identify
            # separate ears, female ornaments and remaining eyes, nose and lips.
            i=tri[:,0]
            second=2804 if name.startswith('F') else 2406
            ears=((i>=1498)&(i<1674))|((i>=second)&(i<second+176))
            jewels=(((i>=1674)&(i<2026))|((i>=2980)&(i<3332))) if name.startswith('F') else np.zeros(len(i),bool)
            features=~(skin|ears|jewels)
            assert np.min(np.abs(v[np.unique(tri[ears]),0]))>.29
            if jewels.any():assert np.min(np.abs(v[np.unique(tri[jewels]),0]))>.38
            anchors[name]={tag:tree(v,tri[mask])for tag,mask in (
                ('head',skin),('ears',ears),('jewelry',jewels),('features',features)) if mask.any()}
    assert len(anchors)==15
    hv,_,_,htri=e.geom['HairH13']
    hair=tree(hv,htri)
    garment=('RobeWhite','MaleBinding','Scabbard','Sword','Body')
    labels={}
    for key in garment:
        v,j,w,tris=e.geom[key]
        main=np.array(e.jn)[j[np.arange(len(j)),np.argmax(w,axis=1)]]
        rowlabels=[]
        for tri in tris:
            primary=Counter(main[tri]).most_common(1)[0][0]
            if key=='RobeWhite':label='sleeve' if primary.startswith(('upper','fore','sleeve','hand')) else 'collar'
            elif key=='Body':label='arm' if primary.endswith(('_L','_R'))else 'torso'
            else:label=key
            rowlabels.append(label)
        labels[key]=rowlabels
    print('read',e.clips,e.digest,flush=True)
    with a.out.open('x') as f:
        f.write(json.dumps(dict(glb=e.digest,clips=e.clips,sample=a.sample))+'\n')
        count=0
        for clip in ACTIONS:
            for t in range(e.clips[clip]+1):
                if a.sample and t not in (0,23,24,25,43,44,e.clips[clip]):continue
                pkey=(clip,t)
                e.solve(*pkey)
                posed={k:e.posed(k)for k in garment}
                for ident,lift,turn,views in groups():
                    inv=np.linalg.inv(e.head(turn,lift))
                    row={}
                    for key,points in posed.items():
                        local=points@inv[:3,:3].T+inv[:3,3]
                        obj=tree(local,e.geom[key][-1])
                        for face,subtrees in anchors.items():
                            if face.startswith('F') and key=='MaleBinding':continue
                            for code,bvh in subtrees.items():
                                hits=Counter(labels[key][b]for _,b in bvh.overlap(obj))
                                hits.pop('torso',None)
                                if hits:row.setdefault(face,{}).setdefault(code,{}).update(hits)
                        hits=Counter(labels[key][b]for _,b in hair.overlap(obj))
                        hits.pop('torso',None)
                        if hits:row.setdefault('hair',{}).update(hits)
                    f.write(json.dumps((clip,t,ident,row),separators=(',',':'))+'\n')
                count+=1
                if t%20==0 or t==e.clips[clip]:print(clip,t,count,round(time.monotonic()-st,2),flush=True)
if __name__=='__main__':main()
