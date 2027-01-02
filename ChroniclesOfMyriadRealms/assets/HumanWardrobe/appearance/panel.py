"""大千录 • 衣冠。手动 Alt+P 注册本次 Blender 会话侧栏，或由 --python panel.py 启动。
面板不写磁盘，不访问网络，不修改插件或自动执行设置。造型由文件内置驱动器保持。
"""
import bpy
import json
import random
from math import radians
from mathutils import Euler, Vector

def actor():
    return bpy.data.objects.get("Human")

def book():
    return json.loads(bpy.data.texts["D59 · 人族清单.json"].as_string())

def catalog():
    return book()["choices"]

def available(costume):
    return bpy.data.objects.get(book()["robes"][costume]) is not None

def locked(rig,key):
    return key in rig.get("PartLocks","").split()

def selector(ui,rig,key,label,lock=True):
    row=ui.row(align=True)
    row.label(text=label)
    if lock:
        op=row.operator("d59.lock",text="",icon="LOCKED" if locked(rig,key) else "UNLOCKED",emboss=False)
        op.prop=key
    choices=catalog().get(key) or book()['hairDetails'][key]
    grid=ui.grid_flow(row_major=True,columns=3 if len(choices)!=10 else 2,even_columns=True,even_rows=True,align=True)
    for v,name in enumerate(choices):
        if not name: continue
        sub=grid.row(align=True)
        if key=="Costume":sub.enabled=available(v)
        op=sub.operator("d59.choose",text=name,depress=rig[key]==v)
        op.prop=key
        op.value=v

def slider(ui,rig,k,name):
    row=ui.row(align=True)
    row.prop(rig,'["'+k+'"]',text=name,slider=True)
    op=row.operator("d59.reset",text="",icon="LOOP_BACK",emboss=False)
    op.prop=k

def reset(rig,k):
    rig[k]=rig.id_properties_ui(k).as_dict()["default"]

def refresh(context,rig):
    rig.update_tag()
    context.view_layer.update()
    if context.screen:
        for area in context.screen.areas:
            if area.type=='VIEW_3D':area.tag_redraw()

def orient(space,view):
    h,span,yaw={'全身':(1.96,5.97,0),'正脸':(3.023,2.27,0),'斜面':(3.023,2.45,42),
                '侧脸':(3.023,2.50,89),'后发':(2.62,4.13,180),'白芦津':(1.94,5.13,0)}[view]
    rv=space.region_3d
    rv.view_distance=span
    rv.view_rotation=Euler((radians(52 if view=="白芦津" else 90),0,radians(yaw))).to_quaternion()
    focus=Vector((0,0,h*actor()['Height']*.01))
    rv.view_location=focus+rv.view_rotation@Vector((span*.148 if space.show_region_ui else 0,0,0))
    rv.view_perspective='ORTHO'
    space.overlay.show_overlays=False
    space.shading.type='SOLID'
    space.shading.light='FLAT'
    space.shading.color_type='VERTEX'
    space.shading.show_object_outline=True
    space.shading.object_outline_color=(.038,.024,.028)
    space.shading.background_type='VIEWPORT'
    space.shading.background_color=(.18,.184,.16)
    actor()["R9Gaze"]=(view=="白芦津")
    actor().update_tag()

# A session-local inspection aid. Do not edit the character's Hair, Hat,
# hide_render, keyed controls or animation, even while ear sliders change.
_peek={}
_inspection_key="_D59_EarInspection"
def finish_peek(*args):
    scene=bpy.context.scene
    if not scene:return
    recorded=scene.get(_inspection_key)
    view=_peek.copy()
    _peek.clear()
    for handlers in (bpy.app.handlers.save_pre,bpy.app.handlers.load_pre):
        if finish_peek in handlers:handlers.remove(finish_peek)
    if not recorded and not view:return
    state=json.loads(recorded) if recorded else view
    if recorded:del scene[_inspection_key]
    layer=scene.view_layers.get(state['layer']) if recorded else None
    if layer:
        for name in state['hidden']:
            ob=layer.objects.get(name)
            if ob:
                ob.hide_set(False,view_layer=layer)
                if name in state['selected'] and not ob.hide_viewport:
                    ob.select_set(True,view_layer=layer)
        layer.update()
    try:
        rv=view.get('region')
        if rv:
            rv.view_rotation,rv.view_location,rv.view_distance,rv.view_perspective=view['view']
    except ReferenceError:
        pass # The original viewport has been closed.

