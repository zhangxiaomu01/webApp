"""Produce native D67 hair views. Camera moves around a still, fully rigged actor."""
from pathlib import Path
from math import sin,cos,radians
from mathutils import Vector
import argparse,sys,json,hashlib
import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
DEFAULT=ROOT/'assets/HumanWardrobe/Human-D67.blend'
LOCK=dict(Face=0,FaceType=0,D65Face=1,D61Look=1,Fringe=0,Hairpin=0,
          Costume=0,Sword=False,Scabbard=False,Trinket=0,Hat=False,Mask=False,
          Hood=False,Bag=False,Quiver=False,BrowLink=True,R9Gaze=False,Build=2,
          Height=100.,Shoulders=0.,Hips=0.,Arms=0.,Legs=0.,Waist=0.,Chest=0.,
          HairTint=0,BrowTint=0,IrisTint=0,SkinTint=0)
VIEWS={'front':(0,20),'back':(180,15),'angle':(55,16)}

def main():
    assert bpy.app.background
    p=argparse.ArgumentParser()
    p.add_argument('stage')
    p.add_argument('--model',type=Path,default=DEFAULT)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert a.stage.isalnum()
    out=HERE/a.stage
    out.mkdir(exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(a.model.resolve()),load_ui=False,use_scripts=False)
    rig=bpy.data.objects['Human']
    sc=bpy.context.scene
    for k,v in LOCK.items():rig[k]=type(rig[k])(v)
    rig.animation_data.action=bpy.data.actions['Idle']
    rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    # Use the same vertex-colour layer for all articles. Blender's original
    # material preview includes colour controls the realtime mesh does not use.
    visible=[o for o in bpy.data.objects if o.type=='MESH' and o.data.color_attributes.get('Palette')]
    vertex=next(o for o in visible if o.get('HairID')==2).data.materials[0]
    for obj in visible:
        if obj.get('HairID') and obj.get('HairID') not in (1,7):continue
        for j,m in enumerate(obj.data.materials):
            if m and m.name in ('jade','gold','red','wine','lagoon'):obj.data.materials[j]=vertex
    cam=bpy.data.cameras.new('Hair')
    ob=bpy.data.objects.new('Hair Camera',cam)
    sc.collection.objects.link(ob)
    cam.type='ORTHO'
    cam.ortho_scale=3.21
    sc.camera=ob
    sc.render.resolution_percentage=100
    sc.render.resolution_x=400
    sc.render.resolution_y=544
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    sc.render.film_transparent=False
    sc.render.use_freestyle=False
    sc.cycles.device='CPU'
    sc.cycles.samples=14
    rec={'model':a.model.name,'sha256':hashlib.sha256(a.model.read_bytes()).hexdigest(),
         'settings':LOCK,'views':VIEWS,'styles':{}}
    for view,(yaw,pitch) in VIEWS.items():
        (out/view).mkdir()
        x,y=radians(yaw),radians(pitch)
        target=Vector((0,.04,2.74))
        ob.location=target+Vector((sin(x)*cos(y),-cos(x)*cos(y),sin(y)))*12
        ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
        for i in range(1,21):
            rig['Hair']=i
            rig.update_tag()
            sc.frame_set(0)
            bpy.context.view_layer.update()
            actual=[o for o in bpy.data.objects if o.get('HairID') and not o.hide_render]
            assert len(actual)==1 and actual[0]['HairID']==i
            key=f'H{i:02}'
            rec['styles'][key]=actual[0].name
            sc.render.filepath=str(out/view/(key+'.png'))
            bpy.ops.render.render(write_still=True)
    (out/'shots.json').write_text(json.dumps(rec,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':main()
