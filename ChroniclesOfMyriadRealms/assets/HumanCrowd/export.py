"""D67 wardrobe assembly. Blender 5.3 in a fresh background process.
Run --factory-startup --background --disable-autoexec --python-exit-code 1 --python assets/HumanCrowd/export.py
Copies are evaluated before skinning, with live morph keys only on the master.
"""
from array import array
from pathlib import Path
import bpy
import hashlib
import json
from tempfile import TemporaryDirectory

OUT=Path(__file__).resolve().parent
MASTER=OUT.parent/'HumanWardrobe'/'Human-D67.blend'
ROBES=['RobeWhite','RobeJade','RobePlum','RobeWind','RobeNight','RobePine','RobeHerb','RobeRain','RobeGuard','RobeFerry']
ITEMS=['Body','MaleBinding','Pendant','Sachet','Sword','Scabbard']
CLIPS=['Idle','Walk','Run','Cut','Rise','Thrust','Sweep','Draw','Return']
STYLES='玉簪披发 中分直披 侧分披肩 半束高髻 低束散发 云鬓侧披 高马尾 低马尾 短束冲天 双高束 双低束 节束长尾 道髻 低盘髻 双环髻 飞天髻 偏云髻 螺髻 单长辫 双垂辫'.split()
PARAMS=dict(Face=0,FaceType=0,D65Face=1,D61Look=1,Hair=1,Fringe=0,Hairpin=0,
            Costume=0,Sword=False,Scabbard=False,Trinket=0,Hat=False,Mask=False,
            Hood=False,Bag=False,Quiver=False,BrowLink=True,R9Gaze=False,Build=2,
            Height=100.,Shoulders=0.,Hips=0.,Arms=0.,Legs=0.,Waist=0.,Chest=0.,
            HairTint=0,BrowTint=0,IrisTint=0,SkinTint=0)

def digest(blob):
    return hashlib.sha256(blob).hexdigest().upper()

def refresh(rig,**settings):
    for name,value in settings.items():rig[name]=type(rig[name])(value)
    rig.update_tag()
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()

def capture(source,label):
    obj=source.copy()
    obj.data=source.data.copy()
    obj.animation_data_clear()
    obj.name=label
    bpy.context.scene.collection.objects.link(obj)
    # Morph the rest coordinates, never the evaluated armature pose.
    if source.data.shape_keys:
        obj.shape_key_clear()
        mix=source.shape_key_add(name='D67 rest capture',from_mix=True)
        xyz=array('f',[0.])*(3*len(mix.data))
        mix.data.foreach_get('co',xyz)
        source.shape_key_remove(mix)
        obj.data.vertices.foreach_set('co',xyz)
        obj.data.update()
    return obj

def prepare(obj,mat):
    obj.animation_data_clear()
    for m in list(obj.modifiers):
        if m.type!='ARMATURE':obj.modifiers.remove(m)
    obj.hide_render=obj.hide_viewport=False
    obj.hide_set(False)
    mesh=obj.data
    if mesh.shape_keys:
        assert all(abs(k.value)<1.e-6 for k in mesh.shape_keys.key_blocks[1:]),obj.name
        obj.shape_key_clear()
    mesh.name='D67_'+obj.name
    col=mesh.color_attributes
    assert col.get('Palette') and col.active_color.name=='Palette',obj.name
    for p in mesh.polygons:p.material_index=0
    mesh.materials.clear()
    mesh.materials.append(mat)
    obj.select_set(True)
    xyz=array('f',[0.])*(3*len(mesh.vertices))
    mesh.vertices.foreach_get('co',xyz)
    return {'vertices':len(mesh.vertices),'rest_xyz_sha256':digest(xyz.tobytes()),
            'uv':bool(mesh.uv_layers),'joints':sorted({obj.vertex_groups[g.group].name
            for v in mesh.vertices for g in v.groups if g.weight>1.e-5})}

