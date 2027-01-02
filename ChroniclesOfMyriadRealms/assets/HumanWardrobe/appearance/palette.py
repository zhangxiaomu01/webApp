"""Reversible custom tints. A shared geometry node tree writes only the evaluated Palette."""
import bpy
import numpy as np
from appearance.geometry import catalog,driver

DYES={
    "SkinTint":("原肤 凝雪 麦色 赭铜 茶褐".split(),
        [(1,1,1),(1.07,1.095,1.17),(.85,.73,.64),(.62,.49,.39),(.425,.31,.28)]),
    "HairTint":("原色 青墨 栗棕 绛褐 烟灰 霜白".split(),
        [(1,1,1),(.44,.60,.89),(1.54,1.1,.85),(1.35,.69,.84),(1.65,2.45,2.61),(7.7,11.,11.2)]),
    "IrisTint":("原瞳 乌玉 琥珀 松碧 沧蓝".split(),
        [(1,1,1),(.38,.59,.74),(1.47,1.47,.75),(.39,1.92,2.5),(.36,1.26,3.98)]),
    "BrowTint":("原色 青墨 栗棕 绛褐 烟灰 霜白".split(),
        [(1,1,1),(.40,.54,.76),(1.46,1.05,.82),(1.34,.68,.79),(1.34,1.93,2.11),(4.71,6.25,7.1)])}
# Stable area codes. Per-corner material boundaries on the original skins,
# per-point pigment classes on the new procedural meshes.
HAIR_SET={'dark','coal','hair','chestnut','glow','shine','braid'}
SKIN_SET={'skin','ear','ffd6ad','df8e76','f8b895','ffd4ad','ffdcb3','f5be99'}
def area(c):
    if c in HAIR_SET:return 2
    if c in SKIN_SET:return 1
    if c in {'iris','8f5131'}:return 3
    if c in {'brow','543128'}:return 4
    return 0

def attach(mesh,values,domain):
    attr=mesh.attributes.new("D59Pigment","INT",domain)
    attr.data.foreach_set("value",np.asarray(values,dtype=np.int32))

def tree(rig,domain):
    nt=bpy.data.node_groups.new("大千录 · 染色 · "+domain,"GeometryNodeTree")
    nt.interface.new_socket(name="Geometry",in_out='INPUT',socket_type='NodeSocketGeometry')
    nt.interface.new_socket(name="Geometry",in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def add(name,x,y):
        n=nt.nodes.new(name);n.location=(x,y);return n
    link=nt.links.new
    original=add("NodeGroupInput",-1100,350)
    ids=add('GeometryNodeInputNamedAttribute',-1100,-160);ids.data_type='INT'
    ids.inputs['Name'].default_value="D59Pigment"
    colors=add('GeometryNodeInputNamedAttribute',-1100,150);colors.data_type='FLOAT_COLOR'
    colors.inputs['Name'].default_value="Palette"
    last=colors.outputs['Attribute']
    for i,(prop,(_,values)) in enumerate(DYES.items(),1):
        cmp=add('ShaderNodeMath',-1020+235*i,-390)
        cmp.operation='COMPARE'
        link(ids.outputs['Attribute'],cmp.inputs[0])
        cmp.inputs[1].default_value=i;cmp.inputs[2].default_value=.02
        mix=add('ShaderNodeMixRGB',-1020+235*i,140)
        mix.blend_type='MULTIPLY'
        mix.label=prop
        link(cmp.outputs[0],mix.inputs[0]);link(last,mix.inputs[1])
        # Vector nodes allow coefficients above one without RGB socket clamping.
        rgb=add('ShaderNodeCombineXYZ',-1020+235*i,-90)
        variables={'c':prop}
        slot='c'
        if prop=='BrowTint':
            variables.update(h='HairTint',l='BrowLink')
            slot='(h if l else c)'
        for j in range(3):
            expr=''.join(f"{t[j]} if {slot}=={n} else " for n,t in enumerate(values[1:],1))+'1.0'
            driver(rgb.inputs[j],'default_value',rig,expr,variables)
        link(rgb.outputs[0],mix.inputs[2])
        last=mix.outputs[0]
    apply=add('GeometryNodeStoreNamedAttribute',260,280)
    apply.data_type='BYTE_COLOR';apply.domain=domain
    apply.inputs['Name'].default_value="Palette"
    link(last,apply.inputs['Value'])
    link(original.outputs[0],apply.inputs['Geometry'])
    link(apply.outputs['Geometry'],add("NodeGroupOutput",550,330).inputs['Geometry'])
    return nt

def install(ctx):
    rig=ctx['rig']
    for prop,(names,_) in DYES.items():catalog(rig,prop,names,0,0)
    rig["BrowLink"]=True
    rig.id_properties_ui("BrowLink").update(description="眉色跟随发色，取消时使用独立眉色")
    trees={}
    for name,ob in ctx['parts'].items():
        m=ob.data
        colors=m.color_attributes.get('Palette')
        if colors is None:continue
        domain=colors.domain
        if 'D59Pigment' not in m.attributes:
            allowed={2} if ob.get('HairID') else {1,3,4} if name in ('FaceF','FaceM') else {1}
            mapping=np.array([a if (a:=area(mat.name)) in allowed else 0 for mat in m.materials],dtype=np.int32)
            if not mapping.any():continue
            indices=np.empty(len(m.polygons),dtype=np.int32)
            counts=np.empty_like(indices)
            m.polygons.foreach_get('material_index',indices)
            m.polygons.foreach_get('loop_total',counts)
            pigment=np.repeat(mapping[indices],counts)
            if domain!="CORNER":raise ValueError("expected per-loop palette: "+name)
            attach(m,pigment,domain)
        if domain not in trees:trees[domain]=tree(rig,domain)
        mod=ob.modifiers.new("衣冠 · 色泽","NODES")
        mod.node_group=trees[domain]
        # No geometry node evaluation under all original defaults.
        for key in ('show_render','show_viewport'):
            driver(mod,key,rig,'s!=0 or h!=0 or i!=0 or (not l and b!=0)',
                dict(s='SkinTint',h='HairTint',b='BrowTint',i='IrisTint',l='BrowLink'))

