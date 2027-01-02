from pathlib import Path
import bpy as B, math as M
from math import sin,cos,radians,pi,sqrt
from mathutils import Vector as V, Matrix
if not B.app.background:raise RuntimeError('Run in a background process.')
D=Path(__file__).resolve().parent
B.ops.wm.open_mainfile(filepath=str(D.parent/'vroid-refine'/'Daqianlu-Rest.blend'))
B.context.preferences.filepaths.save_version=0
s=B.context.scene
import sys
draft='draft' in sys.argv
camera=s.camera
cam=camera.data
line=B.context.view_layer.freestyle_settings.linesets[0]
ink=B.data.collections['Ink contours']
kit=(D.parent/'human-kit'/'kit.py').read_text(encoding='utf-8-sig')
def extract(start,end):
 i=kit.index(start)
 return kit[i:kit.index(end,i)]
exec(extract('def rgb(',"group('00 Base"))
exec(extract('def view(yaw','def choose'))
root=B.data.objects['Bai • dressed']
# The source is read-only. This scene contains only the dressed mesh plus camera.
for obj in list(B.data.objects):
 if obj not in (root,camera) and (obj.parent!=root or obj.hide_render):B.data.objects.remove(obj,do_unlink=True)
for c in list(B.data.collections):
 if not c.all_objects:B.data.collections.remove(c)
base=list(root.children)
fringe=B.data.objects['Bai • Hair']
variants=[root]
def clone(tag):
 group(tag)
 r=B.data.objects.new(tag,None);G.objects.link(r)
 for ob in base:
  if ob==fringe:continue
  child=ob.copy();child.parent=r
  G.objects.link(child)
  if ob.name in ink.objects:ink.objects.link(child)
 return r
variants.append(clone('B | hand-shaped hair'))
variants.append(clone('C | hair and outer layer'))
for i,r in enumerate(variants):r.location.x=(i-1)*1.985
pal.update(hair='33242a',coal='2a2125',glow='68483b',dark='20191d',edging='885431',ivory='fff8e9',taupe='cebca4',flax='e6d8c1',umber='75452c',sage='407963',ochre='c6964b',crimson='b12b1c')
def finish(parent,edges):
 for ob in list(G.objects):
  ob.parent=parent
  if ob.name.startswith(edges):ink.objects.link(ob)
for idx in (1,2):
 group('Hair '+str(idx))
 exec(extract('rows=[]\nfor k in range(12):','for a in range(2):'))
 exec('if True:\n'+extract('  for i in range(-2,3):\n   x=i*.146',' else:\n  for t in [-1,1]:'))
 for obj in G.objects:
  for v in obj.data.vertices:
   x,y,z=v.co
   if obj.name.startswith('Long fall'):
    v.co=(x*.982,y*.91,z)
   else:
    v.co=(x*.944,y*.908,3.05+(z-3.05)*.946)
 finish(variants[idx],('Hair cap','Temple','Bang','Side fringe','Long fall','Tendril'))
group('C | Cloth')
# Woven bands laid along the flare of the cuff, uppermost row of each lining and diagonal facing.
for t in [-1,1]:
 axis=V((t*.021,-.029,-.067)).normalized()
 b=V((0,1,0));b=(b-axis.dot(b)*axis).normalized()
 u=t*axis.cross(b)
 def rim(d):
  centre=V((t*.61,-.205,1.594))-d*axis
  return [centre+(.221-d*.16)*u*cos(k*pi/24)+(.196-d*.051)*b*sin(k*pi/24) for k in range(48)]
 for offset,w,c in [(.103,.024,'ochre'),(.147,.010,'taupe')]:
  skin('Silk band',[rim(offset),rim(offset+w)],c,sub=0,close=False)
 # Wide double lapel, held down by the waist wrap.
 pts=[(t*.135,-.127,2.55),(t*.18,-.215,2.42),(t*.085,-.327,2.271),(-t*.016,-.344,2.138),(-t*.215,-.21,1.846)]
 if t<0:pts=pts[:3]+[(0,-.308,2.179)]
 tube('Border',pts,.077,'umber',flat=.4)
 tube('Folded collar',[(x,y-.017,z) for x,y,z in pts],.063,'ivory',flat=.43)
 tube('Thread',[(x+.025*t,y-.047,z) for x,y,z in pts],.009,'ochre',flat=.62)
# Narrow overlap sweeping down the skirt.
def trim(theta,rad,dep,z,offset):
 scale=1+.051*cos(12*theta)
 return ((rad+offset)*sin(theta)*scale,-(dep+offset)*cos(theta)*scale,z)
