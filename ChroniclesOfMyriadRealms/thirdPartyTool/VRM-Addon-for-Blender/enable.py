"""Configure the project-local Blender extension repository. Run in background."""
from pathlib import Path
import bpy
import sys
import shutil
import tomllib
import hashlib
import zipfile
import importlib
import addon_utils
import time

if not bpy.app.background:
    raise RuntimeError("Run through setup.ps1 with Blender closed")
base = Path(__file__).resolve().parent
directory = base / "extensions"
target = directory / "vrm"
archive = base / "VRM_Addon_for_Blender-Extension-4_10_8.zip"
digest = "46ed8b2aa6d1fadb7dc6e22b43959fef28561b97241cb822835558d8f4a93f3b"
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise RuntimeError("Unexpected VRM distribution checksum")
with zipfile.ZipFile(archive) as z:
    expected = {name for name in z.namelist() if not name.endswith("/")}
    actual = {p.relative_to(target).as_posix() for p in target.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts}
    if actual != expected or any((target / name).read_bytes() != z.read(name) for name in expected):
        raise RuntimeError("Local extension files differ from the pinned release")
manifest = tomllib.loads((target / "blender_manifest.toml").read_text(encoding="utf8"))
low, high = [tuple(map(int,manifest[k].split("."))) for k in ("blender_version_min","blender_version_max")]
if not low <= bpy.app.version < high:
    raise RuntimeError("Blender version outside the extension manifest range")

prefs = bpy.context.preferences
repos = prefs.extensions.repos
repo = next((r for r in repos if r.directory and Path(r.directory).resolve() == directory), None)
previous = set(prefs.addons.keys())
for r in repos:
    if r != repo and r.directory and (Path(r.directory)/"vrm"/"blender_manifest.toml").exists():
        raise RuntimeError("Another VRM installation exists in " + r.directory)
if repo is None:
    if any(r.name == "Daqianlu" for r in repos):
        raise RuntimeError("Daqianlu repo already registered elsewhere")
    if bpy.ops.preferences.extension_repo_add(name="Daqianlu",type="LOCAL",
            use_custom_directory=True,custom_directory=str(directory)) != {"FINISHED"}:
        raise RuntimeError("Could not register local extension repository")
    repo = next(r for r in repos if r.directory and Path(r.directory).resolve() == directory)
module = "bl_ext." + repo.module + ".vrm"
print("VRM repository:",repo.module,repo.directory)
if not repo.enabled:
    repo.enabled = True
if not addon_utils.check(module)[1]:
    if bpy.ops.preferences.addon_enable(module=module) != {"FINISHED"}:
        raise RuntimeError("VRM could not be enabled")
loaded = importlib.import_module(module)
if Path(loaded.__file__).resolve().parent != target or not addon_utils.check(module)[1]:
    raise RuntimeError("VRM loaded from unexpected location")
if not previous.issubset(set(prefs.addons.keys())):
    raise RuntimeError("Existing add-ons must remain enabled")
for op in (bpy.ops.import_scene.vrm, bpy.ops.export_scene.vrm):
    print(op.get_rna_type().identifier)
print("VRM",manifest["version"],"loaded from",loaded.__file__)
if "--save" in sys.argv and module not in previous:
    config = Path(bpy.utils.user_resource("CONFIG"))
    src = config / "userpref.blend"
    if src.exists():
        backup = config / ("userpref.before-daqianlu-vrm-" + time.strftime("%Y%m%d-%H%M%S") + ".blend")
        if backup.exists():
            raise FileExistsError(backup)
        shutil.copy2(src, backup)
        print("Backed up",backup)
    if bpy.ops.wm.save_userpref() != {"FINISHED"}:
        raise RuntimeError("Could not save preferences")
