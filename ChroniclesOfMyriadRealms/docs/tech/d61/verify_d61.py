"""Run on a disposable background session. Never save the scene."""
from pathlib import Path
from array import array
import bpy
import runpy
import sys
from types import SimpleNamespace

assert bpy.app.background
rig = bpy.data.objects["Human"]
smoke = "--mock-d61" in sys.argv
if smoke:
    assert "D61Look" not in rig
    rig["D61Look"] = 1
    rig["FaceType"] = 3
    runpy.run_path(str(Path(__file__).with_name("panel_d61.py")), run_name="__main__")
ops = bpy.ops.d59
scene = bpy.context.scene
assert rig["FaceType"] == 0 and rig["D61Look"] == 1
for name in ("D59_PT_main", "D59_PT_motion", "D59_PT_wear", "D59_PT_hair", "D59_PT_body", "D59_PT_random"):
    assert getattr(bpy.types, name).poll(bpy.context)
for name in ("D59_PT_trials", "D59_PT_face"):
    assert not hasattr(bpy.types, name)
assert "trial" not in dir(ops)


class DrawProbe:
    """Record all generated buttons, including those in folded panels."""
    def __init__(self):
        self.buttons = []

    def row(self, **kwargs):
        return self

    box = grid_flow = row

    def label(self, *args, **kwargs):
        pass

    prop = separator = label

    def operator(self, name, **kwargs):
        button = SimpleNamespace(operator=name, **kwargs)
        self.buttons.append(button)
        return button


probe = DrawProbe()
for tab in ("main", "motion", "wear", "hair", "body", "color", "random"):
    getattr(bpy.types, "D59_PT_" + tab).draw(SimpleNamespace(layout=probe), bpy.context)
assert not any(getattr(button, "prop", None) in ("FaceType", "Eyes", "Brows", "Mouth", "Nose", "Ears")
               for button in probe.buttons)
assert [b.value for b in probe.buttons if b.operator == "d59.choose" and b.prop == "D61Look"] == list(range(5))
assert any(b.operator == "d59.lock" and b.prop == "D61Look" for b in probe.buttons)
assert sum(b.operator == "d59.choose" and b.prop == "Costume" for b in probe.buttons) == 10
assert sum(b.operator == "d59.choose" and b.prop == "Hair" for b in probe.buttons) == 25

for key in ("FaceType", "Eyes", "Brows", "Ears", "Mouth", "Nose"):
    assert ops.choose(prop=key, value=1) == {"CANCELLED"}
for value in (-1, 5):
    assert ops.choose(prop="D61Look", value=value) == {"CANCELLED"}


def choose(prop, value):
    assert ops.choose(prop=prop, value=value) == {"FINISHED"}
    assert rig[prop] == value and rig["FaceType"] == 0


def inspect_face():
    actor = bpy.data.objects[("FaceF", "FaceM")[rig["Face"]]]
    assert actor.visible_get() and not actor.hide_render
    assert bpy.data.objects["Portrait"].hide_render
    if smoke:
        return
    mesh = actor.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    coordinates = array("f", [0.0]) * (3 * len(mesh.vertices))
    mesh.vertices.foreach_get("co", coordinates)
    weights = [k.value for k in actor.data.shape_keys.key_blocks[1:]]
    assert weights == [float(rig["D61Look"] == n) for n in range(1, 5)]
    return coordinates.tobytes()


for sex in range(2):
    choose("Face", sex)
    shapes = {}
    for look in (0, 1, 2, 3, 4, 0, 2):
        choose("D61Look", look)
        result = inspect_face()
        assert shapes.setdefault(look, result) == result
    if not smoke:
        assert len(set(shapes.values())) == 5
    for robe in range(3):
        choose("D61Look", 4)
        assert ops.original(sex=sex, robe=robe) == {"FINISHED"}
        assert rig["D61Look"] == rig["FaceType"] == 0
        assert rig["Face"] == sex and rig["Hair"] == (1, 7)[sex] and rig["Costume"] == robe
        inspect_face()

for action in ("Walk", "Run", "Draw", "Cut", "Rise", "Thrust", "Return", "Fit", "Idle", "Sweep"):
    assert ops.action(action=action) == {"FINISHED"}
scene.frame_set(18)
for key, value in (("Build", 4), ("Costume", 9), ("Hair", 15), ("Fringe", 2),
                   ("Hairpin", 1), ("Trinket", 2), ("D61Look", 3)):
    choose(key, value)
assert rig.animation_data.action.name == "Sweep" and scene.frame_current == 18
rig["PartLocks"] = ""
fields = ("D61Look", "Face", "Build", "Costume", "Hair", "Trinket")
seen = set()
for seed in range(2720, 2744):
    rig["LookSeed"] = seed
    assert ops.shuffle(next_seed=False) == {"FINISHED"}
    sample = tuple(rig[k] for k in fields)
    seen.add(sample[0])
    assert rig["FaceType"] == 0
    inspect_face()
    assert ops.shuffle(next_seed=False) == {"FINISHED"}
    assert tuple(rig[k] for k in fields) == sample
assert seen == {1, 2, 3, 4}
for prop in ("Face", "D61Look", "Hair"):
    assert ops.lock(prop=prop) == {"FINISHED"}
for look in (0, 3):
    choose("D61Look", look)
    snapshot = (rig["Face"], rig["Hair"])
    for _ in range(6):
        assert ops.shuffle(next_seed=True) == {"FINISHED"}
        assert rig["D61Look"] == look and (rig["Face"], rig["Hair"]) == snapshot
        inspect_face()
assert scene.frame_current == 18
print("D61 PASS", "mock UI" if smoke else "evaluated mesh", "6 originals, 24 seeds, 12 locked, 10 actions")
