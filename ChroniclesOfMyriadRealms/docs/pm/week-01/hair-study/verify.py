"""Run with blender -b --factory-startup --python-exit-code 2 -P verify.py."""
import bpy as B
from pathlib import Path
if not B.app.background:raise RuntimeError("Use background mode.")
D=Path(__file__).resolve().parent
assert not any('vrm' in addon.module.lower() for addon in B.context.preferences.addons)
B.ops.wm.open_mainfile(filepath=str(D/'Bai.blend'))
s=B.context.scene
files=[i.filepath for i in B.data.images if i.source=='FILE' and i.users]
print('images',files,'linked libraries',list(B.data.libraries),'armatures',list(B.data.armatures))
assert not files and not B.data.libraries and not B.data.armatures
assert any(o.name.startswith('Hair cap') for o in s.objects)
assert all(o.name!='Bai • Hair' for o in s.objects)
hands,=[o for o in s.objects if o.name.startswith('Bai • Body')]
assert len(hands.data.vertices)>1500 and all(k in hands for k in ('left_wrist','right_wrist'))
s.render.filepath=str(D/'Bai.png')
B.ops.render.render(write_still=True)

