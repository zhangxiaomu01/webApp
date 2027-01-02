"""Native Blender close proofs for high-risk contacts. Idle filters off, no live files saved."""
import sys,math,argparse
import bpy
from mathutils import Vector
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import poses as s
p=argparse.ArgumentParser()
p.add_argument('model',type=Path)
p.add_argument('output',type=Path)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output=args.output.resolve()
args.output.mkdir(exist_ok=False)
s.setup(args.model)
scene=s.m.scene
camera=bpy.data.cameras.new('QA lens')
ob=bpy.data.objects.new('QA lens',camera)
scene.collection.objects.link(ob)
scene.camera=ob
camera.type='ORTHO'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.use_freestyle=False
scene.render.film_transparent=False
scene.cycles.device='CPU'
scene.cycles.samples=9
scene.render.resolution_x=scene.render.resolution_y=480
camera.ortho_scale=1.85
def snap(key,clip,t,yaw,pitch):
    dg=s.pose(clip,t,int(key[0]=='M'),int(key[1:]),False)
    target=s.world_pivot()+Vector((0,0,.27))
    r,h=math.radians(yaw),math.radians(pitch)
    ob.location=target+Vector((math.sin(r)*math.cos(h),-math.cos(r)*math.cos(h),math.sin(h)))*12
    ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(args.output/f'{key}-{clip}{t}-{yaw}-{pitch}.png')
    bpy.ops.render.render(write_still=True)
for y,h in [(0,20),(55,10),(89,0),(-89,0)]:
    for key in ('M05','M00'):snap(key,'Sweep',43,y,h)
for key in ('M05','M00'):snap(key,'Sweep',44,0,20)
for key in ('M06','M00','F06'):
    for t in (24,25,26):snap(key,'Cut',t,0,20)
for key in ('M05','F05'):snap(key,'Rise',37,0,20)
for key in ('M00','M05'):snap(key,'Cut',19,0,20)