def export():
    assert bpy.app.background
    receipt={'master':MASTER.name,'blend':digest(MASTER.read_bytes()),
             'blender':bpy.app.version_string,'fixed':PARAMS,'parts':{},'faces':{},
             'hair':{},'robes':ROBES,'items':ITEMS}
    bpy.ops.wm.open_mainfile(filepath=str(MASTER),load_ui=False,use_scripts=False)
    rig=bpy.data.objects['Human']
    rig.animation_data.action=bpy.data.actions['Idle']
    rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    rig.data.pose_position='POSE'
    refresh(rig,**PARAMS)
    parts={}
    for sex,letter in enumerate('FM'):
        original=bpy.data.objects['Face'+letter]
        for n in range(1,8-sex):
            for look in range(1,5):
                refresh(rig,Face=sex,D65Face=n,D61Look=look)
                assert original.visible_get()
                live=original.evaluated_get(bpy.context.evaluated_depsgraph_get())
                keys=live.data.shape_keys.key_blocks
                assert [k.value for k in keys[1:5]]==[float(j==look) for j in range(1,5)]
                assert [k.value for k in keys[5:]]==[float(j==n) for j in range(1,8-sex)]
                key=f'{letter}{n:02}L{look}'
                receipt['faces'][key]={'shape':keys[n+4].name,'look':keys[look].name}
                parts[key]=capture(original,key)
    refresh(rig,**PARAMS)
    for i,style in enumerate(STYLES,1):
        original=next(o for o in bpy.data.objects if o.get('HairID')==i)
        refresh(rig,Hair=i)
        assert original.visible_get()
        key=f'Hair{i:02}'
        receipt['hair'][key]={'name':style,'source':original.name,'id':i}
        parts[key]=capture(original,key)
    refresh(rig,**PARAMS)
    for key in ROBES+ITEMS:parts[key]=bpy.data.objects[key]
    refresh(rig,Costume=9)
    body=parts['Body']
    assert body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks['渡川 · 腰下余量'].value==1
    parts['BodyFerry']=capture(body,'BodyFerry')
    receipt['body_by_robe']={'RobeFerry':'BodyFerry','default':'Body'}
    refresh(rig,**PARAMS)
    mat=bpy.data.materials.new('SilkPalette')
    mat.diffuse_color=(1,1,1,1)
    mat.roughness=.88
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for key,obj in parts.items():
        assert obj.name==key,(key,obj.name)
        receipt['parts'][key]=prepare(obj,mat)
    bpy.context.view_layer.update()
    assert {o.name for o in bpy.context.selected_objects}==set(parts)|{'Human'}
    for group in ('faces','hair'):
        assert len({receipt['parts'][n]['rest_xyz_sha256'] for n in receipt[group]})==len(receipt[group])
    fit=bpy.data.actions.get('Fit')
    if fit:bpy.data.actions.remove(fit)
    with TemporaryDirectory(prefix='.d67-',dir=OUT) as work:
        target=Path(work)/'Human.glb'
        bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
            export_apply=True,export_materials='EXPORT',export_animation_mode='ACTIONS',
            export_frame_range=False,export_force_sampling=True,export_all_influences=False,
            export_cameras=False,export_lights=False,export_texcoords=True,export_vertex_color='ACTIVE')
        blob=target.read_bytes()
        gltf=json.loads(blob[20:20+int.from_bytes(blob[12:16],'little')])
        assert len(gltf['skins'])==1 and len(gltf['skins'][0]['joints'])==74
        assert {n['name'] for n in gltf['nodes'] if 'mesh' in n}==set(parts)
        for node in gltf['nodes']:
            if 'mesh' not in node:continue
            assert node['skin']==0
            ps=gltf['meshes'][node['mesh']]['primitives']
            assert len(ps)==1
            p=ps[0]
            assert {'POSITION','NORMAL','COLOR_0','JOINTS_0','WEIGHTS_0'}<=set(p['attributes'])
            receipt['parts'][node['name']]['triangles']=gltf['accessors'][p['indices']]['count']//3
        receipt.update(glb=digest(blob),actions=[a['name'] for a in gltf['animations']],
            bytes=len(blob),bones=[gltf['nodes'][i]['name'] for i in gltf['skins'][0]['joints']])
        assert set(receipt['actions'])==set(CLIPS),receipt['actions']
        assert digest(MASTER.read_bytes())==receipt['blend']
        report=Path(work)/'receipt.json'
        report.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf8')
        target.replace(OUT/target.name)
        report.replace(OUT/report.name)
    print('D67',len(parts),'meshes',receipt['actions'],len(blob),receipt['glb'])
if __name__=='__main__':export()