def history_changed(*args):
    # Undoing a slider can restore the transient per-layer hide flags as
    # well as its value. Only undo our own hides from that exact snapshot.
    if _peek or (bpy.context.scene and _inspection_key in bpy.context.scene):
        finish_peek()

def inspect_button(ui):
    ui.operator('d59.ears',text="恢复发式与视角" if _peek else "拨开发丝 · 查看耳位",
                icon='HIDE_ON' if _peek else 'HIDE_OFF',depress=bool(_peek))

class D59_OT_ears(bpy.types.Operator):
    bl_idname="d59.ears"
    bl_label="临时查看耳位"
    bl_description="只在工作视图暂藏头发和斗笠。再次点击或保存时恢复发式与原视角"
    def execute(self,context):
        if _peek:
            finish_peek()
            return {"FINISHED"}
        layer=context.view_layer
        area=context.area
        if area is None or area.type!='VIEW_3D':
            area=next((a for a in context.screen.areas if a.type=='VIEW_3D'),None) if context.screen else None
        rv=area.spaces.active.region_3d if area else None
        hidden=[ob for ob in layer.objects if (ob.get('HairID') or ob.get('HairDetail') or ob.name=='Hat')
                and not ob.hide_get(view_layer=layer)]
        state=dict(layer=layer.name,hidden=[ob.name for ob in hidden],
                   selected=[ob.name for ob in hidden if ob.select_get(view_layer=layer)])
        context.scene[_inspection_key]=json.dumps(state,ensure_ascii=False)
        _peek['region']=rv
        for handlers in (bpy.app.handlers.undo_post,bpy.app.handlers.redo_post):
            if history_changed not in handlers:handlers.append(history_changed)
        for handlers in (bpy.app.handlers.save_pre,bpy.app.handlers.load_pre):handlers.append(finish_peek)
        for ob in hidden:ob.hide_set(True,view_layer=layer)
        if rv:
            _peek['view']=(rv.view_rotation.copy(),rv.view_location.copy(),rv.view_distance,rv.view_perspective)
            rv.view_rotation=Euler((radians(90),0,radians(69))).to_quaternion()
            rv.view_distance=2.18
            focus=Vector((0,0,3.*actor()['Height']*.01))
            rv.view_location=focus+rv.view_rotation@Vector((.32 if area.spaces.active.show_region_ui else 0,0,0))
            rv.view_perspective='ORTHO'
        layer.update()
        return {"FINISHED"}

class D59_OT_choose(bpy.types.Operator):
    bl_idname="d59.choose"
    bl_label="选用部件"
    bl_description="只换当前部件，保留其他选择"
    bl_options={"REGISTER","UNDO"}
    prop:bpy.props.StringProperty()
    value:bpy.props.IntProperty()
    def execute(self,context):
        r=actor()
        src=catalog().get(self.prop) or book()["colors"].get(self.prop) or book().get("hairDetails",{}).get(self.prop,[])
        if not 0<=self.value<len(src) or not src[self.value]:
            return {"CANCELLED"}
        if self.prop=="Costume" and not available(self.value):
            self.report({"WARNING"},"此版本尚未收录该服装")
            return {"CANCELLED"}
        if self.prop in ('Hair','Fringe','Hairpin'):finish_peek()
        r[self.prop]=self.value
        refresh(context,r)
        return {"FINISHED"}

class D59_OT_reset(bpy.types.Operator):
    bl_idname="d59.reset"
    bl_label="复原此项"
    bl_description="只复原左侧这一项"
    bl_options={"REGISTER","UNDO"}
    prop:bpy.props.StringProperty()
    def execute(self,context):
        r=actor()
        if self.prop not in book()["sliders"]:return {"CANCELLED"}
        reset(r,self.prop)
        refresh(context,r)
        return {"FINISHED"}

class D59_OT_lock(bpy.types.Operator):
    bl_idname="d59.lock"
    bl_label="锁定或解锁"
    bl_description="锁定只影响随机生成，仍可手动选择"
    bl_options={"UNDO"}
    prop:bpy.props.StringProperty()
    def execute(self,context):
        r=actor()
        ids=set(r.get("PartLocks","").split())
        ids.symmetric_difference_update({self.prop})
        r["PartLocks"]=" ".join(sorted(ids))
        refresh(context,r)
        return {"FINISHED"}

