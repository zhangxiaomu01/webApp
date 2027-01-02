import bpy as B
from pathlib import Path
D=Path(__file__).resolve().parent
cache=D.parents[3]/'.godot/testing/d50'
cache.mkdir(exist_ok=True,parents=True)
for o in list(B.data.objects):B.data.objects.remove(o,do_unlink=True)
for name in ('Bai','Qing'):
 old=set(B.data.objects)
 assert 'FINISHED' in B.ops.import_scene.vrm(filepath=str(D/(name+'.vrm')),use_addon_preferences=False,enable_mtoon_outline_preview=False)
 B.context.view_layer.update()
 for o in set(B.data.objects)-old:
  o['source_id']=name
  if o.type=='ARMATURE':
   print(name,o.name,len(o.data.bones))
   for b in o.data.bones:
    if b.name.endswith(('Neck','Head','UpperArm','LowerArm','Hand','Thumb1','LeftEye','_Eye')):print(b.name,o.matrix_world@b.head_local)
  if o.type=='MESH':
   print(o.name,len(o.data.vertices),o.matrix_world, [s.name for s in o.material_slots])
   for i,m in enumerate(o.data.materials):
    ids={v for p in o.data.polygons if p.material_index==i for v in p.vertices}
    xyz=[o.matrix_world@o.data.vertices[v].co for v in ids]
    mat=m.vrm_addon_extension.mtoon1
    pbr=mat.pbr_metallic_roughness
    print(m.name,mat.alpha_mode,pbr.base_color_texture.index.source.name if pbr.base_color_texture.index.source else None,list(round(c,3) for c in pbr.base_color_factor),[tuple(round(f(c),3) for f in (min,max)) for c in zip(*xyz)])
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(cache/'import.blend'),compress=False)
