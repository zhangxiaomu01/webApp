"""Blender 5.3 background regression, using an isolated round-trip file."""
from array import array
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory
import hashlib
import runpy
import sys
import bpy as b

ROOT = Path(__file__).resolve().parents[3]
TEMP = ROOT / ".godot/testing/d65tech"
TEMP.mkdir(parents=True, exist_ok=True)
assert b.app.background
mock = "--mock" in sys.argv
if mock:
    assert "D65Face" not in b.data.objects["Human"]
    b.data.objects["Human"]["D65Face"] = 1
    runpy.run_path(str(Path(__file__).with_name("panel_d65.py")), run_name="__main__")

ops = b.ops.d59
r = b.data.objects["Human"]
assert r["FaceType"] == 0 and r["D61Look"] == 1
assert not hasattr(b.types, "D59_PT_face") and not hasattr(b.types, "D59_PT_trials")
assert "trial" not in dir(ops)
for prop, value in (("FaceType", 2), ("Eyes", 4), ("D61Look", 2), ("D65Face", -1), ("Face", 2)):
    assert ops.choose(prop=prop, value=value) == {"CANCELLED"}


class Buttons:
    def __init__(self):
        self.options = []

    def row(self, **kwargs):
        return self

    box = grid_flow = row

    def label(self, *args, **kwargs):
        pass

    separator = prop = label

    def operator(self, name, **kwargs):
        op = SimpleNamespace(operator=name, **kwargs)
        self.options.append(op)
        return op


def change(prop, value):
    assert ops.choose(prop=prop, value=value) == {"FINISHED"}
    assert r[prop] == value and r["FaceType"] == 0 and r["D61Look"] == 1
    assert 0 <= r["D65Face"] <= 7 - r["Face"]


def sample():
    ob = b.data.objects[("FaceF", "FaceM")[r["Face"]]]
    assert ob.visible_get() and not ob.hide_render and b.data.objects["Portrait"].hide_render
    dg = b.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).data
    a = array("f", [0.0]) * (3 * len(me.vertices))
    me.vertices.foreach_get("co", a)
    if not mock:
        keys = [k.value for k in ob.data.shape_keys.key_blocks if k.name.startswith("D65")]
        assert keys == [int(i == r["D65Face"]) for i in range(1, 8-r["Face"])], keys
    return hashlib.sha256(a.tobytes()).hexdigest()


def standard():
    identity = r["Face"], r["D65Face"]
    assert b.ops.d65.standard() == {"FINISHED"}
    assert identity == (r["Face"], r["D65Face"])
    expected = dict(Hair=13, Fringe=1, Hairpin=1, FaceType=0, D61Look=1, Costume=0,
                    Build=2, Height=100., BrowLink=True)
    for k in ("Trinket Sword Scabbard Bag Quiver Mask Hood Hat R9Gaze SkinTint IrisTint HairTint "
              "BrowTint Shoulders Chest Waist Hips Arms Legs").split():
        expected[k] = 0
    assert all(r[k] == v for k,v in expected.items()), {k:r[k] for k,v in expected.items() if r[k]!=v}
    assert r.animation_data.action.name == "Idle" and b.context.scene.frame_current == 0


for sex in range(2):
    change("Face", sex)
    standard()
    ui = Buttons()
    for panel in ("main", "hair", "color", "wear", "body", "motion", "random"):
        getattr(b.types, "D59_PT_" + panel).draw(SimpleNamespace(layout=ui), b.context)
    buttons = [op for op in ui.options if op.operator == "d59.choose"]
    assert sorted(op.value for op in buttons if op.prop == "D65Face") == list(range(8-sex))
    assert all(op.prop not in ("D61Look", "FaceType", "Eyes", "Mouth", "Ears", "Brows") for op in buttons)
    results = {}
    for number in range(8-sex):
        change("D65Face", number)
        results[number] = sample()
    if not mock:
        assert len(set(results.values())) == 8-sex
    for number in reversed(range(8-sex)):
        change("D65Face", number)
        assert sample() == results[number]