spec=[(.379,.573,.429,.386),(.449,.56,.415,.318),(.72,.522,.384,.11),(1.015,.466,.354,-.073),(1.35,.37,.285,-.258),(1.653,.307,.222,-.528)]
for side,w,off,c in [(-.065,.048,.014,'taupe'),(.005,.071,.023,'ivory'),(.079,.019,.025,'ochre')]:
 rows=[[trim(theta+side+w*(k/3-1),r,d,z,off) for k in range(7)] for z,r,d,theta in spec]
 mesh('Overlapping silk',sum(rows,[]),[(j*7+k,j*7+k+1,j*7+k+8,j*7+k+7) for j in range(5) for k in range(6)],c,sub=1)
# Front knot and tails
for t in (-1,1):
 tube('Loop',[(t*.044,-.27,1.767),(t*.124,-.28,1.812),(t*.217,-.221,1.791),(t*.156,-.27,1.726),(t*.056,-.264,1.747)],.021,'crimson')
 tube('Leaf chain',[(t*.036,-.456,.423),(t*.144,-.441,.465),(t*.238,-.407,.588),(t*.243,-.36,.65)],[.003,.013,.009,.001],'ochre')
 for k in range(3):
  ball('Sprig',(t*(.127+.046*k),-.446+k*.015,.464+.054*k),(.019,.009,.045),'ochre',turn=t*(-.47 if k!=1 else 1.1))
finish(variants[2],('Border','Loop'))
s.cycles.samples=6 if draft else 16
def render(label,angle,tilt,h):
 view(0,tilt)
 for r in variants:r.rotation_euler.z=radians(angle)
 s.render.resolution_y=h;s.render.resolution_x=round(h*1.37)
 cam.ortho_scale=4.48*s.render.resolution_x/h
 line.linestyle.thickness=max(1.0,h*.00326)
 s.render.filepath=str(D/(label+'.png'))
 B.ops.render.render(write_still=True)
render('Back',158,22,430)
s.cycles.pixel_filter_type='BOX'
render('Small',0,20,74)
render('Near',0,20,164)
s.cycles.pixel_filter_type='BLACKMAN_HARRIS'
render('Angle',43,20,522)
render('Compare',0,20,620)


s.render.filepath='//Compare.png'
B.ops.wm.save_as_mainfile(filepath=str(D/'Three-Studies.blend'),compress=True)
def bailu():
 view(0,20)
 cam.ortho_scale=786/37.7
 s.render.resolution_x=786;s.render.resolution_y=302
 line.linestyle.thickness=1.20
 for i,r in enumerate(variants):
  r.location.x=(-5.85,-1.95,1.95)[i]
  r.rotation_euler[2]=0
 img=B.data.images.load(str(D.parent/'figures'/'bailu-alchemy.png'))
 w,h=img.size
 B.context.view_layer.update()
 B.ops.mesh.primitive_plane_add(size=1)
 card=B.context.object
 card.matrix_world=camera.matrix_world @ Matrix.Translation(((w*.5-597)/37.7,(577-h*.5)/37.7,-16)) @ Matrix.Diagonal((w/37.7,h/37.7,1,1))
 mat=B.data.materials.new('Bailu');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
 tx=nt.nodes.new('ShaderNodeTexImage');tx.image=img;tx.interpolation='Closest';s.cycles.pixel_filter_type='BOX'
 em=nt.nodes.new('ShaderNodeEmission');op=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(tx.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],op.inputs[0]);card.data.materials.append(mat)
 pal['shadow']='635953'
 for o in B.data.objects:
  if o.name.startswith('Foot shadow'):
   o.data.materials[0]=material('shadow')
   o.scale.x=1.12;o.scale.y=1.23
 s.render.filepath=str(D/'Bailu.png')
 B.ops.render.render(write_still=True)
bailu()

# Also deliver a minimal static model with no images, extension, or separate files needed to render.
B.ops.wm.open_mainfile(filepath=str(D/'Three-Studies.blend'))
s=B.context.scene
chosen=B.data.objects['B | hand-shaped hair']
for ob in list(B.data.objects):
 if ob not in (s.camera,chosen) and ob.parent!=chosen:B.data.objects.remove(ob,do_unlink=True)
for c in list(B.data.collections):
 if not c.all_objects:B.data.collections.remove(c)
chosen.location.x=0
s.camera.data.ortho_scale=4.48
s.render.resolution_x=384;s.render.resolution_y=620
s.render.filepath='//Bai.png'
s['D52']='B • Static character only. Hair uses D48. Face proportions and posed hands derive from D51.'
if 'D51' in s:del s['D51']
B.data.orphans_purge(do_recursive=True)
B.ops.wm.save_as_mainfile(filepath=str(D/'Bai.blend'),compress=True)

