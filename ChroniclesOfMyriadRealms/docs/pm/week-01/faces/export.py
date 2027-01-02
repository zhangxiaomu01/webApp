"""Bake comparison faces without changing either source .blend file.
Run in Blender background mode after inspecting the close-up renders.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
from array import array

import bpy as b

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MASTER = ROOT / "assets/HumanWardrobe/Human-D65.blend"
OUT = ROOT / ".godot/testing/d65pm/assets/HumanRealtime"
PARAMS = dict(FaceType=0, D61Look=1, Hair=13, Fringe=1, Hairpin=1,
              Costume=0, Sword=False, Scabbard=False, Trinket=0, Hat=False,
              Mask=False, Hood=False, Bag=False, Quiver=False, BrowLink=True,
              R9Gaze=False, Build=2, Height=100.0, Shoulders=0.0,
              Hips=0.0, Arms=0.0, Legs=0.0, Waist=0.0, Chest=0.0,
              HairTint=0, BrowTint=0, IrisTint=0, SkinTint=0)
PARTS = ('Body', 'HairLong', 'HairPony', 'RobeWhite', 'RobeJade', 'RobePlum',
         'MaleBinding', 'Pendant', 'Sachet', 'Sword', 'Scabbard')


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def activate(rig, sex, index):
    rig['Face'] = sex
    rig['D65Face'] = index
    rig.update_tag()
    b.context.scene.frame_set(0)
    b.context.view_layer.update()
    assert rig['Face'] == sex and rig['D65Face'] == index
    assert all(rig[k] == v for k, v in PARAMS.items())
    obj = b.data.objects[['FaceF', 'FaceM'][sex]]
    assert not obj.hide_render and obj.visible_get()
    keys = obj.evaluated_get(b.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks
    assert keys[1].value == 1 and all(k.value == 0 for k in keys[2:5])
    return obj


def face_copy(obj):
    # Capture shape keys in rest space. Do not sample a posed surface and bind twice.
    clone = obj.copy()
    clone.data = obj.data.copy()
    clone.animation_data_clear()
    b.context.scene.collection.objects.link(clone)
    clone.shape_key_clear()
    key = obj.shape_key_add(name='Preview mix', from_mix=True)
    xyz = array('f', [0.0]) * (len(key.data) * 3)
    key.data.foreach_get('co', xyz)
    obj.shape_key_remove(key)
    clone.data.vertices.foreach_set('co', xyz)
    clone.data.update()
    return clone, digest(xyz.tobytes())


def hair_copy(obj):
    # Hair 13 uses two geometry nodes to expose the forehead and remove the pin.
    # Apply just those edits in rest space and keep the original vertex groups.
    assert not obj.hide_render and obj['HairID'] == 13
    skin = next(mod for mod in obj.modifiers if mod.type == 'ARMATURE')
    assert [mod.show_viewport for mod in obj.modifiers[:2]] == [True, True]
    skin.show_viewport = False
    b.context.view_layer.update()
    graph = b.context.evaluated_depsgraph_get()
    live = obj.evaluated_get(graph)
    mesh = b.data.meshes.new_from_object(live, preserve_all_data_layers=True, depsgraph=graph)
    assert 0 < len(mesh.vertices) < len(obj.data.vertices)
    clone = obj.copy()
    clone.data = mesh
    clone.animation_data_clear()
    b.context.scene.collection.objects.link(clone)
    for m in list(clone.modifiers):
        if m.type == 'ARMATURE':
            m.show_viewport = m.show_render = True
        else:
            clone.modifiers.remove(m)
    assert all(sum(g.weight for g in v.groups) > .99 for v in mesh.vertices)
    return clone


def run():
    assert b.app.background
    args = argparse.ArgumentParser()
    args.add_argument('--master', type=Path, default=MASTER)
    source = args.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []).master.resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {'master': source.name, 'blend': digest(source.read_bytes()), 'fixed': PARAMS,
            'blender': b.app.version_string, 'heads': {}}
    b.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    rig = b.data.objects['Human']
    assert 'D65Face' in rig
    for k, value in PARAMS.items():
        assert k in rig
        rig[k] = value
    rig.animation_data.action = b.data.actions['Idle']
    rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    b.ops.object.select_all(action='DESELECT')
    selected = {}
    for sex, prefix in enumerate(('F', 'M')):
        for idx in range(8 - sex):
            obj = activate(rig, sex, idx)
            label = 'Face' + prefix + (f'{idx:02}' if idx else '')
            selected[label], checksum = face_copy(obj)
            meta['heads'][label] = checksum
    assert len(set(meta['heads'].values())) == 15
    activate(rig, 0, 1)
    hair = next(o for o in b.data.objects if o.get('HairID') == 13)
    selected['HairH13'] = hair_copy(hair)
    meta['hairVertices'] = len(selected['HairH13'].data.vertices)
    for part in PARTS:
        selected[part] = b.data.objects[part]
    mat = b.data.materials.new('SilkPalette')
    mat.diffuse_color = (1, 1, 1, 1)
    mat.roughness = .88
    b.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for label, obj in selected.items():
        if obj.name != label:
            if label in b.data.objects:
                b.data.objects[label].name = 'Unused' + label
            obj.name = label
        obj.animation_data_clear()
        for m in obj.modifiers:
            if m.type == 'NODES':
                m.show_viewport = m.show_render = False
        obj.hide_render = obj.hide_viewport = False
        obj.hide_set(False)
        obj.select_set(True)
        me = obj.data
        if me.shape_keys:
            assert all(abs(k.value) < 1.e-6 for k in me.shape_keys.key_blocks[1:]), label
            obj.shape_key_clear()
        assert 'Palette' in me.color_attributes, label
        for p in me.polygons:
            p.material_index = 0
        me.materials.clear()
        me.materials.append(mat)
    b.context.view_layer.update()
    assert {o.name for o in b.context.selected_objects} == set(selected) | {'Human'}
    glb = OUT / 'Human.glb'
    b.ops.export_scene.gltf(
        filepath=str(glb), export_format='GLB', use_selection=True, export_apply=True,
        export_materials='EXPORT', export_animation_mode='ACTIONS', export_frame_range=False,
        export_force_sampling=True, export_all_influences=False, export_cameras=False,
        export_lights=False, export_texcoords=True, export_vertex_color='ACTIVE')
    raw = glb.read_bytes()
    obj = json.loads(raw[20:20 + int.from_bytes(raw[12:16], 'little')])
    assert len(obj['skins']) == 1 and len(obj['skins'][0]['joints']) == 74
    assert {n['name'] for n in obj['nodes'] if 'mesh' in n} == set(selected)
    assert all(n.get('skin') == 0 for n in obj['nodes'] if 'mesh' in n)
    assert all(len(m['primitives']) == 1 and {'COLOR_0','POSITION','JOINTS_0','WEIGHTS_0'} <=
               set(m['primitives'][0]['attributes']) for m in obj['meshes'])
    meta['actions'] = sorted(a['name'] for a in obj['animations'])
    assert {'Idle','Walk','Cut','Rise','Thrust','Sweep','Run','Draw','Return'} <= set(meta['actions'])
    assert digest(source.read_bytes()) == meta['blend']
    meta['glb'] = digest(raw)
    (OUT / 'receipt.json').write_text(json.dumps(meta, indent=2), encoding='utf8')
    print('D65 baked', meta['glb'], 'from', meta['blend'])


if __name__ == '__main__':
    run()
