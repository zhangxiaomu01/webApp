from pathlib import Path
from math import radians, sin, cos
from mathutils import Vector as V
import json, sys, math, bpy as B
D=Path(__file__).resolve().parent
if not B.app.background:raise RuntimeError('Run in a separate background Blender process')
B.ops.wm.open_mainfile(filepath=str(D.parent/'human-motion'/'Daqianlu-Human.blend'))
s=B.context.scene;rig=B.data.objects['Human']
camera=s.camera;cam=camera.data
def activate(name,c):
 a=next(a for a in B.data.actions if a.name.endswith(name.capitalize()))
 rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
 rig['Costume']=c;rig.update_tag();B.context.view_layer.update()
 return int(a.frame_range[1])-1
cache=D.parents[3]/'.godot/testing/d54'
cache.mkdir(parents=True,exist_ok=True)


# Normal gameplay pixels, +Y is down in Godot. Camera rotates around a fixed ground pivot.
# Presentation tweaks on the in-memory copy only. Keep the sword readable at town scale.
lift=B.data.objects.new('Gaze lift',None);s.collection.objects.link(lift)
lift.rotation_euler.x=radians(-14)
con=rig.pose.bones['head'].constraints.new('COPY_ROTATION')
con.target=lift;con.mix_mode='BEFORE'
hair=rig.pose.bones['hair'].constraints.new('COPY_ROTATION')
hair.target=lift;hair.mix_mode='BEFORE';hair.invert_x=True;hair.influence=.88
rig.pose.bones['Sword.R'].scale=(1.45,1,1.2)
s.render.film_transparent=True
B.data.objects['Review | floor'].hide_render=True
s.render.resolution_x=s.render.resolution_y=384
s.cycles.samples=6
s.render.dither_intensity=0
cam.ortho_scale=192/18.75
# Ink is rendered in RGBA by the D53 depth compositor, with no preview floor.
angles=range(8)
args=sys.argv[sys.argv.index('--')+1:]
for k in ('idle','walk','cut','thrust','rise','sweep'):
 if args and k not in args and 'test' not in args:continue
 end=activate(k,0)
 for direction in angles:
  yaw=radians(direction*45);pitch=radians(38)
  axis=V((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
  camera.rotation_euler=(-axis).to_track_quat('-Z','Y').to_euler()
  camera.location=axis*13+V((0,0,12/(18.75*cos(pitch))))
  frames=range(0,1 if k=='idle' else end,2)
  if 'test' in args:frames=[dict(idle=0,walk=0,cut=30,thrust=28,rise=38,sweep=36)[k]]
  for f in frames:
   s.frame_set(f+1)
   s.render.filepath=str(cache/f'{direction}-{k}-{f//2:02}.png')
   B.ops.render.render(write_still=True)