class D59_OT_shuffle(bpy.types.Operator):
    bl_idname="d59.shuffle"
    bl_label="按种子搭配"
    bl_description="保留锁住的部位和手调滑杆。可用相同种子复现"
    bl_options={"REGISTER","UNDO"}
    next_seed:bpy.props.BoolProperty(default=False)
    def execute(self,context):
        r=actor()
        finish_peek()
        if self.next_seed:r["LookSeed"]=r["LookSeed"]%999999+1
        for k,entries in catalog().items():
            if locked(r,k):continue
            if k in ('Eyes','Brows','Nose','Ears','Mouth') and r['FaceType']==0:continue
            pool=[i for i,item in enumerate(entries) if item and (k not in ("Hair","FaceType") or i!=0)
                  and (k!="Costume" or available(i))]
            if pool:r[k]=random.Random(str(r["LookSeed"])+"/"+k).choice(pool)
        refresh(context,r)
        return {"FINISHED"}

class D59_OT_clear_conflict(bpy.types.Operator):
    bl_idname="d59.clear_conflict"
    bl_label="切换冲突配件"
    bl_description="只调整遮挡所选配件的开关，不改变发型或衣装选择"
    bl_options={"REGISTER","UNDO"}
    item:bpy.props.StringProperty()
    def execute(self,context):
        r=actor()
        if self.item=="Quiver":r["Sword"]=r["Scabbard"]=False
        elif self.item=="Hair":r["Hat"]=False
        else:return {"CANCELLED"}
        refresh(context,r)
        return {"FINISHED"}

class D59_OT_original(bpy.types.Operator):
    bl_idname="d59.original"
    bl_label="切回白芦津原作"
    bl_description="恢复白芦津原作脸、发、体格、衣袍、配饰和佩剑，可按 Ctrl Z 撤销"
    bl_options={"REGISTER","UNDO"}
    sex:bpy.props.IntProperty(default=0,min=0,max=1)
    robe:bpy.props.IntProperty(default=0,min=0,max=2)
    def execute(self,context):
        r=actor()
        finish_peek()
        for k in book().get("hairDetails",{}):reset(r,k)
        for k in book()["sliders"]:reset(r,k)
        for k in book()["colors"]:reset(r,k)
        r["BrowLink"]=True
        for k in ["Eyes","Brows","Nose","Mouth","Ears"]:reset(r,k)
        for k,v in dict(Face=self.sex,FaceType=0,Hair=7 if self.sex else 1,Build=2,Height=100.,
                        Costume=self.robe,Trinket=(1,0,2)[self.robe] if self.sex else 1,Sword=True,Scabbard=True).items():
            r[k]=v
        for extra in ("Mask","Hat","Hood","Quiver","Bag"):
            if extra in r:r[extra]=False
        refresh(context,r)
        return {"FINISHED"}

class D59_OT_trial(bpy.types.Operator):
    bl_idname="d59.trial"
    bl_label="试搭人物"
    bl_description="套用脸型、五官、身高体格、发型和衣饰。保留动作、视角和种子"
    bl_options={"REGISTER","UNDO"}
    slot:bpy.props.IntProperty(min=0,max=5)
    def execute(self,context):
        r=actor()
        opts=book()['presets'][self.slot]['options']
        if not available(opts["Costume"]):return {"CANCELLED"}
        finish_peek()
        for k,v in opts.items():r[k]=v
        refresh(context,r)
        return {"FINISHED"}

class D59_OT_view(bpy.types.Operator):
    bl_idname="d59.view"
    bl_label="观察视角"
    bl_description="仅切换当前 3D 视图。滚轮拉近，中键自由旋转"
    view:bpy.props.StringProperty()
    def execute(self,context):
        space=context.space_data
        if space.type!='VIEW_3D':return {"CANCELLED"}
        finish_peek()
        orient(space,self.view)
        return {"FINISHED"}

class D59_OT_action(bpy.types.Operator):
    bl_idname="d59.action"
    bl_label="选择动作"
    bl_description="选定动作并定位到第一帧，空格播放"
    bl_options={"REGISTER","UNDO"}
    action:bpy.props.StringProperty()
    def execute(self,context):
        clip=bpy.data.actions.get(self.action)
        if not clip:return {"CANCELLED"}
        r=actor()
        r.animation_data_create()
        r.animation_data.action=clip
        if clip.slots:r.animation_data.action_slot=clip.slots[0]
        context.scene.frame_start=int(clip.frame_range[0])
        seam=1 if self.action in ("Idle","Walk","Run") else 0
        context.scene.frame_end=max(0,int(clip.frame_range[1])-seam)
        context.scene.frame_set(context.scene.frame_start)
        return {"FINISHED"}

class D59Panel:
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='大千录'
    @classmethod
    def poll(cls,context):
        return actor() is not None and "D59 · 人族清单.json" in bpy.data.texts

