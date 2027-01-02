"""Use inside background Blender after loading the .blend and the optional panel."""
import bpy as b
from pathlib import Path
import json

rig=b.data.objects["Human"]
scene=b.context.scene
book=json.loads(b.data.texts["D59 · 人族清单.json"].as_string())
ops=b.ops.d59

def select(prop,value):
    assert ops.choose(prop=prop,value=value)=={'FINISHED'}
    b.context.view_layer.update()
    assert rig[prop]==value

def check():
    for obj in b.data.objects:
        if obj.animation_data:
            for d in obj.animation_data.drivers:
                assert d.driver.is_valid,(obj.name,d.data_path,d.driver.expression)
                assert d.driver.is_simple_expression,(obj.name,d.data_path,d.driver.expression)
    for data in b.data.shape_keys:
        if data.animation_data:
            for d in data.animation_data.drivers:
                assert d.driver.is_valid,(data.name,d.data_path,d.driver.expression)
                assert d.driver.is_simple_expression,(data.name,d.data_path,d.driver.expression)
for choice in range(25):
    select("Hair",choice)
    visible=[o.get("HairID") for o in b.data.objects if o.get("HairID") and not o.hide_render]
    assert visible==([choice] if choice else [])
for choice in range(7):
    select("FaceType",choice)
    assert b.data.objects['Portrait'].hide_render==(choice==0)
    assert b.data.objects['FaceF'].hide_viewport==(choice!=0)
for name in ('Eyes','Brows','Nose','Mouth','Ears','Build'):
    for val in range(1,len(book["choices"][name])):
        select(name,val)
for identifier in book["sliders"]:
    rig[identifier]=(-.83 if identifier!="Height" else 93.)
    assert ops.reset(prop=identifier)=={"FINISHED"}
    assert rig[identifier]==(0 if identifier!="Height" else 100)
for k in ["Draw","Cut","Run","Walk","Sweep","Thrust","Rise","Return","Idle"]:
    assert ops.action(action=k)=={'FINISHED'}
    assert rig.animation_data.action.name==k and rig.animation_data.action_slot is not None
    assert scene.frame_end>5
    if k in ('Idle','Run','Walk'):
        assert scene.frame_end==(35 if k=='Run' else 51)
    else:
        assert scene.frame_end==int(b.data.actions[k].frame_range[1])
if 'Fit' in b.data.actions:
    assert ops.action(action='Fit')=={'FINISHED'}
    assert scene.frame_end==0
    ops.action(action='Idle')
select("Hair",20)
ops.lock(prop="Hair")
assert ops.shuffle(next_seed=True)=={'FINISHED'} and rig['Hair']==20
snapshot=tuple(rig[k] for k in book["choices"])
ops.shuffle(next_seed=False)
assert snapshot==tuple(rig[k] for k in book["choices"])
ops.lock(prop="Hair")
for choice in range(6):
    sex=choice//3; robe=choice%3
    ops.original(sex=sex,robe=robe)
    b.context.view_layer.update()
    assert rig["FaceType"]==0 and rig["Face"]==sex and rig["Hair"]==(1,7)[sex]
    assert rig["Costume"]==robe and rig["Trinket"]==((1,0,2)[robe] if sex else 1)
    assert all(abs(v-1)<1e-6 for v in rig.scale)
    assert not b.data.objects[('FaceF','FaceM')[sex]].hide_render
    assert not b.data.objects[('HairLong','HairPony')[sex]].hide_render
    check()
if "Hood" in rig and "Hat" in rig:
    select('Hair',16)
    rig["Hat"]=rig["Hood"]=True
    rig.update_tag();b.context.view_layer.update()
    def shown():
        return [obj.get('HairID') for obj in b.data.objects if obj.get('HairID') and not obj.hide_render]
    assert shown()==[8] and rig["Hair"]==16
    assert ops.clear_conflict(item='Hair')=={'FINISHED'}
    assert shown()==[16] and rig["Hair"]==16 and rig["Hood"] and not rig["Hat"]
    rig["Quiver"]=True
    assert ops.clear_conflict(item='Quiver')=={'FINISHED'}
    assert rig["Quiver"] and not rig["Sword"] and not rig["Scabbard"]
    ops.original(sex=0)
    assert rig['Sword'] and rig['Scabbard'] and not rig['Quiver']
    print("Accessory control priority checks passed.")
    from itertools import product
    parts=('Mask','Hood','Hat','Quiver','Bag','Sword','Scabbard')
    for n,bits in enumerate(product((False,True),repeat=len(parts))):
        expected=dict(zip(parts,bits))
        for k,v in expected.items():rig[k]=v
        expected['Quiver'] &= not (expected['Sword'] or expected['Scabbard'])
        rig['Hair']=n%25
        rig.update_tag()
        b.context.view_layer.update()
        assert shown()==([8 if expected['Hat'] else n%25] if n%25 else [])
        for k,v in expected.items():
            obj=b.data.objects[k]
            assert obj.visible_get()==v and obj.hide_render!=v,(n,k,v)
    ops.original(sex=0)
    print("All 128 accessory combinations passed with scripts disabled.")
    if any(o.data.shape_keys for o in b.data.objects if o.get('HairID')):
        sweep={1,2,3,4,5,7,8,10,11,12,19}
        for obj in b.data.objects:
            n=obj.get('HairID',0)
            if not n:continue
            keyset=obj.data.shape_keys
            assert bool(keyset)==(n in sweep),(n,keyset)
            if not keyset:continue
            rig['Hair']=n
            for q,s,c in ((False,False,False),(True,False,False),(True,True,False),(True,False,True)):
                rig['Quiver']=q
                rig['Sword']=s
                rig['Scabbard']=c
                rig.update_tag()
                b.context.view_layer.update()
                assert keyset.key_blocks['背箭 · 拢发'].value==int(q and not (s or c))
        ops.original(sex=0)
        print("Quiver routing and original-hair restoration passed.")
if 'presets' in book:
    assert len(book['presets'])==6
    ops.action(action='Sweep')
    scene.frame_set(18)
    for i,entry in enumerate(book['presets']):
        assert ops.trial(slot=i)=={'FINISHED'}
        assert (rig["Face"],rig["FaceType"],rig["Eyes"],rig["Hair"],rig["Build"],rig["Costume"],rig["Trinket"])==[
          (0,1,1,1,2,0,1),(0,6,8,9,3,4,0),(1,4,7,19,4,5,0),
          (0,2,9,14,5,6,0),(1,5,11,7,3,3,2),(1,3,4,8,1,7,1)][i]
        assert all(rig[k]==v for k,v in entry['options'].items())
        assert not rig["Sword"] and not rig["Scabbard"]
        assert rig.animation_data.action.name=='Sweep' and scene.frame_current==18
        if "Mask" in rig:
            assert rig["Mask"]==(i==1) and rig["Bag"]==(i==3)
    print("D58 six trials passed.")
ops.original(sex=0)
ops.action(action='Idle')
check()
assert not b.data.texts["大千录 · 衣冠面板.py"].use_module
print("D59 PANEL PASS: hair, face, controls, actions, lock, seed, R9 presets, simple drivers.")
