"""D59 renders on Blender's CPU Cycles path. Opens a saved file, never saves it."""
from pathlib import Path
import sys
import bpy as B
from mathutils import Vector
from math import radians,sin,cos
args=sys.argv[sys.argv.index("--")+1:]
source=Path(args[0]).resolve()
out=Path(args[1]).resolve()
out.mkdir(exist_ok=True,parents=True)
B.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
rig=B.data.objects['Human']
sc=B.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=3
sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.render.film_transparent=False
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='Standard'
sc.render.use_freestyle=False
sc.render.threads_mode='FIXED'
sc.render.threads=10
cam=B.data.cameras.new('Review')
co=B.data.objects.new('Review',cam)
sc.collection.objects.link(co);sc.camera=co
cam.type='ORTHO'
sc.frame_set(0)
def set_options(**kwargs):
    for k,v in kwargs.items():
        if k not in rig:raise KeyError(k)
        rig[k]=v
    rig.update_tag()
    B.context.view_layer.update()
def picture(p,angle=0,look=3.,span=1.6,width=360,height=360,pitch=0):
    aim=Vector((0,-.06,look))
    a=radians(angle)
    b=radians(pitch)
    co.location=aim+Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))*10
    co.rotation_euler=(aim-co.location).to_track_quat('-Z','Y').to_euler()
    cam.ortho_scale=span
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=str(out/(p+'.png'))
    B.ops.render.render(write_still=True)
