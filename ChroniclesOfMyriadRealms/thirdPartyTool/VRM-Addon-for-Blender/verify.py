"""Independent VRM 1.0 import/export check. Only for a fresh background session."""
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy
import sys

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background process without an input file")
directory = Path(__file__).resolve().parent / "extensions" / "vrm"
if not any(Path(m.__file__).resolve().parent == directory for n,m in list(sys.modules.items())
           if n.startswith("bl_ext.") and n.endswith(".vrm") and getattr(m,"__file__",None)):
    raise RuntimeError("Expected project-local VRM add-on not loaded")

def clear_test_scene():
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def armature():
    arm, = [x for x in bpy.context.scene.objects if x.type == "ARMATURE"]
    return arm

clear_test_scene()
assert bpy.ops.icyp.make_basic_armature() == {"FINISHED"}
arm = armature()
extension = arm.data.vrm_addon_extension
extension.spec_version = "1.0"
meta = extension.vrm1.meta
meta.vrm_name = "Daqianlu probe"
meta.version = "1.0"
meta.authors.add().value = "Daqianlu"
hips = extension.vrm1.humanoid.human_bones.hips.node.bone_name
count = len(arm.data.bones)
assert hips and count > 0
bpy.ops.mesh.primitive_cube_add(size=.1, location=(0,0,1))
cube = bpy.context.object
cube.parent = arm
cube.modifiers.new("Rig","ARMATURE").object = arm
cube.vertex_groups.new(name=hips).add(list(range(len(cube.data.vertices))),1.0,"REPLACE")
mat = bpy.data.materials.new("Jade")
cube.data.materials.append(mat)
mat.vrm_addon_extension.mtoon1.enabled = True
mat.vrm_addon_extension.mtoon1.pbr_metallic_roughness.base_color_factor = (0.1,0.6,0.4,1.0)
with TemporaryDirectory(prefix="daqianlu-vrm-") as tmp:
    path = Path(tmp) / "probe.vrm"
    assert bpy.ops.export_scene.vrm(filepath=str(path),ignore_warning=True,
        armature_object_name=arm.name,use_addon_preferences=False) == {"FINISHED"}
    print("Exported VRM",path.stat().st_size,"bytes")
    clear_test_scene()
    assert bpy.ops.import_scene.vrm(filepath=str(path),use_addon_preferences=False) == {"FINISHED"}
    result = armature()
    ext = result.data.vrm_addon_extension
    assert ext.spec_version == "1.0" and ext.vrm1.meta.vrm_name == "Daqianlu probe"
    assert len(result.data.bones) == count and ext.vrm1.humanoid.human_bones.hips.node.bone_name
    mesh, = [x for x in bpy.context.scene.objects if x.type == "MESH"]
    assert mesh.find_armature() == result and len(mesh.vertex_groups)
    assert mesh.data.materials[0].vrm_addon_extension.mtoon1.enabled
    print("VRM 1.0 round trip OK:",count,"bones, humanoid mapping, bound mesh, MToon, metadata")
