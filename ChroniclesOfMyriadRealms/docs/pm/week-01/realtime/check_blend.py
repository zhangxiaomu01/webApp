"""Open Human.blend in background only, verify all 36 combinations in memory."""
import bpy
import itertools
from pathlib import Path
assert bpy.app.background and Path(bpy.data.filepath).name == 'Human.blend'
assert not bpy.data.libraries
rig, = [obj for obj in bpy.context.scene.objects if obj.type == 'ARMATURE']
parts={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
axes={'Face':['FaceF','FaceM'],'Hair':['HairLong','HairPony'],
      'Costume':['RobeWhite','RobeJade','RobePlum'],'Trinket':[None,'Pendant','Sachet']}
assert len(rig.data.bones)==74 and len(parts)==12
assert {'Idle','Walk','Run','Draw','Return','Cut','Rise','Thrust','Sweep'} <= set(bpy.data.actions.keys()), list(bpy.data.actions.keys())
print('Blender',bpy.app.version_string,'Bones',len(rig.data.bones),'Meshes',len(parts),'Clips',len(bpy.data.actions))
def validate(expected):
    rig.update_tag()
    bpy.context.view_layer.update()
    for attr in ['hide_viewport','hide_render']:
        visible={k for k,p in parts.items() if not getattr(p,attr)}
        assert visible==expected,(attr, visible, expected)
count=0
for choices in itertools.product(*(range(len(seq)) for seq in axes.values())):
    expected={'Body','Sword','Scabbard'}
    for k,v in zip(axes,choices):
        rig[k]=v
        if axes[k][v]:expected.add(axes[k][v])
    validate(expected)
    count+=1
for part in ('Sword','Scabbard'):
    rig[part]=False
    expected.remove(part)
    validate(expected)
print(count,'looks in both viewport and render. Weapon and scabbard toggles passed. File not saved.')
