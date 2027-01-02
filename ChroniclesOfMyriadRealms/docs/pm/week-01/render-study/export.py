"""Export the active D53 walk for local timing. No changes are saved to the source file."""
from pathlib import Path
import bpy as b, json, struct
assert b.app.background
base=Path(__file__).resolve().parent
out=base.parents[3]/'.godot/testing/d56'
out.mkdir(exist_ok=True,parents=True)
b.ops.wm.open_mainfile(filepath=str(base.parent/'human-motion/Daqianlu-Human.blend'))
s=b.context.scene
rig=b.data.objects['Human']
a=b.data.actions['02 Walk']
rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
rig['Costume']=0;rig.update_tag()
s.frame_start=1;s.frame_end=53;s.frame_set(1)
b.ops.object.select_all(action='DESELECT')
rig.select_set(True)
meshes=[o for o in s.objects if o.type=='MESH' and o.name[:2] in ('00','10','20','70','80','81')]
assert len(meshes)==6
for ob in meshes:ob.select_set(True)
def export(key):
 p=out/(key+'.glb')
 b.ops.export_scene.gltf(filepath=str(p),export_format='GLB',use_selection=True,
     export_apply=True,export_materials='PLACEHOLDER' if key=='slots' else 'EXPORT',
     export_animation_mode='ACTIVE_ACTIONS',export_frame_range=True,export_force_sampling=True,
     export_all_influences=False,export_cameras=False,export_lights=False,
     export_vertex_color='ACTIVE' if key=='flat' else 'NONE')
 with p.open('rb') as f:
  f.seek(12);size=struct.unpack('<I',f.read(4))[0];f.seek(20);d=json.loads(f.read(size))
 prim=[j for m in d['meshes'] for j in m['primitives']]
 print('RESULT',key,len(d['skins']),len(d['animations']),len(d['meshes']),len(prim),
       sum(d['accessors'][v['indices']]['count'] for v in prim)//3,p.stat().st_size,prim[0]['attributes'])
 assert len(d['animations'])==1 and all('JOINTS_0' in q['attributes'] for q in prim)
export('slots')
mat=b.data.materials.new('Palette')
for ob in meshes:
 me=ob.data
 colors=me.color_attributes.new(name='Palette',type='BYTE_COLOR',domain='CORNER')
 me.color_attributes.active_color=colors
 for face in me.polygons:
  color=me.materials[face.material_index].diffuse_color
  for index in face.loop_indices:colors.data[index].color=color
  face.material_index=0
 me.materials.clear();me.materials.append(mat)
export('flat')

