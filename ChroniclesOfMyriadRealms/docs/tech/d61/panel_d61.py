"""Session-only D61 variant. Read the shared wardrobe code without registering its old UI."""
import bpy
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

LOOKS = ("原作", "清和", "英气", "温柔", "沉静")
SHARED = Path(__file__).resolve().parents[3] / "assets/HumanWardrobe/appearance/panel.py"


def register():
    rig = bpy.data.objects.get("Human")
    if rig is None or "D61Look" not in rig or "D59 · 人族清单.json" not in bpy.data.texts:
        raise RuntimeError("请先打开 Human-D61.blend，再载入 D61 面板。")
    spec = spec_from_file_location("d61_wardrobe", SHARED)
    base = module_from_spec(spec)
    before = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(base)
    finally:
        sys.dont_write_bytecode = before

    # Adapt this private module before registering the shared operators.
    # An empty index 0 is skipped by the original per-part seeded shuffle.
    def catalog():
        choices = base.book()["choices"]
        return {k: choices[k] for k in ("Face", "Hair", "Build", "Costume", "Trinket")} | {
            "D61Look": (None, *LOOKS[1:])
        }

    choose_part = base.D59_OT_choose.execute
    restore = base.D59_OT_original.execute
    update = base.refresh

    def refresh(context, actor):
        if actor["FaceType"] != 0:
            actor["FaceType"] = 0
        update(context, actor)

    def choose(self, context):
        if self.prop == "D61Look" and self.value == 0:
            actor = base.actor()
            actor["D61Look"] = 0
            refresh(context, actor)
            return {"FINISHED"}
        return choose_part(self, context)

    def original(self, context):
        base.actor()["D61Look"] = 0
        return restore(self, context)

    def draw(self, context):
        ui = self.layout
        actor = base.actor()
        row = ui.row(align=True)
        for view in ("正脸", "斜面", "侧脸", "后发", "全身"):
            row.operator("d59.view", text=view).view = view
        row = ui.row(align=True)
        row.operator("d59.view", text="白芦津 · 38°").view = "白芦津"
        row.operator("d59.action", text="抱手待机").action = "Idle"
        base.selector(ui, actor, "Face", "性别")
        box = ui.box()
        row = box.row(align=True)
        row.label(text="眉眼")
        lock = "LOCKED" if base.locked(actor, "D61Look") else "UNLOCKED"
        row.operator("d59.lock", text="", icon=lock, emboss=False).prop = "D61Look"
        for i, name in enumerate(LOOKS):
            if i in (0, 1, 3):
                row = box.row(align=True)
                row.scale_y = 1.16
            op = row.operator("d59.choose", text=name if i else "原作眉眼",
                              depress=actor["D61Look"] == i)
            op.prop = "D61Look"
            op.value = i
        ui.label(text="恢复原作全套")
        row = ui.row(align=True)
        for sex, name in enumerate(("原作女修", "原作男修")):
            row.operator("d59.original", text=name).sex = sex

    def poll(cls, context):
        return base.actor() is not None and "D61Look" in base.actor()

    base.catalog = catalog
    base.refresh = refresh
    base.D59_OT_choose.execute = choose
    base.D59_OT_original.execute = original
    base.D59Panel.poll = classmethod(poll)
    base.D59_PT_main.bl_label = "白芦津 · 眉眼与衣冠"
    base.D59_PT_main.draw = draw
    omitted = (base.D59_OT_trial, base.D59_PT_trials, base.D59_PT_face)
    for cls in omitted:
        existing = getattr(bpy.types, cls.__name__, None)
        if existing:
            bpy.utils.unregister_class(existing)
    base.CLASSES = tuple(cls for cls in base.CLASSES if cls not in omitted)
    rig["FaceType"] = 0
    refresh(bpy.context, rig)
    base.register()


if __name__ == "__main__":
    register()