class D59_PT_main(D59Panel,bpy.types.Panel):
    bl_label="白芦津 · 衣冠"
    def draw(self,context):
        l=self.layout
        row=l.row(align=True)
        row.scale_y=1.25
        for i,t in enumerate(["原作女修","原作男修"]):
            row.operator('d59.original',text=t).sex=i
        row=l.row(align=True)
        row.operator('d59.view',text='白芦津 · 38°').view="白芦津"
        row.operator('d59.action',text='抱手待机').action='Idle'
        row=l.row(align=True)
        for v in ("全身","正脸","斜面","侧脸","后发"):
            row.operator('d59.view',text=v).view=v
        l.separator()
        r=actor()
        selector(l,r,'Face','性别')
        selector(l,r,'FaceType','脸型 · 原作保留男女原貌')
        if r['FaceType']==0:l.label(text="选新脸型后可细调五官",icon='INFO')

class Foldout(D59Panel):
    bl_options={'DEFAULT_CLOSED'}

class D59_PT_trials(Foldout,bpy.types.Panel):
    bl_label="白芦津六人试搭"
    def draw(self,context):
        l=self.layout
        grid=l.grid_flow(columns=2,row_major=True,even_columns=True,align=True)
        for i,entry in enumerate(book()["presets"]):
            sub=grid.row()
            sub.enabled=available(entry['options']['Costume'])
            sub.operator('d59.trial',text=entry['name']).slot=i
        l.label(text='试搭会替换造型，动作保持原样')

class D59_PT_wear(Foldout,bpy.types.Panel):
    bl_label="衣装与挂件"
    def draw(self,context):
        r=actor();l=self.layout
        l.label(text='原作六套 · 一键恢复')
        for sex in range(2):
            row=l.row(align=True)
            for i,style in enumerate(("月白","青玉","墨梅")):
                op=row.operator('d59.original',text=('男' if sex else '女')+' · '+style)
                op.sex=sex;op.robe=i
        selector(l,r,"Costume","整套衣装")
        selector(l,r,"Trinket","腰饰")
        row=l.row(align=True)
        for k,t in [('Sword','佩剑'),('Scabbard','剑鞘')]:
            row.prop(r,'["'+k+'"]',text=t,toggle=True)
        if 'Mask' in r:
            l.separator()
            controls=l.grid_flow(columns=3,row_major=True,align=True)
            for k,t in [('Mask','面巾'),('Hood','背兜帽'),('Hat','斗笠'),('Quiver','箭袋'),('Bag','药袋')]:
                if k in r:controls.prop(r,'["'+k+'"]',text=t,toggle=True)
        if r.get("Quiver") and (r["Sword"] or r["Scabbard"]):
            box=l.box()
            box.label(text='佩剑或鞘占用背部，箭袋暂隐藏',icon='INFO')
            box.operator('d59.clear_conflict',text='卸下剑鞘，背上箭袋').item='Quiver'
        hair_note(l,r)

def hair_note(l,r):
    if r.get("Hat") and r["Hair"] not in (0,8):
        box=l.box()
        box.label(text='斗笠下暂收低马尾，已记住发型',icon='INFO')
        box.operator('d59.clear_conflict',text='取下斗笠，恢复所选发型').item='Hair'

class D59_PT_hair(Foldout,bpy.types.Panel):
    bl_label="发式"
    def draw(self,context):
        inspect_button(self.layout)
        selector(self.layout,actor(),"Hair","整套发式")
        hair_note(self.layout,actor())
        if "hairDetails" in book():
            r=actor()
            box=self.layout.box()
            box.enabled=r["Hair"] in book()["adapted"] and not r.get('Hat')
            selector(box,r,"Fringe","额发",False)
            selector(box,r,"Hairpin","簪饰",False)
            if not box.enabled:
                self.layout.label(text='当前保留整套，已记住细节选择',icon='INFO')
                styles=[catalog()['Hair'][i] for i in book()['adapted']]
                for j in range(0,len(styles),3):
                    self.layout.label(text=('适用 · ' if not j else '　　   ')+'、'.join(styles[j:j+3]))

class D59_PT_face(Foldout,bpy.types.Panel):
    bl_label="五官与轮廓"
    def draw(self,context):
        r=actor()
        if r["FaceType"]==0:
            op=self.layout.operator("d59.choose",text="启用可调脸 · 鹅蛋")
            op.prop="FaceType";op.value=1
            return
        book_data=book()
        for k,label,start,stop in [(None,"轮廓",0,9),("Eyes","眼型",9,16),("Brows","眉形",16,20),
                                   ("Nose","鼻型",20,23),("Mouth","嘴型",23,27),("Ears","耳型",27,31)]:
            box=self.layout.box()
            if k=="Ears":inspect_button(box)
            if k:selector(box,r,k,label)
            else:box.label(text=label)
            for field in book_data['face'][start:stop]:
                slider(box,r,field,book_data["sliders"][field])

