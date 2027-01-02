"""Export D60 base people, appearance samples and garments for the isolated Godot comparison.
Only changes the in-memory copy. The customizable master stays in Blender."""
from pathlib import Path
import sys, json, hashlib
import bpy as B

assert B.app.background
root=Path(__file__).resolve().parents[4]
args=sys.argv[sys.argv.index('--')+1:]
wrist='--wrist' in args
if wrist:args.remove('--wrist')
roster='--roster' in args
if roster:args.remove('--roster')
assert not (roster and wrist)
src=Path(args[0]).resolve() if args else root/'assets/HumanWardrobe/Human.blend'
dest=root/'.godot/testing/d59pm'/('roster' if roster else 'wrist' if wrist else 'capture')/'assets/HumanRealtime'
dest.mkdir(exist_ok=True,parents=True)
digest=hashlib.sha256(src.read_bytes()).hexdigest()
B.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
rig=B.data.objects['Human']
if 'R9Gaze' in rig:
    # HumanRig.LiftGaze already applies this correction inside the town.
    rig['R9Gaze']=False
    rig.update_tag()
robes=['RobeWhite','RobeJade','RobePlum','RobeWind','RobeNight','RobePine','RobeHerb','RobeRain','RobeGuard','RobeFerry']
always=['Body','FaceF','FaceM','HairLong','HairPony','Pendant','Sachet','Scabbard','Sword']
assert all(k in B.data.objects for k in always)
B.ops.object.select_all(action='DESELECT')
rig.select_set(True)
rig.data.pose_position='POSE'
rig.animation_data.action=B.data.actions['Idle']
rig.animation_data.action_slot=rig.animation_data.action.slots[0]
B.context.scene.frame_set(0)
looks=[]
extras=[]
profiles=[]
if 'FaceType' in rig and 'Portrait' in B.data.objects:
    from array import array
    def snapshot(obj,name):
        ob=obj.copy()
        ob.data=obj.data.copy()
        ob.name=name
        B.context.scene.collection.objects.link(ob)
        ob.animation_data_clear()
        if obj.data.shape_keys:
            ob.shape_key_clear()
            key=obj.shape_key_add(name='Audit',from_mix=True)
            co=array('f',[0.])*len(key.data)*3
            key.data.foreach_get('co',co)
            ob.data.vertices.foreach_set('co',co)
            obj.shape_key_remove(key)
            ob.data.update()
        extras.append(ob.name)
        return ob.name
    # Bake a small, opt-in selection of D58 identities as weighted meshes.
    # Keep the offsets from the body preset, but apply actor height only once.
    book=B.data.texts.get('D59 · 人族清单.json')
    presets=json.loads(book.as_string()).get('presets',[]) if book else []
    if roster:
        import runpy
        runpy.run_path(str(src.parent/'appearance/panel.py'),run_name='__main__')
        controls=json.loads(book.as_string())['choices']
        ops=B.ops.d59
        assert ops.original(sex=0,robe=0)=={'FINISHED'}
        rig['PartLocks']=''
        presets=[]
        for seed in range(2720,2744):
            rig['LookSeed']=seed
            assert ops.shuffle(next_seed=False)=={'FINISHED'}
            opts={k:rig[k] for k in controls}
            presets.append(dict(name=str(seed),options=opts))
        assert ops.original(sex=0,robe=0)=={'FINISHED'}
        rig['R9Gaze']=False
        rig.update_tag()
        B.context.view_layer.update()
    if len(presets)==6 and all(k in rig for k in ('Hat','Quiver','Hood','Mask','Bag')):
        # Three additional mounting comparisons outside the six saved presets.
        for ix,desc,change in [(1,'夜行 · 落帽',dict(Hood=True,Mask=False)),
                               (2,'猎户 · 箭袋',dict(Quiver=True)),
                               (0,'渡口 · 斗笠',dict(Hat=True,Costume=9,Trinket=0))]:
            presets.append(dict(name=desc,options=presets[ix]['options']|change))
    if wrist:
        base=presets[0]['options']|dict(Face=1,FaceType=0,Hair=7,Height=92.,Costume=0,Trinket=1,Sword=True,Scabbard=True)
        wide=base|dict(Build=5,Shoulders=1.,Chest=1.,Waist=1.,Hips=1.,Arms=1.,Legs=1.)
        presets=[dict(name='月白 · 匀称',options=base),dict(name='月白 · 丰厚上限',options=wide),dict(name='墨梅 · 丰厚上限',options=wide|dict(Costume=2))]
    if presets:
        nodes=[o for o in B.data.objects if o.type=='MESH']
        default={k:rig[k] for p in presets for k in p['options']}
        for ix,record in enumerate(presets,1):
            options=record['options']
            for k,val in (default|options).items():rig[k]=val
            rig.update_tag()
            B.context.view_layer.update()
            actual=[]
            for ob in nodes:
                if ob.hide_render:continue
                label='Hair' if ob.get('HairID') else 'Face' if ob.name=='Portrait' else 'Robe' if ob.name.startswith('Robe') else 'Part'
                new=snapshot(ob,f'{label}Sample{ix:02d}N{len(actual)}')
                actual.append((ob.name,new))
            assert len(actual)>=4 and any(name=='Body' for name,new in actual)
            profiles.append(dict(name=record['name'],height=rig['Height'],options=options,parts=actual))
        for k,val in default.items():rig[k]=val
        rig.update_tag()
        B.context.view_layer.update()
    for ob in list(B.data.objects):
        if ob.name in extras:continue
        index=ob.get('HairID',0)
        if index and index not in (1,7):
            ob.name=f'HairReview{index:02d}'
            extras.append(ob.name)
    assert sum(name.startswith('HairReview') for name in extras)==22
    # Freeze 12 varied combinations in rest space before skinning, including
    # both sexes. Source morph targets stay editable in the .blend.
    face=B.data.objects['Portrait']
    for i in range(12):
        preset=dict(FaceType=1+i%6,Face=i//6,Eyes=1+i,Brows=1+(i*3+1)%8,
                    Nose=1+i%4,Mouth=1+(i//2)%4,Ears=1+(i*3)%4)
        for k,v in preset.items():rig[k]=v
        rig.update_tag()
        B.context.view_layer.update()
        snapshot(face,f'FaceReview{i+1:02d}')
        looks.append(preset)
    rig['Face']=0;rig['FaceType']=0;rig.update_tag()
    B.context.view_layer.update()
mat=B.data.materials.new('SilkPalette');mat.diffuse_color=(1,1,1,1);mat.roughness=.88
meshes=[]
for k in always+robes+['MaleBinding']+extras:
    ob=B.data.objects.get(k)
    if not ob: continue
    ob.animation_data_clear()
    for mod in ob.modifiers:
        if mod.type=='NODES' and mod.name.startswith('衣冠 · 色泽'):
            # The audit uses the unmodified base palette, like an untinted preset.
            assert not any(rig.get(p,0) for p in ('SkinTint','HairTint','BrowTint','IrisTint'))
            mod.show_viewport=False
            mod.show_render=False
    ob.hide_viewport=False;ob.hide_render=False;ob.hide_set(False)
    ob.select_set(True)
    me=ob.data
    if me.shape_keys:
        assert all(abs(v.value)<.00001 for v in me.shape_keys.key_blocks[1:]),k
        ob.shape_key_clear()
    assert 'Palette' in me.color_attributes,k
    for f in me.polygons:f.material_index=0
    me.materials.clear()
    me.materials.append(mat)
    meshes.append(k)
B.context.view_layer.update()
assert set(o.name for o in B.context.selected_objects)==set(meshes+['Human'])
path=dest/'Human.glb'
B.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT',
    export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_all_influences=False,
    export_cameras=False,export_lights=False,export_texcoords=True,export_tangents=False,export_vertex_color='ACTIVE')
raw=path.read_bytes()
info=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
assert len(info['skins'])==1 and len(info['skins'][0]['joints'])==74
assert {'Idle','Walk','Run','Draw','Return','Cut','Thrust','Sweep','Rise'}<=set(a['name'] for a in info['animations'])
assert {a['name'] for a in info['nodes'] if 'mesh' in a}==set(meshes)
for m in info['meshes']:
    assert len(m['primitives'])==1
    assert {'POSITION','NORMAL','WEIGHTS_0','JOINTS_0','COLOR_0'}<=set(m['primitives'][0]['attributes'])
data=dict(blend=digest,glb=hashlib.sha256(raw).hexdigest(),meshes=meshes,robes=[k for k in robes if k in meshes],source=src.name)
data['looks']=looks
data['profiles']=profiles
(dest/'appearance.json').write_text(json.dumps(data,indent=2),encoding='utf8')
print(data)
