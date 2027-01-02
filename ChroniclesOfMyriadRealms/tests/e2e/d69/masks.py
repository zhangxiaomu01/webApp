"""Independently classify D67 rest triangles by actual source materials, check D69 bytes."""
from pathlib import Path
import argparse,hashlib,base64,json,sys,re,struct
from collections import Counter,defaultdict
import bpy,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'d67'))
import catalog as c
def label(mesh,part):
    if mesh.startswith('Hair') and part in ('dark','coal','hair','chestnut','glow','shine','braid'):return 2
    head=re.fullmatch('[FM][0-9]{2}L[1-4]',mesh)
    if head and part=='brow':return 4
    if head and part=='iris':return 3
    if head or mesh in ('Body','BodyFerry','RobeHerb','RobeFerry'):
        if part in ('skin','ear','ffd6ad','df8e76','f8b895','ffd4ad','ffdcb3','f5be99'):return 1
    return 0
def main():
    ap=argparse.ArgumentParser()
    for k in ('master','glb','mask','result'):ap.add_argument(k,type=Path)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.result.exists()
    digest=c.setup(2,a.master)
    raw=a.glb.read_bytes()
    ref=json.loads(a.mask.read_text('utf-8-sig'))
    sha=hashlib.sha256(raw).hexdigest()
    assert sha==ref['sha256'].lower()
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    entries={e['name']:doc['meshes'][e['mesh']]['primitives'][0] for e in doc['nodes']if 'mesh'in e}
    assert len(entries)==89 and set(entries)==set(ref['masks'])
    def values(aid):
        acc=doc['accessors'][aid]
        b=doc['bufferViews'][acc['bufferView']]
        dt={5126:np.float32,5123:np.uint16,5125:np.uint32}[acc['componentType']]
        n=acc['count']*{'VEC3':3,'VEC4':4,'SCALAR':1}[acc['type']]
        assert 'byteStride'not in b
        return np.frombuffer(raw,dt,n,size+28+b.get('byteOffset',0)+acc.get('byteOffset',0))
    labels=defaultdict(Counter)
    tris=0;count=Counter();partial={}
    errors=[]
    for name,prim in sorted(entries.items()):
        target=name
        flags={}
        m=re.fullmatch('([FM])(0[1-7])L([1-4])',name)
        if m:
            target='Face'+m[1]
            flags=dict(Face=int(m[1]=='M'),D65Face=int(m[2]),D61Look=int(m[3]))
        elif name.startswith('Hair'):
            i=int(name[4:])
            target=next(o.name for o in bpy.data.objects if o.get('HairID')==i)
            flags=dict(Hair=i)
        elif name in ('Body','BodyFerry'):
            flags=dict(Costume=9 if name=='BodyFerry'else 0)
            target='Body'
        elif name in c.robes:flags=dict(Costume=c.robes.index(name))
        dg=c.m.evaluate(HairTint=0,**flags)
        pts,f,mesh=c.obtain(target,dg)
        arr=values(prim['attributes']['POSITION']).reshape(-1,3)
        faces=values(prim['indices']).reshape(-1,3)
        assert np.array_equal(arr[faces],pts[:,[0,2,1]][f]*[1,1,-1]),name
        col=values(prim['attributes']['COLOR_0']).reshape(-1,4)
        assert col.dtype==np.uint16 and np.all(col[:,3]==65535)
        mask=np.frombuffer(base64.b64decode(ref['masks'][name],validate=True),np.uint8)
        assert mask.size==len(arr) and mask.max()<=4 and len(np.unique(faces))==len(arr)
        if name.startswith('Hair'):
            # Fused hair meshes have one material. Use the actual authoring
            # controller's response to two inputs as an independent reference.
            def palette(m):
                attr=m.color_attributes['Palette']
                rgb=np.empty((len(attr.data),4),np.float32)
                attr.data.foreach_get('color',rgb.ravel())
                if attr.domain=='POINT':return rgb[f]
                assert attr.domain=='CORNER'
                ix=np.empty(f.shape,np.int32)
                m.loop_triangles.foreach_get('loops',ix.ravel())
                return rgb[ix]
            original=palette(mesh)
            changed=np.zeros_like(f,dtype=bool)
            for tone in (1,4):
                posed=bpy.data.objects[target].evaluated_get(c.m.evaluate(HairTint=tone)).data
                changed|=np.any(palette(posed)!=original,axis=2)
            problem=changed!=(mask[faces]==2)
            if problem.any():errors.append([name,int(problem.sum()),int(changed.sum())])
            assert set(mask.tolist())<={0,2}
            labels['2']['HairTint']+=int(changed.all(axis=1).sum())
            labels['0']['hair decoration']+=int((~changed).all(axis=1).sum())
            tris+=len(f)
            counts=np.bincount(mask,minlength=5)
            count.update(dict(enumerate(map(int,counts))))
            partial[name]=list(map(int,counts))
            continue
        mat_ix=np.empty(len(f),np.int32)
        mesh.loop_triangles.foreach_get('material_index',mat_ix)
        lookup=np.array([label(name,k.name)for k in mesh.materials],np.uint8)
        reference=lookup[mat_ix]
        wrong=np.any(mask[faces]!=reference[:,None],axis=1)
        if wrong.any():
            errors.append([name,int(wrong.sum()),dict(Counter(mesh.materials[mat_ix[t]].name for t in np.nonzero(wrong)[0]))])
        for ix,material in enumerate(mesh.materials):
            occ=int(np.count_nonzero(mat_ix==ix))
            if occ:labels[str(int(lookup[ix]))][material.name]+=occ
        tris+=len(f)
        counts=np.bincount(mask,minlength=5)
        count.update(dict(enumerate(map(int,counts))))
        partial[name]=list(map(int,counts))
    result=dict(glb=sha,master=digest,masks=hashlib.sha256(a.mask.read_bytes()).hexdigest(),errors=errors,
        meshes=len(entries),triangles=tris,vertices=sum(count.values()),perClass=count,materials=labels,perMesh=partial)
    a.result.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
    print('triangles',tris,'vertices',sum(count.values()),count,'wrong',len(errors),errors[:4],flush=True)
    assert not errors
if __name__=='__main__':main()
