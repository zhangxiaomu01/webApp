"""D67 preflight. Evaluate D59/D61/D65 files read-only without posed deformation."""
import argparse,hashlib,itertools,json,sys
from pathlib import Path
from collections import Counter
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'d65'))
import model as m
source=m.ROOT/'assets/HumanWardrobe'
files=['Human.blend','Human-D61.blend','Human-D65.blend']
robes=['Robe'+s for s in 'White Jade Plum Wind Night Pine Herb Rain Guard Ferry'.split()]
keys=m.FIXED|dict(Hair=1,Fringe=0,Hairpin=0)
def setup(i,file=None):
    if file is None:file=source/files[i]
    m.load(file)
    for obj in bpy.data.objects:
        if obj.type=='MESH':
            for mod in obj.modifiers:
                if mod.type=='ARMATURE':mod.show_viewport=False
    m.evaluate(**(keys if i else {k:v for k,v in keys.items() if k!='D61Look'}))
    return m.checksum(file)
def bvh(v,f):return BVHTree.FromPolygons(v,f.tolist(),all_triangles=True)
def obtain(name,g):
    o=bpy.data.objects[name].evaluated_get(g)
    mesh=o.data
    p=m.get_points(o)
    f=np.empty((len(mesh.loop_triangles),3),'i')
    mesh.loop_triangles.foreach_get('vertices',f.ravel())
    assert np.isfinite(p).all() and len(f)
    return p,f,mesh
def outfit(output,store,saved,variant=False):
    for i in range(1,21):
        g=m.evaluate(Hair=i,Costume=0,Face=0)
        ids=[o.name for o in bpy.data.objects if o.type=='MESH' and o.get('HairID')==i and o.visible_get()]
        assert len(ids)==1
        key='Hair%02d'%i
        v,f,_=obtain(ids[0],g)
        store[key]=(v,f)
        output[key]=dict(name=ids[0],vertices=len(v),triangles=len(f),signature=m.signature(v),topology=m.signature(f),
            bounds=np.round(np.ptp(v,axis=0),5).tolist())
    for i,name in enumerate(robes):
        g=m.evaluate(Hair=1,Costume=i,Face=1)
        obj=bpy.data.objects[name]
        assert obj.visible_get() and bpy.data.objects['MaleBinding'].visible_get()==(i<=2)
        v,f,_=obtain(name,g)
        store[name]=(v,f)
        output[name]=dict(vertices=len(v),triangles=len(f),signature=m.signature(v),topology=m.signature(f))
    g=m.evaluate(Hair=1,Costume=0,Face=1,Sword=True,Scabbard=True)
    for name in ('Body','MaleBinding','Pendant','Sachet','Scabbard','Sword'):
        v,f,_=obtain(name,g)
        store[name]=(v,f)
    if variant:
        v,f,_=obtain('Body',m.evaluate(Costume=9))
        store['BodyFerry']=(v,f)
    if saved:
        for name,(v,f) in store.items():
            if variant and (name.startswith('Hair') or name=='BodyFerry'):continue
            v0,f0=saved[name]
            assert np.array_equal(f,f0) and np.array_equal(v,v0),name
    assert len({m.signature(v)for v,f in store.values()})==len(store)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('out',type=Path)
    ap.add_argument('rest',type=Path)
    ap.add_argument('--candidate',type=Path)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.out.exists() and not a.rest.exists()
    originals={};parts={};report={};result={}
    result['D59']=setup(0)
    outfit({},originals,None)
    print('D59 OK',len(originals),flush=True)
    result['D61']=setup(1)
    eyes={}
    for sex,look in itertools.product(range(2),range(1,5)):
        v,f,mesh=obtain(m.NAMES[sex],m.evaluate(Face=sex,D61Look=look))
        ids=m.components(mesh)['eyes']
        eyes[sex,look]=v[ids]
    assert len({m.signature(v)for v in eyes.values()})==8
    result['D67' if a.candidate else 'D65']=setup(2,a.candidate)
    outfit(report,parts,originals,a.candidate is not None)
    print('checked outfits',len(parts),flush=True)
    locks=keys|dict(D65Face=1)
    m.evaluate(**locks)
    hair={k:bvh(v,f)for k,(v,f)in parts.items() if k.startswith('Hair')}
    wear={k:bvh(*parts[k])for k in robes+['MaleBinding']}
    match={}
    lengths=Counter()
    eyes_touched={}
    material_hits={}
    jaw_touched={}
    headcodes={}
    markers={}
    seen={}
    for sex,maxface in enumerate(m.COUNT):
        for face in range(1,maxface+1):
            key=m.label(sex,face)
            for look in range(1,5):
                g=m.evaluate(Face=sex,D65Face=face,D61Look=look)
                tag=key+'L'+str(look)
                v,f,mesh=obtain(m.NAMES[sex],g)
                pieces=m.components(mesh)
                if face==1 and look==1:
                    for mn in ('ink','lash','brow','cream','iris'):
                        markers[key[0]+'_'+mn]=np.asarray(sorted({i for f0 in mesh.polygons if mesh.materials[f0.material_index].name==mn for i in f0.vertices}))
                    for mn in ('head','nose','lips'):
                        markers[key[0]+'_'+mn]=np.asarray(pieces[mn])
                ids=pieces['eyes']
                assert np.array_equal(eyes[sex,look],v[ids]),tag
                mask=np.zeros(len(v),bool);mask[ids]=True
                if key in seen:assert np.array_equal(v[~mask],seen[key]),tag
                seen[key]=v[~mask]
                headcodes[key]=m.signature(v[pieces['head']])
                parts[tag]=(v,f)
                match[tag]=m.signature(v)
                feature=ids+pieces['nose']+pieces['lips']
                idx=np.flatnonzero(np.isin(f[:,0],feature))
                ff=f[idx]
                tags=[mesh.materials[mesh.loop_triangles[int(t)].material_index].name for t in idx]
                assert np.isin(ff,feature).all()
                feat=bvh(v,ff)
                for h,other in hair.items():
                    hits=feat.overlap(other)
                    lengths['faceHair']+=1
                    if hits:
                        eyes_touched[tag+'/'+h]=len(hits)
                        details=material_hits.setdefault(key[0]+str(look)+'/'+h,{})
                        for k,n in Counter(tags[i]for i,_ in hits).items():
                            details[k]=max(details.get(k,0),n)
                if look==1:
                    head=bvh(v,f[np.isin(f[:,0],pieces['head'])])
                    for w,other in wear.items():
                        if not sex and w=='MaleBinding':continue
                        hits=head.overlap(other)
                        lengths['faceOutfit']+=1
                        if hits:jaw_touched[key+'/'+w]=len(hits)
    assert len(set(match.values()))==52 and len(set(headcodes.values()))==13
    assert len(parts)==88+int(a.candidate is not None)
    result.update(outfits=report,headcodes=headcodes,match=match,counts=dict(lengths),featureHairMaxByMaterial=material_hits,
        featureHairGroupCount=len(eyes_touched),headClothing=jaw_touched)
    np.savez_compressed(a.rest,**markers,**{k+label:val for k,pair in parts.items()for label,val in zip(('_v','_f'),pair)})
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
    print('counts',lengths,'touch',len(eyes_touched),list(eyes_touched.items())[:6],'jaw',len(jaw_touched),list(jaw_touched.items())[:6])
if __name__=='__main__':main()
