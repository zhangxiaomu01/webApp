"""Background check of the D61 master. Optional final argument after -- is an independent rebuild."""
import hashlib
from pathlib import Path
import sys
import bpy
import numpy as np

folder=Path(__file__).resolve().parents[3]/'assets'/'HumanWardrobe'
def packed(mesh):
    xyz=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',xyz)
    return xyz.reshape((-1,3))
def read(path,source=False):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    actor=bpy.data.objects['Human']
    if not source:
        assert actor['D61Look']==1 and actor['FaceType']==0
    result={}
    for name in ('FaceF','FaceM'):
        obj=bpy.data.objects[name]
        mesh=obj.data
        ref=packed(mesh)
        layer={}
        for p in mesh.polygons:
            for v in p.vertices:
                layer[v]=mesh.materials[p.material_index].name
        allowed=np.array([layer[i] in ('iris','cream','lash','ink','brow') for i in range(len(ref))])
        if not source:
            keys=mesh.shape_keys.key_blocks
            assert len(keys)==5
            for k in list(keys)[1:]:
                v=np.empty_like(ref)
                k.data.foreach_get('co',v.ravel())
                assert np.array_equal(v[~allowed],ref[~allowed])
        actor['Face']=int(name=='FaceM')
        for look in (range(1) if source else range(5)):
            if not source:actor['D61Look']=look
            actor.update_tag()
            bpy.context.scene.frame_set(0)
            bpy.context.view_layer.update()
            assert obj.visible_get()
            m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            coords=packed(m)
            result[name,look]=hashlib.sha256(coords.tobytes()).hexdigest()
            if look==0: origin=coords
            else:
                assert np.array_equal(coords[~allowed],origin[~allowed])
                if look==1:base=coords
                elif look>1:
                    for i in np.where(np.not_equal(coords,base).any(axis=1))[0]:
                        assert layer[i] in ('brow','lash')
        if not source:
            assert len({result[name,k] for k in range(5)})==5
    return result

if __name__=='__main__':
    assert bpy.app.background
    ref=read(folder/'Human.blend',True)
    primary=read(folder/'Human-D61.blend')
    assert ref.items()<=primary.items()
    if '--' in sys.argv:
        other=read(Path(sys.argv[sys.argv.index('--')+1]).resolve())
        assert other==primary
        print('Independent build matches the ten reference meshes.')
    print('D61 drivers, original position hashes, five distinct looks per face and protected features passed.')

