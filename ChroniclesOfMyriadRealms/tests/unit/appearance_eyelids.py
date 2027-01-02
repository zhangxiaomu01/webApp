"""D59 portrait geometry after all driver evaluations and before armature posing."""
import bpy
import numpy as np
from itertools import product

rig=bpy.data.objects['Human']
ob=bpy.data.objects['Portrait']
rig.data.pose_position='REST'
attrs=ob.data.attributes
codes=np.zeros(len(ob.data.vertices),dtype=np.int32)
attrs['D59Lid'].data.foreach_get("value",codes)
sections=[(i,np.flatnonzero(codes==i)) for i in np.unique(codes) if i>0]
assert len(sections)==2 and all(len(v)==3*3*23 for _,v in sections)
pts=np.zeros((len(codes),3),dtype=np.float32)
cases=0
def test(sex,face,eye,states):
    global cases
    cases+=1
    rig['Face']=sex
    rig['FaceType']=face
    rig['Eyes']=eye
    rig['Hair']=0
    props="EyeSpacing EyeHeight EyeLength EyeOpen EyeTilt LowerLid IrisSize".split()
    for key,value in zip(props,states):rig[key]=float(value)
    rig.update_tag()
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    mesh.vertices.foreach_get("co",pts.ravel())
    for base,orb in sections:
        white=pts[base:base+69].reshape(3,23,3)
        x=white[1,:,0]
        k=np.argsort(x)
        iris=pts[orb]
        lo=np.interp(iris[:,0],x[k],white[0,k,2])
        hi=np.interp(iris[:,0],x[k],white[2,k,2])
        dz=np.maximum(lo-iris[:,2],iris[:,2]-hi)
        dx=np.maximum(x.min()-iris[:,0],iris[:,0]-x.max())
        if dz.max()>.0005 or dx.max()>.0005:
            print('Lid issue',sex,face,eye,states,'dz',dz.max(),'dx',dx.max())
            return False
    return True
failed=0
for s,f,e in product(range(2),range(1,7),range(1,13)):
    for controls in ((0,)*7,(1,)*7,(-1,)*7,(-1,-1,-1,-1,-1,1,1),(1,1,1,1,1,-1,-1)):
        failed+=not test(s,f,e,controls)
for e in range(1,13):
    for controls in product((-1,1),repeat=7):
        failed+=not test(0,2,e,controls)
print("D59 eye checks",cases,"failed",failed)
assert not failed
