"""Reopen the project and render the saved camera to the local cache."""
import bpy as B
from pathlib import Path
D=Path(__file__).resolve().parent
if not B.app.background:raise RuntimeError("Use background mode.")
B.ops.wm.open_mainfile(filepath=str(D/'Daqianlu-VRoid.blend'))
for key in ('Bai','Qing'):
 coll=B.data.collections['Original VRM • '+key]
 arm,=[o for o in coll.objects if o.type=='ARMATURE']
 bones=arm.data.vrm_addon_extension.vrm1.humanoid.human_bones
 assigned={b.node.bone_name for b in bones.human_bone_name_to_human_bone().values() if b.node.bone_name}
 print(key,len(assigned),len(arm.data.bones))
 assert len(assigned)>=54 and assigned.issubset(arm.data.bones.keys())
 assert coll.hide_render and coll.hide_viewport
 assert len([o for o in B.data.collections[key+' • VRM'].objects if 'VRM source' in o])==3
images=[i for i in B.data.images if i.source=='FILE' and i.users]
print('packed',len(images))
assert images and all(i.packed_file for i in images)
s=B.context.scene
s.render.filepath=str(D.parents[3]/'.godot/testing/d50/Reopen.png')
B.ops.render.render(write_still=True)
