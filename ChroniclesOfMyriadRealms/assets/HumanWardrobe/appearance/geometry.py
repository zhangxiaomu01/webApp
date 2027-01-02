"""Small indexed surface builder shared by the D59 portrait and hair catalogue."""
import bpy
from math import sin, cos, pi, sqrt, exp
from mathutils import Vector
import numpy as np

def clip(x, lo=0., hi=1.):
    return min(hi, max(lo, x))

def driver(owner, target, rig, expr, sources, index=-1):
    owner.driver_remove(target, index)
    fc=owner.driver_add(target, index)
    d=fc.driver
    d.type='SCRIPTED'
    for key, prop in sources.items():
        v=d.variables.new()
        v.name=key
        v.type='SINGLE_PROP'
        v.targets[0].id=rig
        v.targets[0].data_path='["'+prop+'"]'
    d.expression=expr
    return fc

def prop(rig, key, default, lo, hi, text):
    rig[key]=default
    rig.id_properties_ui(key).update(min=lo,max=hi,default=default,description=text)
    rig.property_overridable_library_set('["'+key+'"]',True)

def catalog(rig,key,names,default=1,first=1):
    prop(rig,key,default,first,first+len(names)-1,'  '.join(f'{i:02} {n}' for i,n in enumerate(names, first)))

def key(obj,name,coords,rig,expr,sources,negative=False):
    if not obj.data.shape_keys:
        obj.shape_key_add(name='Basis',from_mix=False)
    k=obj.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',np.ascontiguousarray(coords,dtype=np.float32).ravel())
    if negative: k.slider_min=-1.
    driver(k,'value',rig,expr,sources)
    return k

def points(obj):
    p=np.empty((len(obj.data.vertices),3),dtype=np.float32)
    obj.data.vertices.foreach_get('co',p.ravel())
    return p

def size(p):
    # R9 head and shoulder proportions are shared with the original styles.
    return p

def make_palette():
    m=bpy.data.materials.new("D59 · 玉色")
    m.use_nodes=True
    nt=m.node_tree
    nt.nodes.clear()
    new=nt.nodes.new; link=nt.links.new
    n=new("ShaderNodeVertexColor"); n.layer_name="Palette";n.location=(-360,180)
    g=new('ShaderNodeNewGeometry');g.location=(-720,-80)
    d=new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.location=(-520,-80)
    d.inputs[1].default_value=(-.45,-.52,.73);link(g.outputs['Normal'],d.inputs[0])
    ramp=new('ShaderNodeValToRGB');ramp.location=(-285,-80)
    link(d.outputs['Value'],ramp.inputs[0])
    r=ramp.color_ramp
    r.elements[0].color=(.65,.61,.65,1);r.elements[1].color=(1.08,1.06,1.05,1)
    r.elements.new(.13).color=(.76,.735,.74,1)
    r.elements.new(.41).color=(.94,.92,.92,1)
    mix=new('ShaderNodeVectorMath');mix.operation='MULTIPLY';mix.location=(30,95)
    link(n.outputs['Color'],mix.inputs[0]);link(ramp.outputs[0],mix.inputs[1])
    em=new('ShaderNodeEmission');em.location=(240,95);link(mix.outputs[0],em.inputs[0])
    out=new('ShaderNodeOutputMaterial');out.location=(447,95);link(em.outputs[0],out.inputs[0])
    return m

class Surface:
    def __init__(self, preview=False):
        self.p=[];self.faces=[];self.colors=[];self.bones=[]
        self.preview=preview
    def grid(self, rows, col, bone="head", wrap=False, caps=False, reverse=False):
        a=len(self.p);h=len(rows);w=len(rows[0])
        self.p.extend(p for row in rows for p in row)
        if self.preview: return
        if callable(col):
            self.colors.extend(col(x,y,z) for x,y,z in self.p[a:])
        else:self.colors.extend([col]*(h*w))
        self.bones.extend([bone]*(h*w))
        for j in range(h-1):
            for i in range(w if wrap else w-1):
                k=a+j*w+i;l=a+j*w+(i+1)%w
                self.faces.append((k,k+w,l+w,l) if reverse else (k,l,l+w,k+w))
        if caps:
            self.faces.extend([tuple(range(a+w-1,a-1,-1)),tuple(range(a+(h-1)*w,a+h*w))])
    def ball(self,o,r,col,bone='head',n=16,turn=0):
        x,y,z=o;a,b,c=r
        rows=[]
        for j in range(11):
            t=(j/10-.5)*3.13; h=c*sin(t)
            row=[]
            for i in range(n):
                dx=a*cos(t)*sin(2*pi*i/n)
                row.append((x+dx*cos(turn)+h*sin(turn),y-b*cos(t)*cos(2*pi*i/n),z+h*cos(turn)-dx*sin(turn)))
            rows.append(row)
        self.grid(rows,col,bone,True,True)
    def tube(self,pts,rr,col,bone='head',flat=1,n=8):
        rows=[];axis=Vector((0,-1,0))
        p=list(map(Vector,pts))
        for i,c in enumerate(p):
            d=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
            if abs(axis.dot(d))>.992:axis=Vector((1,0,0)) if abs(d.x)<.9 else Vector((0,0,1))
            u=axis.cross(d).normalized();axis=d.cross(u).normalized()
            a=rr[i] if isinstance(rr,(list,tuple)) else rr
            rows.append([tuple(c+a*(cos(2*pi*j/n)*u+flat*sin(2*pi*j/n)*axis)) for j in range(n)])
        self.grid(rows,col,bone,True,True)
    def array(self):
        return size(np.asarray(self.p,dtype=np.float32))
    def finish(self,ctx,name,category="Portrait"):
        from appearance.palette import area,attach
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.array().tolist(),[],self.faces);m.update()
        if m.validate():raise ValueError("invalid topology: "+name)
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
        m.materials.append(ctx['appearance_material'])
        attr=m.color_attributes.new(name="Palette",type="BYTE_COLOR",domain="POINT")
        m.color_attributes.active_color=attr
        rgba=np.ones((len(self.p),4),dtype=np.float32)
        pigments=[]
        cache={}
        for i,c in enumerate(self.colors):
            pigments.append(area(c) if isinstance(c,str) else (1 if category=="Portrait" else 2))
            if isinstance(c,str):
                if c not in cache:cache[c]=ctx['rgb'](ctx['pal'].get(c,c))
                c=cache[c]
            rgba[i,:3]=c
        attr.data.foreach_set('color',rgba.ravel())
        attach(m,pigments,"POINT")
        obj=bpy.data.objects.new(name,m);ctx["appearance_collection"].objects.link(obj)
        obj.parent=ctx['rig'];obj["D59"]=category
        weights={}
        for i,g in enumerate(self.bones):
            if isinstance(g,str):
                weights.setdefault((g,1.),[]).append(i)
            else:
                for bone,weight in g.items():
                    if weight>1e-5: weights.setdefault((bone,round(weight,5)),[]).append(i)
        groups={}
        for (bone,weight),indices in weights.items():
            if bone not in groups:
                assert bone in ctx["rig"].data.bones,bone
                groups[bone]=obj.vertex_groups.new(name=bone)
            groups[bone].add(indices,weight,"REPLACE")
        mod=obj.modifiers.new("Shared human rig","ARMATURE");mod.object=ctx["rig"]
        ctx['parts'][name]=obj
        return obj
