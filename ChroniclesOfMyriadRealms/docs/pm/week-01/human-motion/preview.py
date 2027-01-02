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

def view(yaw=0,tilt=20,wide=4.65,h=480,ratio=1):
 a=radians(yaw);t=radians(tilt);target=V((0,0,2))
 camera.location=target+V((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))*13
 camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=round(h*ratio);s.render.resolution_y=h
 cam.ortho_scale=wide*max(1,ratio)

# Keep the camera fixed throughout a clip. Each pair has identical framing.
modes={
 'idle':(-21,19,4.55,0,2),
 'walk':(-47,21,4.76,0,1.95),
 'cut':(-68,21,5.99,.41,2.05),
 'rise':(-65,21,5.99,.41,2.05),
 'thrust':(-66,20,5.22,.93,1.89),
 'sweep':(-25,32,5.52,0,1.76)}
args=sys.argv[sys.argv.index('--')+1:]
for k,(angle,pitch,wide,lead,z) in modes.items():
 if args and k not in args and 'key' not in args:continue
 for mode in ['main','high']:
  yaw=angle if mode=='main' else (147 if k in ('idle','walk') else (156 if k!='sweep' else -147))
  view(yaw,pitch if mode=='main' else 42,wide if mode=='main' else (4.6 if k in ('walk','idle') else (5.25 if k=='thrust' else 6.35)),432,560/432)
  if mode=='main':camera.location+=V((lead*cos(radians(yaw)),lead*sin(radians(yaw)),z-2))
  elif k not in ('walk','idle'):camera.location+=V((0,-.68,.31 if k in ('cut','rise') else 0))
  for c in (0,1):
   end=activate(k,c)
   for i in range(end+1):
    if 'key' in args and i not in (0,13,20,26,28,31,37,42):continue
    s.frame_set(i+1)
    s.render.filepath=str(cache/f'{mode}-{k}-{c}-{i:02d}.png')
    B.ops.render.render(write_still=True)

