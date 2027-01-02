"""Render selected review poses in a temporary Blender session. No product files changed."""
import json
import sys
from pathlib import Path
from mathutils import Vector
from math import degrees, radians, sin, cos
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
scene=q.scene
data=bpy.data.cameras.new('ReviewQA')
obj=bpy.data.objects.new('ReviewQA',data)
scene.collection.objects.link(obj)
scene.camera=obj
data.type='ORTHO'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.use_freestyle=False
scene.cycles.samples=5
scene.cycles.device='CPU'
scene.render.film_transparent=False
out,source=sys.argv[sys.argv.index('--')+1:]
folder=Path(out).resolve()
folder.mkdir(parents=True,exist_ok=True)
settings={k:q.rig[k] for k in q.rig.keys() if isinstance(q.rig[k],(int,float,bool))}
for record in json.loads(Path(source).read_text('utf-8-sig')):
    label, action, t, yaw, pitch, options=record[:6]
    if (folder/(label+'.png')).exists():
        raise FileExistsError(label)
    x,y,z,scale,w,h=record[6] if len(record)>6 else (0,0,1.92,4.75,490,490)
    view=Vector((x,y,z))
    a,b=radians(yaw),radians(pitch)
    data.ortho_scale=scale
    obj.location=view+Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))*12
    obj.rotation_euler=(view-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    q.frame(t,action,**(settings|options))
    scene.render.filepath=str(folder/(label+'.png'))
    bpy.ops.render.render(write_still=True)
