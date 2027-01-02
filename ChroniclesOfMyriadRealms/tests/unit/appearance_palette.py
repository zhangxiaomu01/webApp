"""Open the D59 .blend before this test. Nothing is written."""
import bpy
import numpy as np
r=bpy.data.objects["Human"]
def read(name):
    r.update_tag()
    bpy.context.view_layer.update()
    m=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    p=m.color_attributes["Palette"]
    a=np.empty((len(p.data),4),dtype=np.float32)
    p.data.foreach_get("color",a.ravel())
    g=np.empty(len(a),dtype=np.int32)
    m.attributes["D59Pigment"].data.foreach_get("value",g)
    return a,g
for name,choice,value,regions in [
        ("FaceF","FaceType",0,[1,3,4]),("Portrait","FaceType",1,[1,3,4]),
        ("HairLong","Hair",1,[2]),("HairPony","Hair",7,[2]),("Body","Face",0,[1]),
        ("RobeFerry","Costume",9,[1]),("RobeHerb","Costume",6,[1])]:
    if name not in bpy.data.objects:continue
    r[choice]=value
    base,ids=read(name)
    for region in regions:
        r["BrowLink"]=False
        control=["","SkinTint","HairTint","IrisTint","BrowTint"][region]
        for i in range(1,5+(region in (2,4))):
            r[control]=i
            current,_=read(name)
            diff=np.max(abs(base-current),axis=1)
            assert np.count_nonzero(diff>.0001)>0,(name,region,i)
            assert not np.any(diff[ids!=region]>.0001),(name,region,i,diff[ids!=region].max())
        r[control]=0
        color,_=read(name)
        assert np.array_equal(color,base)
    print('PASS original color restored',name)
r["FaceType"]=1
r["HairTint"]=5
r["BrowLink"]=True
linked,ids=read("Portrait")
r["BrowLink"]=False
unlinked,_=read("Portrait")
assert np.count_nonzero(abs(linked-unlinked)>.0001)>0
assert np.array_equal(linked[ids!=4],unlinked[ids!=4])
print("D59 PALETTE PASS")
