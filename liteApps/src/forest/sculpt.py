"""Build the forest's sculpt library in a separate factory-startup Blender process."""
from math import cos, sin, pi, exp
from pathlib import Path
import bpy

# Isolate the export even if run from a nonempty project.
collection = bpy.data.collections.new('Understory')
bpy.context.scene.collection.children.link(collection)
bpy.ops.object.select_all(action='DESELECT')
tau=2*pi

def rgb(hexcode):
    return tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))

def loft(name, rings, count, point):
    vertices,faces,colors=[],[],[]
    for i,row in enumerate(rings):
        for j in range(count):
            xyz,col=point(row,j*tau/count)
            vertices.append(xyz)
            colors.append((*col,1.))
            if i:
                a=(i-1)*count+j
                b=(i-1)*count+(j+1)%count
                faces.append((a,b,b+count,a+count))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    attr=mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',[v for c in colors for v in c])
    obj=bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj

# Profile runs from the root flare up through the gills and over the rolled margin.
profile=[
 (.21,-.07,'182f44'),(.16,.05,'31545d'),(.095,.19,'537776'),(.063,.45,'598587'),
 (.065,.63,'77b6ae'),(.087,.71,'98d9cc'),(.119,.76,'c8ffec'),
 (.17,.783,'82e7e6'),(.26,.796,'69dbec'),(.365,.80,'63c5e9'),
 (.437,.805,'5ea8d6'),(.464,.816,'b7f9ff'),(.471,.829,'ecffff'),
 (.457,.845,'58d8ec'),(.432,.87,'24769c'),(.38,.902,'285583'),
 (.32,.928,'426c9e'),(.235,.955,'3779ae'),(.133,.983,'4194b2'),
 (.06,.997,'63b4c1'),(.001,1,'8bd5d7')]
def parasol(row,a):
    r,h,color=profile[row]
    t=min(1,r*2.18)
    stem=row<7
    fold=sin(37*a+.7*t+sin(3*a))
    ribs=(.067*sin(9*a+2*h)+.037*sin(17*a-3*h)) if stem else .012*fold
    r*=1+ribs+.055*sin(a*3+.3)+.033*sin(a*5+1.8)
    z=h+t**2*(.033*sin(a*4-1)+.021*sin(7*a)+.011*sin(11*a))
    gill=6<=row<=10
    if gill:z+=.018*fold
    dx=.056*sin(h*5)-.048*h
    pigment=1+.105*sin(8*a+h*3)+.062*sin(21*a)
    if gill:pigment*=.73+.26*fold
    return ((dx+r*cos(a),r*sin(a)*.93,z),[min(1,c*pigment) for c in rgb(color)])
loft('Parasol',range(len(profile)),148,parasol)

# Ribbed spiral with a flared lip and an inner return at the mouth.
def whorl(t,a):
    u=min(1,t)
    th=u*2.24*tau-.5
    r=exp((u-1)*2.34)
    w=.46*r*(1+.043*sin(u*222)+.021*cos(a*10+u*7))
    if t>1:w*=1-(t-1)*4
    distance=r+w*cos(a)
    xyz=(distance*cos(th),w*1.16*sin(a),distance*sin(th))
    ink=.68+.27*cos(u*75)+.13*sin(a*11)+.18*sin(u*222)
    if t>.999:ink*=.28
    return xyz,[c*ink for c in rgb('efc995')]
loft('Whorl',[i/240 for i in range(241)]+[1.04,1.09,1.16,1.23],32,whorl)
bpy.ops.export_scene.gltf(filepath=str(Path(__file__).with_name('understory.glb')),
    export_format='GLB',use_selection=True,export_materials='NONE',
    export_vertex_color='ACTIVE',export_normals=True,export_yup=True)
