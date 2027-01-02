"""Reopen the project and render the saved camera to the local cache."""
import bpy as B
from pathlib import Path
D=Path(__file__).resolve().parent
if not B.app.background:raise RuntimeError("Use background mode.")
B.ops.wm.open_mainfile(filepath=str(D/'Daqianlu-Rest.blend'))
for key in ('Bai','Qing'):
 coll=B.data.collections['Original VRM • '+key]
 arm,=[o for o in coll.objects if o.type=='ARMATURE']
 bones=arm.data.vrm_addon_extension.vrm1.humanoid.human_bones
 assigned={b.node.bone_name for b in bones.human_bone_name_to_human_bone().values() if b.node.bone_name}
 print(key,len(assigned),len(arm.data.bones))
 assert len(assigned)>=54 and assigned.issubset(arm.data.bones.keys())
 assert coll.hide_render and coll.hide_viewport
 assert len([o for o in B.data.collections[key+' • VRM'].objects if 'VRM source' in o])==3
 hands=B.data.objects[key+' • Body']
 for t,side in ((1,'left'),(-1,'right')):
  from mathutils import Vector
  wrist=Vector(hands[side+'_wrist'])
  pts=[v.co for v in hands.data.vertices if v.co.x*t>0]
  depth=[wrist.z-v.z for v in pts]
  assert len(pts)>150 and min(depth)<-.045 and max(depth)>.15
  assert any((co-wrist).length<.09 for co in pts)
  print(key,side,len(pts),'z relative to wrist',-max(depth),-min(depth))
  for digit in ('Thumb','Index','Middle','Ring','Little'):
   for j in (1,2,3):
    b=arm.pose.bones['J_Bip_'+('L' if t==1 else 'R')+'_'+digit+str(j)]
    assert b.matrix_basis.is_identity or b.matrix_basis.to_quaternion().angle<.0001
images=[i for i in B.data.images if i.source=='FILE' and i.users]
print('packed',len(images))
assert images and all(i.packed_file for i in images)
s=B.context.scene
cache=D.parents[3]/'.godot/testing/d51'
cache.mkdir(exist_ok=True,parents=True)
s.render.filepath=str(cache/'Reopen.png')
B.ops.render.render(write_still=True)