class D59_PT_color(Foldout,bpy.types.Panel):
    bl_label="肤色与发色"
    def draw(self,context):
        r=actor();l=self.layout
        for prop,label in [("SkinTint","肤色"),("HairTint","发色"),("BrowTint","眉色"),("IrisTint","瞳色")]:
            if prop=="BrowTint":
                l.prop(r,'["BrowLink"]',text="眉色跟随发色")
                if r["BrowLink"]:continue
            l.label(text=label)
            grid=l.grid_flow(columns=3,row_major=True,even_columns=True,align=True)
            for i,name in enumerate(book()["colors"][prop]):
                op=grid.operator("d59.choose",text=name,depress=r[prop]==i)
                op.prop=prop;op.value=i

class D59_PT_body(Foldout,bpy.types.Panel):
    bl_label="身高与体格"
    def draw(self,context):
        r=actor();l=self.layout
        slider(l,r,'Height','身高')
        selector(l,r,"Build","体型")
        l.label(text="微调叠加于所选体型")
        for field in book()['body']:
            slider(l,r,field,book()["sliders"][field])

class D59_PT_random(Foldout,bpy.types.Panel):
    bl_label="随机搭配"
    def draw(self,context):
        r=actor();l=self.layout
        l.label(text="各部位的小锁只影响随机搭配")
        l.prop(r,'["LookSeed"]',text="种子")
        row=l.row(align=True)
        row.operator('d59.shuffle',text="按种子搭配").next_seed=False
        row.operator('d59.shuffle',text="换一组").next_seed=True

class D59_PT_motion(Foldout,bpy.types.Panel):
    bl_label="检视动作"
    def draw(self,context):
        l=self.layout
        a=actor().animation_data.action
        grid=l.grid_flow(columns=3,row_major=True,even_columns=True,align=True)
        for motion,label in [('Fit','试衣'),('Idle','待机'),('Walk','行走'),('Run','奔跑'),('Draw','拔剑'),
                             ('Cut','挥砍'),('Rise','上挑'),('Thrust','刺击'),('Sweep','横劈'),('Return','收剑')]:
            clip=bpy.data.actions.get(motion)
            if clip:grid.operator('d59.action',text=label,depress=clip==a).action=motion
        playing=context.screen and context.screen.is_animation_playing
        l.operator('screen.animation_play',text='暂停' if playing else '播放',icon='PAUSE' if playing else 'PLAY')

CLASSES=(D59_OT_ears,D59_OT_choose,D59_OT_reset,D59_OT_lock,D59_OT_shuffle,D59_OT_clear_conflict,D59_OT_original,D59_OT_trial,D59_OT_view,D59_OT_action,
         D59_PT_main,D59_PT_trials,D59_PT_wear,D59_PT_hair,D59_PT_face,D59_PT_color,D59_PT_body,D59_PT_random,D59_PT_motion)
def register():
    for f in list(bpy.app.handlers.save_pre):
        if getattr(f,'_d59_inspection',False):f()
    for handlers in (bpy.app.handlers.undo_post,bpy.app.handlers.redo_post):
        for f in list(handlers):
            if getattr(f,'_d59_inspection',False):handlers.remove(f)
    history_changed._d59_inspection=True
    finish_peek._d59_inspection=True
    for c in reversed(CLASSES):
        old=getattr(bpy.types,c.__name__,None)
        if old:bpy.utils.unregister_class(old)
    for c in CLASSES:bpy.utils.register_class(c)
    screen=bpy.context.screen
    if screen and not bpy.app.background and actor() and 'FaceType' in actor():
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.show_region_ui=True
                orient(area.spaces.active,'白芦津')
                area.tag_redraw()
        attempts=[0]
        def preferred_tab():
            attempts[0]+=1
            for area in bpy.context.screen.areas:
                if area.type!='VIEW_3D':continue
                region=next((r for r in area.regions if r.type=='UI' and r.width>1),None)
                if not region:continue
                try:
                    with bpy.context.temp_override(area=area,region=region):
                        region.active_panel_category='大千录'
                    area.tag_redraw()
                    return None
                except (ValueError,TypeError,RuntimeError,AttributeError):
                    pass
            return .25 if attempts[0]<8 else None
        bpy.app.timers.register(preferred_tab,first_interval=.3)

if __name__=='__main__':register()
