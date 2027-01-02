"""Inspect D61 in a separate background process. No changes saved to the scene."""
from pathlib import Path
import bpy
from mathutils import Vector
from math import cos,sin,radians
import sys

def render():
    assert bpy.app.background
    out=Path(__file__).resolve().parent
    model=out.parents[2]/'assets'/'HumanWardrobe'/'Human-D61.blend'
    out=out/'angles'
    out.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False,use_scripts=False)
    rig=bpy.data.objects['Human']
    scene=bpy.context.scene
    data=bpy.data.cameras.new('Comparison')
    camera=bpy.data.objects.new('Comparison Camera',data)
    scene.collection.objects.link(camera)
    scene.camera=camera
    data.type='ORTHO'
    data.ortho_scale=1.38
    scene.render.resolution_percentage=100
    scene.render.resolution_x=382
    scene.render.resolution_y=382
    scene.render.image_settings.file_format='PNG'
    scene.render.use_freestyle=False
    scene.render.film_transparent=False
    scene.cycles.samples=12
    scene.cycles.device='CPU'
    for k,v in dict(Hair=13,FaceType=0,Fringe=1,Hairpin=1,Costume=0,Sword=False,Scabbard=False,Trinket=0,Hat=False,Mask=False,R9Gaze=False).items():
        rig[k]=v
    rig.animation_data.action=bpy.data.actions['Idle']
    rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    for face in (0,1):
        for idx in (0,1 if face==0 else 2):
            rig['Face']=face
            rig['D61Look']=idx
            rig.update_tag()
            scene.frame_set(0)
            bpy.context.view_layer.update()
            ob=bpy.data.objects[['FaceF','FaceM'][face]]
            assert ob.visible_get()
            applied=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks
            assert [v.value for v in applied][1:]==[int(i==idx) for i in range(1,5)]
            target=Vector((0,-.055,2.994))
            for angle,pitch in [(60,0),(85,0),(25,38)]:
                a,p=radians(angle),radians(pitch)
                camera.location=target+Vector((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))*12
                camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
                scene.render.filepath=str(out/(('F','M')[face]+str(idx)+'-'+str(angle)+'.png'))
                bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    render()

