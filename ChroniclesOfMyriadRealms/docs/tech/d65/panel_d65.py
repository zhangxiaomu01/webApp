"""Session-local D65 face comparison. Load the shared wardrobe without running the old panel."""
from importlib.util import module_from_spec, spec_from_file_location
from math import radians
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Euler, Vector

FACES = (("圆润", "鹅蛋", "短圆", "柔方", "清秀长", "饱满", "娇小"),
         ("圆润", "清秀", "方正", "国字", "清瘦长", "宽厚"))
SHARED = Path(__file__).resolve().parents[3] / "assets/HumanWardrobe/appearance/panel.py"


def compatible(cls, context):
    actor = bpy.data.objects.get("Human")
    return actor is not None and "D65Face" in actor and "D61Look" in actor


def set_face(actor, sex, number):
    # Validate against the destination first. Never create the intermediate
    # combination male + 7, even briefly when switching in either direction.
    if not 0 <= number <= len(FACES[sex]):
        number = 1
    if sex == 1 and actor["D65Face"] == 7:
        actor["D65Face"] = number
    actor["Face"] = sex
    actor["D65Face"] = number
    actor["FaceType"] = 0
    actor["D61Look"] = 1


def compare_view(space, actor):
    rv = space.region_3d
    rv.view_perspective = "ORTHO"
    rv.view_distance = 2.65
    rv.view_rotation = Euler((radians(70), 0, 0)).to_quaternion()
    rv.view_location = Vector((.39 if space.show_region_ui else 0, 0, 3.04 * actor["Height"] / 100))
    actor["R9Gaze"] = False
    actor.update_tag()


class D65_OT_standard(bpy.types.Operator):
    bl_idname = "d65.standard"
    bl_label = "复位标准对照"
    bl_description = "保留当前性别与脸型，统一眉眼、露额发式、月白衣、体型和待机姿势，卸下挂件"
    bl_options = {"UNDO"}
    poll = classmethod(compatible)

    def execute(self, context):
        r = bpy.data.objects["Human"]
        if context.screen and context.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        bpy.ops.d59.original(sex=r["Face"], robe=0)
        r["Hair"], r["Fringe"], r["Hairpin"] = 13, 1, 1
        r["Trinket"] = 0
        r["Sword"] = r["Scabbard"] = r["R9Gaze"] = False
        r.update_tag()
        bpy.ops.d59.action(action="Idle")
        if context.screen:
            area = context.area
            if not area or area.type != "VIEW_3D":
                area = next((a for a in context.screen.areas if a.type == "VIEW_3D"), None)
            if area:
                compare_view(area.spaces.active, r)
                area.tag_redraw()
        context.view_layer.update()
        return {"FINISHED"}


