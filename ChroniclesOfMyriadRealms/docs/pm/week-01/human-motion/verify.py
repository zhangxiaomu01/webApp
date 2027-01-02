from pathlib import Path
from math import radians, sin, cos
from mathutils import Vector as V
import json, sys, math, bpy as B
D=Path(__file__).resolve().parent
if not B.app.background:raise RuntimeError('Run in a separate background Blender process')
B.ops.wm.open_mainfile(filepath=str(D/'Daqianlu-Human.blend'))
s=B.context.scene;rig=B.data.objects['Human']
camera=s.camera;cam=camera.data
def activate(name,c):
 a=next(a for a in B.data.actions if a.name.endswith(name.capitalize()))
 rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
 rig['Costume']=c;rig.update_tag();B.context.view_layer.update()
 return int(a.frame_range[1])-1
cache=D.parents[3]/'.godot/testing/d53'
cache.mkdir(parents=True,exist_ok=True)


pb=rig.pose.bones
results={}
for k in ['idle','walk','advance','cut','rise','thrust','sweep']:
 end=activate(k,0);stands=[[],[]];drifts=[];tips=[];angles=[];pops=[];last={}
 for i in range(end+1):
  s.frame_set(i+1)
  if k=='advance':
   if i<=26:stands[0].append(pb['foot.R'].head.copy())
   if i>=26:stands[1].append(pb['foot.L'].head.copy())
  if i==0:first={p.name:p.matrix.copy() for p in pb}
  for p in pb:
   q=p.matrix.to_quaternion()
   if i:pops.append((math.degrees(2*math.acos(min(1,abs(last[p.name].dot(q))))),i,p.name))
   last[p.name]=q
  if k not in ('walk','advance','idle'):
   blade=pb['Sword.R'];arm=pb['fore.R']
   angles.append(math.degrees((arm.tail-arm.head).angle(blade.tail-blade.head)))
   tips.append((blade.head+(blade.tail-blade.head)*(2.038/1.94)).z)
 r={'end':end,'max_rotation_step':max(pops)}
 if k=='advance':
  r['stance_drift']=max((p-a[0]).length for a in stands for p in a)
  assert r['stance_drift']<1e-4
 else:
  r['loop_delta']=max(abs(x-y) for p in pb for a,b in zip(first[p.name],p.matrix) for x,y in zip(a,b))
  assert r['loop_delta']<.0001
 if tips:
  r['min_tip']=min(tips);r['axis_error_deg']=max(angles)
  assert min(tips)>0 and max(angles)<.05
 results[k]=r
 print(k,r)
for c in (0,1):
 activate('thrust',c);s.frame_set(29)
 for n in ('70','71'):
  obj=next(o for o in B.data.objects if o.name.startswith(n))
  assert obj.hide_render==obj.hide_viewport==(int(n[-1])!=c)
  assert obj.modifiers['Shared human rig'].object==rig
print('Validated',len(pb),'bones, both outfits')