set_options(Sword=False,Scabbard=False)
for mode in args[2:]:
    if mode=='bailu':
        set_options(FaceType=0,R9Gaze=True,Sword=True,Scabbard=True,Build=2,Height=100.)
        for sex in range(2):
            for costume in range(3):
                set_options(Face=sex,Hair=1+6*sex,Costume=costume,Trinket=(1,0,2)[costume] if sex else 1)
                picture(f'R9-{sex}-{costume}',look=1.98,span=4.07,width=384,height=384,pitch=38)
        set_options(Face=0,Hair=1,Costume=0,Trinket=1,R9Gaze=False,Sword=False,Scabbard=False)
    elif mode=='first':
        set_options(FaceType=1)
        picture('portrait',width=512,height=512)
        picture('three-quarter',38,width=512,height=512)
        picture('profile',88,width=512,height=512)
        picture('full',0,2,4.5,384,640)
        set_options(FaceType=0)
        picture('original',0,2,4.5,384,640)
        set_options(Face=1,Hair=7)
        picture('original-male',0,2,4.5,384,640)
        set_options(Face=0,Hair=1)
    elif mode in ('trials','hunter'):
        import json
        book=json.loads(B.data.texts["D59 · 人族清单.json"].as_string())
        for i,trial in enumerate(book['presets'],1):
            if mode=='hunter' and i!=3:continue
            set_options(**trial['options'],R9Gaze=True)
            picture(f'trial-{i}',0,1.95,4.6,432,500,38)
            h=rig['Height']/100
            picture(f'trial-gaze-{i}',0,3.08*h,1.33,430,430,38)
            set_options(R9Gaze=False)
            picture(f'trial-front-{i}',0,3.10*h,1.36,430,430)
        set_options(Face=0,Hair=1,FaceType=0,Eyes=1,Brows=2,Costume=0,Build=2,Height=100.,Trinket=1)
        set_options(**{k:False for k in ('Hat','Mask','Hood','Bag','Quiver') if k in rig})
    elif mode=='faces':
        set_options(Face=0,Hair=0)
        for i in range(1,7):
            set_options(FaceType=i)
            picture(f'F{i:02}',look=3.05,span=1.21)
        set_options(FaceType=1,Hair=1)
        for i in range(1,13):
            set_options(Eyes=i)
            picture(f'E{i:02}',look=3,span=.96,width=384,height=240)
        set_options(Eyes=1)
    elif mode=='hair':
        set_options(Face=0,FaceType=1,Eyes=1)
        for i in range(1,25):
            set_options(Hair=i)
            for side,a in [('front',0),('side',68),('back',175)]:
                picture(f'H{i:02}-{side}',a,2.65,3.12,284,388)
    elif mode=='extreme':
        import json
        book=json.loads(B.data.texts["D59 · 人族清单.json"].as_string())
        set_options(Hair=0,R9Gaze=False)
        for sign in (-1.,1.):
            set_options(**dict.fromkeys(book["face"],sign))
            for i in range(1,7):
                set_options(Face=i%2,FaceType=i,Eyes=i if sign>0 else 6+i,
                            Brows=i,Nose=1+i%4,Mouth=1+i%4,Ears=1+i%4)
                picture(f'extreme-{int(sign)}-{i}',0,3.05,1.26,360,386)
                picture(f'side-{int(sign)}-{i}',77,3.05,1.26,360,386)
        set_options(**dict.fromkeys(book["face"],0.))
        set_options(Face=0,FaceType=0,Hair=1,Eyes=1,Brows=2,Nose=1,Mouth=1,Ears=1)
    elif mode=='eyelids':
        keys="EyeSpacing EyeHeight EyeLength EyeOpen EyeTilt LowerLid IrisSize BrowHeight BrowWeight BrowArch BrowSpacing".split()
        set_options(Face=0,FaceType=2,Eyes=8,Hair=8,**dict.fromkeys(keys,-1.))
        picture('narrow',0,3,1.36,388,388)
        set_options(LowerLid=1.,IrisSize=1.,BrowHeight=1.)
        picture('narrow-full-iris',0,3,1.36,388,388)
        set_options(FaceType=1,Eyes=1,**dict.fromkeys(keys,0.))
        picture('ear',87,3,1.36,388,388)
        set_options(FaceType=0,Hair=1)
    elif mode=='angles':
        # Equal lighting and camera for far eyelashes on oblique views.
        set_options(Face=0,FaceType=1,Hair=7,Brows=1,Nose=1,Mouth=1,Ears=1)
        for i in (1,2,11):
            set_options(Eyes=i)
            for a in (-90,-80,-75,-43,43,75,80,90):
                picture(f'E{i:02}-yaw{a}',a,3.08,1.34,424,368)
        set_options(Hair=0,FaceType=5,Eyes=1)
        picture('F05',0,3.10,1.38,434,434)
        set_options(FaceType=0,Hair=1,Brows=2)
    elif mode=='weapons':
        set_options(Face=0,FaceType=0,Sword=True,Scabbard=True,Hair=3)
        for n,clip,t,a in ((3,'Walk',13,215),(3,'Walk',13,250),(3,'Sweep',26,215),
                           (24,'Cut',13,-131),(24,'Cut',14,-179),(24,'Cut',24,-131)):
            set_options(Hair=n,Costume=3 if n==24 else 0)
            rig.animation_data.action=B.data.actions[clip]
            rig.animation_data.action_slot=rig.animation_data.action.slots[0]
            sc.frame_set(t)
            picture(f'H{n:02}-{clip}-{t}-{a}',a,2.68,2.15,412,412,20)
        rig.animation_data.action=B.data.actions['Idle']
        rig.animation_data.action_slot=rig.animation_data.action.slots[0]
        sc.frame_set(0)
        set_options(Hair=1,Costume=0,Sword=False,Scabbard=False)
    elif mode=='gear':
        set_options(Face=1,FaceType=4,Eyes=7,Brows=5,Build=4,Height=106.,Hair=19,
                    Costume=5,Trinket=0,Quiver=True,Mask=True,Hat=True,Hood=True,Bag=True)
        picture('gear-back',163,2.22,4.65,435,565,21)
        picture('gear-hat',22,2.22,4.65,435,565,20)
        set_options(Hat=False,Sword=True,Scabbard=True)
        picture('gear-sword',163,2.22,4.65,435,565,21)
        picture('gear-hair',22,2.22,4.65,435,565,20)
        set_options(Face=0,FaceType=0,Eyes=1,Brows=2,Build=2,Height=100.,Hair=1,
                    Costume=0,Trinket=1,Quiver=False,Mask=False,Hood=False,Bag=False,
                    Sword=False,Scabbard=False)
    elif mode=='colors':
        for i in (0,1):
            set_options(FaceType=i,Hair=1 if i==0 else 16)
            for j in range(6):
                set_options(SkinTint=j%5,HairTint=j,IrisTint=j%5)
                picture(f'tint-{i}-{j}',0,3.20,2.12,336,370)
        set_options(FaceType=0,Hair=1,SkinTint=0,HairTint=0,IrisTint=0)
    elif mode=='motions':
        set_options(Face=0,FaceType=0,R9Gaze=True,Costume=0,Sword=True,Scabbard=True)
        for act,frame,angle in [('Idle',0,8),('Run',12,121),('Draw',9,42),('Sweep',38,68),('Cut',23,176)]:
            action=B.data.actions[act]
            rig.animation_data.action=action
            rig.animation_data.action_slot=action.slots[0]
            sc.frame_set(frame)
            for i in (6,10,11,12,19,20):
                set_options(Hair=i)
                picture(f'H{i:02}-{act}',angle,2.30,3.89,345,385,pitch=26)
        rig.animation_data.action=B.data.actions['Idle']
        rig.animation_data.action_slot=rig.animation_data.action.slots[0]
        sc.frame_set(0)
        set_options(Hair=1,R9Gaze=False,Sword=False,Scabbard=False)
    elif mode=='layers':
        import json
        table=json.loads(B.data.texts["D59 · 人族清单.json"].as_string())
        set_options(FaceType=1,Face=0,R9Gaze=False,Sword=False,Scabbard=False,Hat=False)
        for i in table['adapted']:
            for v in (0,1,2):
                set_options(Hair=i,Fringe=v,Hairpin=v)
                picture(f'H{i:02}-{v}{v}',0,3.17,1.96,412,460)
                picture(f'H{i:02}-{v}{v}-side',62,3.17,1.96,420,460,19)
        set_options(Hair=22,FaceType=5,Face=1,Fringe=0,Hairpin=0,Eyes=8,Ears=1)
        for a in (0,45,75,90,-90):picture(f'H22-ear-{a}',a,3.,1.42,355,355)
        set_options(FaceType=0,Face=0,Eyes=1,Hair=1,Sword=True,Scabbard=True,Costume=5)
        for i,motion,frames in ((15,'Cut',[13,15,20,23,25,26]),(17,'Cut',[13,15,20,23,25,26]),(19,'Sweep',[10,17,22])):
            set_options(Hair=i)
            action=B.data.actions[motion]
            rig.animation_data.action=action
            rig.animation_data.action_slot=action.slots[0]
            for j in frames:
                sc.frame_set(j)
                picture(f'H{i}-{motion}-{j}',-121 if i!=19 else 183,2.66 if i!=19 else 2.21,3.25,440,440,20)
        rig.animation_data.action=B.data.actions['Idle']
        rig.animation_data.action_slot=rig.animation_data.action.slots[0]
        sc.frame_set(0)
        set_options(Hair=1,Costume=0,Sword=False,Scabbard=False)
    elif mode=='body':
        set_options(Hair=1)
        for sex in (0,1):
            for i,h in enumerate((108,100,100,92,100),1):
                set_options(Face=sex,Build=i,Height=h)
                picture(f'type-{sex}-{i}',look=2.1,span=4.6,width=260,height=484)
    else: raise ValueError(mode)
print("Review complete",out)