def register():
    if not compatible(None, bpy.context) or "D59 · 人族清单.json" not in bpy.data.texts:
        raise RuntimeError("请先打开 Human-D65.blend，再载入 D65 面板。")
    spec = spec_from_file_location("d65_wardrobe", SHARED)
    base = module_from_spec(spec)
    before = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(base)
    finally:
        sys.dont_write_bytecode = before

    # Delegate outfit, hair, colour, body, playback, seed and lock handling to
    # a private instance of the original wardrobe module.
    choose_part = base.D59_OT_choose.execute
    original_outfit = base.D59_OT_original.execute
    shuffle_parts = base.D59_OT_shuffle.execute
    orient = base.orient

    def catalog():
        choices = base.book()["choices"]
        return {k: choices[k] for k in ("Hair", "Build", "Costume", "Trinket")}

    def choose(self, context):
        actor = base.actor()
        if self.prop not in ("Face", "D65Face"):
            return choose_part(self, context)
        sex = self.value if self.prop == "Face" else actor["Face"]
        if sex not in (0, 1):
            return {"CANCELLED"}
        if self.prop == "D65Face" and not 0 <= self.value <= len(FACES[sex]):
            return {"CANCELLED"}
        set_face(actor, sex, self.value if self.prop == "D65Face" else actor["D65Face"])
        base.refresh(context, actor)
        return {"FINISHED"}

    def original(self, context):
        actor = base.actor()
        set_face(actor, self.sex, actor["D65Face"])
        return original_outfit(self, context)

    def shuffle(self, context):
        actor = base.actor()
        seed = actor["LookSeed"] % 999999 + 1 if self.next_seed else actor["LookSeed"]
        sex, number = actor["Face"], actor["D65Face"]
        if not base.locked(actor, "D65Face"):
            if not base.locked(actor, "Face"):
                sex = Random(f"{seed}/Face").randrange(2)
            number = Random(f"{seed}/D65Face").randint(1, len(FACES[sex]))
        set_face(actor, sex, number or 1)
        return shuffle_parts(self, context)

    def draw(self, context):
        actor = base.actor()
        ui = self.layout

        def lock(label, prop):
            row = ui.row(align=True)
            row.label(text=label)
            icon = "LOCKED" if base.locked(actor, prop) else "UNLOCKED"
            row.operator("d59.lock", text="", icon=icon, emboss=False).prop = prop

        def button(row, prop, number, text):
            op = row.operator("d59.choose", text=text, depress=actor[prop] == number)
            op.prop, op.value = prop, number

        ui.operator("d65.standard", icon="LOOP_BACK")
        row = ui.row(align=True)
        for view, label in (("标准", "20°"), ("白芦津", "38°"), ("正脸", "正脸"), ("斜面", "斜面"), ("侧脸", "侧脸")):
            row.operator("d59.view", text=label).view = view
        row = ui.row(align=True)
        for view in ("全身", "后发"):
            row.operator("d59.view", text=view).view = view
        row.operator("d59.action", text="待机").action = "Idle"
        lock("性别", "Face")
        row = ui.row(align=True)
        for sex, label in enumerate(("女修", "男修")):
            button(row, "Face", sex, label)
        lock("脸型  ·  清和眉眼", "D65Face")
        sex = actor["Face"]
        grid = ui.grid_flow(columns=2, row_major=True, even_columns=True, align=True)
        grid.scale_y = 1.15
        for number, name in enumerate(FACES[sex], 1):
            button(grid, "D65Face", number, f"{'女男'[sex]}{number:02}  {name}")
        button(ui, "D65Face", 0, "D61 轮廓对照")
        if actor["D65Face"] == 0:
            ui.label(text="对照不参与随机搭配", icon="INFO")
        elif base.locked(actor, "D65Face"):
            ui.label(text="随机时保留性别与脸型", icon="LOCKED")

    # The shared startup calls orient once per viewport. Use a close portrait
    # unless a user subsequently requests a specific view.
    starting = True

    def view(space, name):
        if starting or name == "标准":
            orient(space, "正脸")
            compare_view(space, base.actor())
        else:
            orient(space, name)

    base.orient = view
    base.catalog = catalog
    base.D59_OT_choose.execute = choose
    base.D59_OT_original.execute = original
    base.D59_OT_shuffle.execute = shuffle
    base.D59Panel.poll = classmethod(compatible)
    base.D59_PT_main.bl_label = "白芦津 · 十三脸型"
    base.D59_PT_main.draw = draw
    omitted = (base.D59_OT_trial, base.D59_PT_trials, base.D59_PT_face)
    for cls in omitted:
        previous = getattr(bpy.types, cls.__name__, None)
        if previous:
            bpy.utils.unregister_class(previous)
    base.CLASSES = (D65_OT_standard,) + tuple(cls for cls in base.CLASSES if cls not in omitted)
    for cls in base.CLASSES:
        if issubclass(cls, bpy.types.Operator):
            cls.poll = classmethod(compatible)
    rig = base.actor()
    set_face(rig, rig["Face"], rig["D65Face"])
    base.refresh(bpy.context, rig)
    base.register()
    starting = False


if __name__ == "__main__":
    register()
