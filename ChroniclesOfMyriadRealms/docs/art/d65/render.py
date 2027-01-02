"""D65 native orthographic proof renders. Run Blender in background with --python render.py -- r1.
Use -- v1 for a disposable preview under .godot/testing/d65art/v1/.
"""
from pathlib import Path
from math import cos,sin,radians
import json,sys
import bpy as b
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
STAGE=sys.argv[sys.argv.index('--')+1]
assert STAGE.isalnum()
PREVIEW=STAGE.startswith('v')
TEMP=ROOT/'.godot/testing/d65art'/STAGE
OUT=TEMP if PREVIEW else HERE/STAGE
MODEL=(TEMP if PREVIEW else ROOT/'assets/HumanWardrobe')/'Human-D65.blend'

def jaw_ratio(head,mesh):
    z=head[:,2].min()+.10*np.ptp(head[:,2])
    xs=[]
    for edge in mesh.edges:
        a,b=edge.vertices
        if max(a,b)>=len(head):continue
        x,_,h=head[a]
        x2,_,h2=head[b]
        if (h-z)*(h2-z)<0:
            xs.append(x+(x2-x)*(z-h)/(h2-h))
    return float(np.ptp(xs)/np.ptp(head[:,0]))

def render():
    assert b.app.background
    b.ops.wm.open_mainfile(filepath=str(MODEL),load_ui=False,use_scripts=False)
    rig=b.data.objects['Human']
    sc=b.context.scene
    cam=b.data.cameras.new('D65 orthographic camera')
    ob=b.data.objects.new('D65 orthographic camera',cam)
    sc.collection.objects.link(ob)
    cam.type='ORTHO'
    sc.camera=ob
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    sc.render.film_transparent=False
    sc.render.use_freestyle=False
    sc.cycles.device='CPU'
    cam.ortho_scale=1.98
    report={}
    fixed=dict(Hair=13,FaceType=0,D61Look=1,Fringe=1,Hairpin=1,Costume=0,Trinket=0,
               Sword=False,Scabbard=False,Hat=False,Mask=False,Hood=False,Quiver=False,Bag=False,
               R9Gaze=False,Height=100,Build=2,BrowLink=True,Shoulders=0,Hips=0,Chest=0,Arms=0,
               Legs=0,Waist=0,IrisTint=0,SkinTint=0,BrowTint=0,HairTint=0)
    for k,v in fixed.items():assert rig[k]==v,(k,rig[k],v)
    assert rig.animation_data.action.name=='Idle'
    for view,yaw,tilt in [('',0,20),('angle',55,10),('side',89,0)]:
        a,r=radians(yaw),radians(tilt)
        target=Vector((0,-.055,3.085))
        ob.location=target+Vector((sin(a)*cos(r),-cos(a)*cos(r),sin(r)))*12
        ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
        (OUT/view).mkdir(parents=True,exist_ok=True)
        sc.render.resolution_x=sc.render.resolution_y=(400 if PREVIEW else (512 if view else 600))
        sc.cycles.samples=8 if PREVIEW else (12 if view else 18)
        for sex,letter in enumerate('FM'):
            obj=b.data.objects['Face'+letter]
            for i in range(8-sex):
                short=f'{letter}{i:02}'
                rig['Face']=sex
                rig['D65Face']=i
                rig.update_tag()
                sc.frame_set(0)
                b.context.view_layer.update()
                assert obj.visible_get()
                actual=obj.evaluated_get(b.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks
                assert [k.value for k in actual][1:5]==[1.,0.,0.,0.]
                assert [k.value for k in actual][5:]==[float(j==i) for j in range(1,8-sex)]
                if not view:
                    key=actual[4+i] if i else actual[0]
                    head=np.array([v.co[:] for v in key.data[:1498]])
                    report[short]=dict(key=key.name,lower_ratio=round(jaw_ratio(head,obj.data),6),
                                       width=round(float(np.ptp(head[:,0])),6),
                                       height=round(float(np.ptp(head[:,2])),6))
                sc.render.filepath=str(OUT/view/(short+'.png'))
                b.ops.render.render(write_still=True)
    (OUT/'profiles.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':render()
