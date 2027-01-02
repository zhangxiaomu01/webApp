"""Integration module. Called after the clothes are weighted and painted."""
import bpy
from appearance import geometry, portrait, hair, body, palette

def install(ctx):
    rig=ctx["rig"]
    coll=bpy.data.collections.new("人族 · 面容与发式")
    bpy.context.scene.collection.children.link(coll)
    ctx["appearance_collection"]=coll
    ctx["appearance_material"]=geometry.make_palette()
    ctx["pal"].update(hair='473538',coal='392932',dark='2d232c',glow='916957',shine='c3976c',jade='388e76',gold='e2ae51',bronze='965831',wine='8e2324',cream='fff9ed',red='d84331',braid='785349',chestnut='5b4142')
    portrait.install(ctx)
    hair.install(ctx)
    body.install(ctx)
    palette.install(ctx)
    bpy.context.view_layer.update()

    # The optional panel is a plain, non-auto-running text block.
    from pathlib import Path
    import json
    geometry.prop(rig,"LookSeed",1701,1,999999,"按种子生成搭配，保留锁定的部位")
    labels={
        "Face":["女修","男修"],"FaceType":["原作"]+portrait.FACES,
        "Eyes":[""]+portrait.EYES,"Brows":[""]+portrait.BROWS,
        "Nose":[""]+portrait.NOSES,"Ears":[""]+portrait.EARS,
        "Mouth":[""]+portrait.MOUTHS,"Hair":hair.STYLES,
        "Build":[""]+body.TYPES,"Trinket":["不佩","玉佩","香囊"],
        "Costume":"月白 青玉 墨梅 逐风 藏夜 松岭 青囊 听雨 镇关 渡川".split()}
    robes=("RobeWhite","RobeJade","RobePlum","RobeWind","RobeNight","RobePine","RobeHerb","RobeRain","RobeGuard","RobeFerry")
    shape={k:v for k,v,_ in body.INPUTS}
    data=dict(choices=labels,robes=robes,face=list(portrait.FACIAL),body=list(shape),
              colors={k:v[0] for k,v in palette.DYES.items()},
              sliders={**portrait.FACIAL,**shape,"Height":"身高"})
    # D58 trial appearances are independent from the six original R9 thumbnails.
    # Indices below follow the face, eye, hair and garment catalogue numbers.
    data['hairDetails']=dict(Fringe=hair.FRINGES,Hairpin=hair.PINS)
    data['adapted']=hair.ADAPTED
    presets=[]
    for name,sex,f,e,b,h,height,shape,robe,charm,extra in [
        ('白芦津剑修',0,1,1,2,1,100,2,1,1,''),
        ('城南夜探客',0,6,8,7,9,96,3,5,0,'Mask'),
        ('山中猎户',1,4,7,5,19,106,4,6,0,''),
        ('行脚医',0,2,9,6,14,94,5,7,0,'Bag'),
        ('外门游侠',1,5,11,3,7,102,3,4,2,''),
        ('书院散修',1,3,4,1,8,108,1,8,1,'')]:
        opts={k:0. for k in data['sliders']}
        opts.update({k:0 for k in data['colors']})
        opts.update(Face=sex,FaceType=f,Eyes=e,Brows=b,Nose=1,Mouth=1,Ears=1,Hair=h,
                    Height=float(height),Build=shape,Costume=robe-1,Trinket=charm,Sword=False,
                    Scabbard=False,BrowLink=True,Fringe=0,Hairpin=0)
        for k in ('Mask','Hood','Hat','Quiver','Bag'):
            if k in rig:opts[k]=k==extra
        presets.append(dict(name=name,options=opts))
    data['presets']=presets
    b=bpy.data.texts.new("D59 · 人族清单.json")
    b.write(json.dumps(data,ensure_ascii=False,indent=2))
    panel=bpy.data.texts.new("大千录 · 衣冠面板.py")
    panel.write((Path(__file__).parent/"panel.py").read_text(encoding="utf-8"))
    panel.use_module=False
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="TEXT_EDITOR":area.spaces.active.text=panel


    # Mimic the game's gaze correction as an optional pose-space rotation.
    # The keyed actions and the rest skeleton remain untouched.
    import math
    rig['R9Gaze']=False
    rig.id_properties_ui('R9Gaze').update(description="俯视时抬眸 13°，抵消长发的大部分偏转")
    for bone,degrees in [('head',-13),('hair',13*.88)]:
        o=bpy.data.objects.new("D59 · sight · "+bone,None)
        coll.objects.link(o)
        o.empty_display_size=.001
        o.hide_select=True
        o.hide_render=True
        o.rotation_euler.x=math.radians(degrees)
        constraint=rig.pose.bones[bone].constraints.new('COPY_ROTATION')
        constraint.name='白芦津·抬眸'
        constraint.target=o
        constraint.owner_space='POSE'
        constraint.target_space='WORLD'
        constraint.mix_mode='BEFORE'
        geometry.driver(constraint,'influence',rig,'v',dict(v='R9Gaze'))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            from mathutils import Euler
            rv=area.spaces.active.region_3d
            rv.view_rotation=Euler((math.radians(52),0,0)).to_quaternion()
            rv.view_distance=5.13
            rv.view_location=(0,0,1.94)
            area.spaces.active.shading.light='FLAT'
            area.spaces.active.shading.color_type='VERTEX'
            area.spaces.active.overlay.show_overlays=False
    bpy.context.view_layer.update()