change("Face", 0)
change("D65Face", 7)
change("Face", 1)
assert r["D65Face"] == 1
assert ops.choose(prop="D65Face", value=7) == {"CANCELLED"} and r["D65Face"] == 1
if not mock:
    # A raw custom-property edit bypasses the operator. The male driver must still show M01.
    ref = sample()
    r["D65Face"] = 7
    r.update_tag()
    b.context.view_layer.update()
    keys = [k.value for k in b.data.objects["FaceM"].data.shape_keys.key_blocks if k.name.startswith("D65")]
    assert keys == [1, 0, 0, 0, 0, 0]
    change("D65Face", 1)
    assert ref == sample()

r["PartLocks"] = ""
seen = set()
fields = ("Face", "D65Face", "Hair", "Build", "Costume", "Trinket")
for seed in range(2700, 2828):
    r["LookSeed"] = seed
    assert ops.shuffle(next_seed=False) == {"FINISHED"}
    first = tuple(r[k] for k in fields)
    assert 1 <= r["D65Face"] <= 7-r["Face"]
    seen.add(first[:2])
    assert ops.shuffle(next_seed=False) == {"FINISHED"}
    assert tuple(r[k] for k in fields) == first
assert len(seen) == 13
change("Face", 0)
change("D65Face", 7)
assert ops.lock(prop="D65Face") == {"FINISHED"}
r["LookSeed"] = 999999
for i in range(24):
    assert ops.shuffle(next_seed=True) == {"FINISHED"}
    assert (r["Face"], r["D65Face"], r["LookSeed"]) == (0, 7, i+1)
assert ops.lock(prop="D65Face") == {"FINISHED"}
assert ops.lock(prop="Face") == {"FINISHED"}
pool = set()
for _ in range(64):
    assert ops.shuffle(next_seed=True) == {"FINISHED"}
    assert r["Face"] == 0
    pool.add(r["D65Face"])
assert pool == set(range(1, 8))

for clip in ("Fit", "Idle", "Walk", "Run", "Draw", "Cut", "Rise", "Thrust", "Return", "Sweep"):
    assert ops.action(action=clip) == {"FINISHED"}
b.context.scene.frame_set(18)
change("D65Face", 7)
assert ops.original(sex=1, robe=1) == {"FINISHED"}
assert r["D65Face"] == 1
for k, v in (("D65Face", 6), ("Costume", 9), ("Hair", 4), ("Hairpin", 2), ("Fringe", 2),
             ("HairTint", 2), ("SkinTint", 3), ("Build", 5), ("Trinket", 2)):
    change(k, v)
assert r.animation_data.action.name == "Sweep" and b.context.scene.frame_current == 18
for k in ("Mask", "Hood", "Bag", "Quiver", "Hat", "R9Gaze"):
    r[k] = True
r["Chest"], r["Height"] = .75, 97.
standard()
change("Face", 0)
change("D65Face", 7)
ops.lock(prop="D65Face")
ops.action(action="Cut")
b.context.scene.frame_set(19)
fingerprint = sample()
with TemporaryDirectory(prefix="roundtrip-", dir=TEMP) as d:
    path = str(Path(d)/"Copy.blend")
    assert b.ops.wm.save_as_mainfile(filepath=path, copy=True, compress=True) == {"FINISHED"}
    b.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    r = b.data.objects["Human"]
    assert (r["Face"], r["D65Face"], r["D61Look"], r["FaceType"]) == (0, 7, 1, 0)
    assert b.context.scene.frame_current == 19 and r.animation_data.action.name == "Cut"
    assert "D65Face" in r["PartLocks"].split() and fingerprint == sample()
    assert ops.shuffle(next_seed=True) == {"FINISHED"} and r["D65Face"] == 7
    change("Face", 1)
    assert r["D65Face"] == 1
print("D65 PASS", "mock controls" if mock else "evaluated meshes", "13 faces, 128 seeds, locks, standard, save/reopen")
