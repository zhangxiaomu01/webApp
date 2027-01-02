"""D51 • Render imported VRoid characters in the project wardrobe. Run capture.py first."""
import bpy as B, bmesh, sys, math as M
from math import pi,sin,cos,radians,sqrt
from mathutils import Vector as V, Matrix
from pathlib import Path
if not B.app.background: raise RuntimeError('Use Blender in background mode.')
D=Path(__file__).resolve().parent
cache=D.parents[3]/'.godot/testing/d50'
B.ops.wm.open_mainfile(filepath=str(cache/'import.blend'))
B.context.preferences.filepaths.save_version=0
full=False
source=list(B.data.objects)
# Reuse D48's geometry constructors and separate wardrobe without its dummy heads or rig.
kit=(D.parent/'human-kit'/'kit.py').read_text(encoding='utf-8-sig')
def piece(start,end):
 i=kit.index(start)
 return kit[i:kit.index(end,i)]
exec(piece('s=B.context.scene',"group('00 Base"))
exec(piece('def coat(', "for t in [-1,1]:\n group('60 Hands"))
exec(piece("cam=B.data.cameras.new", "def choose"))
s.cycles.transparent_max_bounces=48
s.cycles.samples=18
s.render.use_persistent_data=True
s.render.film_transparent=False
s.world.color=rgb('ede5d4')
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(*rgb('eee7d8'),1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=1
s.render.image_settings.color_depth='8'
line.linestyle.color=rgb('321f22')
line.select_by_collection=True
ink=B.data.collections.new('Ink contours')
s.collection.children.link(ink)
line.collection=ink
line.collection_negation='INCLUSIVE'
def paint(m):
 # Preserve original UVs, alpha and albedo, replace MToon preview with a warm illustration ramp.
 img=m.vrm_addon_extension.mtoon1.pbr_metallic_roughness.base_color_texture.index.source
 assert img and img.has_data or img and img.packed_file
 hair='_HAIR' in m.name
 face='_SKIN' in m.name
 pal['pigment']='ffffff'
 mats.pop('pigment',None)
 newmat=material('pigment')
 newmat.name='Ink '+m.name.split(' (')[0]
 nt=newmat.node_tree;new=nt.nodes.new;link=nt.links.new
 ramp=next(n for n in nt.nodes if n.type=='VALTORGB')
 cm=['edb184','ffca99','ffdbac','ffdfb4','ffe4be','ffeacb'] if face else (['6f696c','a69890','cbb8a8','eedaba','ffecc9','fff6e0'] if hair else ['fbf0dc']*6)
 for e,c in zip(ramp.color_ramp.elements,cm): e.color=(*rgb(c),1)
 if 'Iris' in m.name:
  for e in ramp.color_ramp.elements:e.color=(.39,.25,.22,1)
 tex=new('ShaderNodeTexImage');tex.image=img;tex.location=(-520,-300)
 mul=new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.location=(20,0)
 link(tex.outputs[0],mul.inputs[1]);link(ramp.outputs[0],mul.inputs[2])
 em=next(n for n in nt.nodes if n.type=='EMISSION');em.location=(250,20)
 out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');out.location=(670,0)
 link(mul.outputs[0],em.inputs[0])
 if hair:
  sheen=new('ShaderNodeMixRGB');sheen.blend_type='ADD';sheen.inputs[0].default_value=1
  sheen.inputs[2].default_value=(*rgb('171218' if a else '231b15'),1)
  link(mul.outputs[0],sheen.inputs[1])
  # Narrow sheen follows each VRoid strand's actual normal and local height.
  coord=new('ShaderNodeTexCoord');coord.location=(-960,360)
  split=new('ShaderNodeSeparateXYZ');split.location=(-680,450);link(coord.outputs['Object'],split.inputs[0])
  band=new('ShaderNodeValToRGB');band.location=(-460,450)
  cr=band.color_ramp;cr.elements.remove(cr.elements[1])
  for j,(height,val) in enumerate([(3.06,0),(3.21,.10),(3.28,.45),(3.30,.2),(3.39,.07),(3.47,0)]):
   e=cr.elements.new(height-3) if j else cr.elements[0];e.color=(val,val,val,1)
  shift=new('ShaderNodeMath');shift.operation='SUBTRACT';shift.inputs[1].default_value=3
  shift.location=(-660,250);link(split.outputs['Z'],shift.inputs[0]);link(shift.outputs[0],band.inputs[0])
  fac=new('ShaderNodeMath');fac.operation='MULTIPLY';fac.location=(80,350)
  dot=next(n for n in nt.nodes if n.type=='VECT_MATH')
  link(dot.outputs['Value'],fac.inputs[0]);link(band.outputs[0],fac.inputs[1])
  tint=new('ShaderNodeMixRGB');tint.blend_type='ADD';tint.location=(330,310)
  tint.inputs[2].default_value=(*rgb('564a49' if not a else '3f5067'),1)
  link(fac.outputs[0],tint.inputs[0]);link(sheen.outputs[0],tint.inputs[1]);link(tint.outputs[0],em.inputs[0])
 transp=new('ShaderNodeBsdfTransparent');transp.location=(200,-160)
 mix=new('ShaderNodeMixShader');mix.location=(480,0)
 link(tex.outputs[1],mix.inputs[0]);link(transp.outputs[0],mix.inputs[1]);link(em.outputs[0],mix.inputs[2])
 link(mix.outputs[0],out.inputs[0])
 return newmat
def rest_fingers(rig,reset=False):
 # Local VRM phalanges are straight in the export. Flex toward the palm, little finger first.
 for side,sign in [('L',1),('R',-1)]:
  for digit,curl in [('Index',.76),('Middle',.90),('Ring',1.08),('Little',1.23),('Thumb',.62)]:
   for joint in (1,2,3):
    b=rig.pose.bones['J_Bip_'+side+'_'+digit+str(joint)]
    rot=Matrix.Rotation(sign*radians((9,27,16)[joint-1]*curl),3,'Y')
    if digit=='Thumb':rot=Matrix.Rotation(sign*radians([28,18,8][joint-1]),3,'Z')@rot
    local=b.bone.matrix_local.to_3x3()
    b.matrix_basis=Matrix.Identity(4) if reset else (local.inverted()@rot@local).to_4x4()
 B.context.view_layer.update()

def arm_path(t):
 # Ring centres in character space. Last two define the forearm tangent and cuff.
 if a and t<0:
  return [V((-x,y,z)) for x,y,z in [(.423,.0,2.267),(.476,-.02,2.112),(.545,-.041,1.947),(.559,-.115,1.794),(.562,-.21,1.667),(.564,-.237,1.61)]]
 if not a:
  return [V((t*x,y,z)) for x,y,z in [(.393,.0,2.267),(.445,-.007,2.106),(.513,-.045,1.943),(.559,-.114,1.791),(.589,-.176,1.661),(.61,-.205,1.594)]]
 return [V((t*x,y,z)) for x,y,z in [
  (.405,.0,2.267),(.47,-.017,2.11),(.52,-.046,1.94),
  (.546,-.107,1.795),(.57,-.174,1.667),(.58,-.202,1.604)]]

def wrist_frame(t):
 path=arm_path(t)
 along=(path[-1]-path[-2]).normalized()
 back=V((0,1,0));back=(back-along*along.dot(back)).normalized()
 outside=t*along.cross(back)
 return path[-1],along,back,outside

def shape_hand(p,t):
 origin,along,back,outside=wrist_frame(t)
 x,y,z=p.co
 # Turn both palms slightly toward the thigh. Thumb points toward front.
 up=Matrix.Rotation(t*radians((49 if t>0 else 55) if a else 47),3,along)@outside
 across=t*up.cross(along)
 along=(along*.56+V((-.055*t,-.20,-.98))*.44).normalized()
 up=t*along.cross(across).normalized()
 across=t*up.cross(along)
 sz=1.68 if a else 1.64
 p.co=origin-.003*along+sz*((abs(x)-wrist)*along+(y-arm_y)*1.21*across+(z-arm_z)*1.34*up)

def face(o,me):
 # Resample the VRM cheek and forehead contours without its large open eye sockets.
 # Keep the head depth tied to the source. Bias jaw curvature separately for the two faces.
 ids={v for f in me.polygons if 'SKIN' in me.materials[f.material_index].name for v in f.vertices}
 pts=[me.vertices[i].co.copy() for i in ids]
 bottom=min(v.z for v in pts);height=max(v.z for v in pts)-bottom
 profile=([(0,.096,.091,-.147),(.035,.206,.179,-.104),(.093,.288,.24,-.085),(.156,.326,.291,-.06),(.272,.356,.336,-.034),(.46,.381,.366,0),(.68,.386,.362,.014),(.8,.32,.305,.027),(.98,.06,.07,.015)] if a else
 [(0,.068,.084,-.135),(.022,.173,.143,-.123),(.096,.296,.265,-.071),(.203,.392,.348,-.026),(.342,.398,.385,0),(.54,.408,.402,0),(.71,.392,.371,.016),(.83,.322,.314,.024),(.98,.065,.093,.021)])
 rows=[]
 for h,w,d,cy in profile:
  sample=[v for v in pts if abs((v.z-bottom)/height-h)<.045 and v.y<-.04]
  if sample:
   w=.74*w+.26*min(w*1.12,max(w*.85,max(abs(v.x) for v in sample)*scale))
   d=.72*d+.28*min(d*1.12,max(d*.85,(-min(v.y for v in sample)+.023)*scale+cy))
  rows.append(ring((2.605 if a else 2.621)+h*(1.026 if a else .944),0,cy,w,d,48))
 skull=skin(name+' • Face',rows,'skin',sub=2)
 skull['VRM source']=o.name;ink.objects.link(skull)
 skull.parent=root
 B.context.view_layer.update()
 target=skull.evaluated_get(B.context.evaluated_depsgraph_get())
 def point(x,z,off=.005):
  ok,pos,normal,_=target.ray_cast(V((x,-1,z)),V((0,1,0)))
  assert ok,(x,z)
  return V((x,pos.y-off,z))
 def line3(label,coords,r,c):
  tube(label,[point(x,z,.011) for x,z in coords],r,c,flat=.66,sub=2)
 for t in (-1,1):
  x=t*(.158 if a else .154);z=2.967 if a else 2.959
  pos=point(x,z)
  ball('Ink eye',pos,(.043 if a else .041,.021,.043 if a else .055),'lash',turn=-t*.106)
  ball('Tea iris',point(x,z-.014,.022),(.023,.009,.019),'iris')
  ball('Catchlight',point(x-.011,z+.014,.026),(.009,.006,.009),'cream')
  line3('Upper eyelid',[(x-t*.053,z+.017),(x-t*.026,z+(.034 if a else .052)),(x+t*.017,z+(.041 if a else .053)),(x+t*.067,z+.043 if not a else z+.048)],[.005,.016,.020,.003],'lash')
  if a:
   line3('Sword brow',[(t*.058,z+.102),(t*.133,z+.113),(t*.204,z+.119),(t*.269,z+.106)],[.008,.021,.019,.003],'brow')
  else:
   line3('Willow brow',[(t*.075,z+.117),(t*.138,z+.137),(t*.207,z+.13),(t*.25,z+.103)],[.005,.017,.016,.002],'brow')
  ball('Ear',(t*.364,-.04,2.906),(.056,.046,.083),'skin')
 z=2.801 if a else 2.797
 line3('Smile',[(-.051,z+.003),(0,z-.007),(.052,z+(.001 if a else .019))],[.004,.012,.005],'mouth')
 for ob in list(G.objects):
  if not ob.parent:ob.parent=root

def fitted(o):
 kind=o.name.split('.')[0]
 me=B.data.meshes.new_from_object(o.evaluated_get(B.context.evaluated_depsgraph_get()))
 if kind=='Face':
  face(o,me);B.data.meshes.remove(me);return
 if kind=='Body':
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=0 or abs(f.calc_center_median().x)<wrist-.076],context='FACES')
  bm.to_mesh(me);bm.free()
  me.materials.clear();me.materials.append(material('skin'))
  for f in me.polygons:f.material_index=0
 else:
  for i,m in enumerate(me.materials):me.materials[i]=paint(m)
 for p in me.vertices:
  x,y,z=p.co;t=1 if x>0 else -1
  if kind=='Body':
   shape_hand(p,t)
  else:
   if y<-.065:
    z+=(.108 if a else .080)*max(0,1-abs(x)/.185)*min(1,max(0,(chin+.421-z)*5.3))
    if a:
     x-=.045*max(0,1-abs(x)/.156)*max(0,min(1,(chin+.43-z)*6))
   k=max(0,min(1,(chin-z)*3.4))
   base=V((x*scale*(1-.22*k),(y-.023)*scale*(1-.54*k)+k*.12,2.596+(z-chin)*scale))
   pivot=V((0,0,2.73))
   p.co=pivot+Matrix.Rotation(radians(-9*(1-k)),3,'X')@(base-pivot)
 me.update()
 ob=B.data.objects.new(name+' • '+kind,me);G.objects.link(ob)
 ob['VRM source']=o.name
 ob.parent=root
 if kind=='Body':
  ink.objects.link(ob)
  ob['left_wrist']=list(arm_path(1)[-1]);ob['right_wrist']=list(arm_path(-1)[-1])
roots=[]
for a,name in enumerate(['Bai','Qing']):
 root=B.data.objects.new(name+' • dressed',None);s.collection.objects.link(root);roots.append(root)
 root.location.x=1.075 if a else -1.075
 root.scale=(1.11,1.045,1.068) if a else (1,1,1)
 chin,scale,wrist,arm_y,arm_z=(1.492,2.175,.6185,.0285,1.4137) if a else (1.319,2.10,.5431,.0255,1.2742)
 pal.update(skin='ffdbaf' if not a else 'f3bd8b',brow='382325',mouth='824334',iris='714129')
 mats.clear()
 rig=next(o for o in source if o.get('source_id')==name and o.type=='ARMATURE')
 rest_fingers(rig)
 group(name+' • VRM')
 for o in source:
  if o.get('source_id')==name and o.type=='MESH':fitted(o)
 rest_fingers(rig,True)
 group(name+' • Inner collar')
 lathe('Neck',[(2.418,.148,.123,0),(2.568,.122,.106,0),(2.755,.117,.121,0)],'skin')
 next(iter(G.objects)).parent=root
 before=set(bind)
 if not a:
  pal.update(silk='f1ecdf',cream='fff6e3',bronze='885f41')
 if a:
  pal.update(coal='20212a',aqua='32566a',deep='172937',blue='212c3b',mint='9ad2bd',hair='22232d',glow='535564',pants='323448',boot='2a2330')
  mats.clear()
 group(name+' • Hairpin')
 pal.update(lining='946747',fold='254254' if a else 'd2c4ac',glint='476779' if a else 'fff9ec',cork='885534',jadeLight='8dcbb3')
 exec('if True:\n'+piece("  ball('Coil'","  for i in range(-2,3):\n   x=i*.146"))
 if a:
  for ob in list(G.objects):
   for v in ob.data.vertices:
    v.co.x*=.74;v.co.z=3.46+(v.co.z-3.56)*1.06
   if ob.name.startswith(('Petal','Pin','Hairpin')):ob.hide_viewport=ob.hide_render=True
  tube('Jade comb',[(-.303,.027,3.637),(.303,.027,3.637)],.019,'gold',sub=0)
  band('Crown',3.618,.18,.188,.19,'deep','head',.135)
  for z in (3.54,3.705):band('Crown edge',z,.185,.193,.025,'gold','head',.135)
  ball('Seal',(0,-.066,3.626),(.062,.025,.074),'mint')
  tube('Coronet ridge',[(-.142,-.017,3.618),(0,-.091,3.84),(.142,-.017,3.618)],[.028,.057,.028],'gold',flat=.6)
  ball('Crest',(0,-.106,3.695),(.043,.017,.047),'jade')
  for i in range(-2,3):
   x=i*.09
   tube('Gathered hair',[(x*.5,.245,3.61),(x,.34,3.2),(x*1.29,.36,2.86),(x*1.4,.343,2.52),(x*1.53+.06,.312,2.12),(x*1.24+.084,.365,1.77+abs(i)*.1)],[.08,.121,.12,.127,.096,.003],'hair' if i%2 else 'coal',flat=.77)
  for t in [-1,1]:
   tube('Side lock',[(.37*t,-.169,3.2),(.402*t,-.098,2.91),(.364*t,-.077,2.693),(.304*t,-.105,2.521)],[.069,.068,.058,.002],'hair')
 else:
  for ob in G.objects:
   for v in ob.data.vertices:
    v.co.z-=.025
    v.co.x*=.89
  for t in [-1,1]:
   ball('Jade drop',(t*.432,-.137,2.821),(.026,.025,.067),'jade')
   ball('Bead',(t*.432,-.137,2.895),(.03,.025,.027),'gold')
 group(name+' • Shoes')
 exec('for t in [-1,1]:\n'+piece(" tube('Leg'","# Face components"))
 exec('if True:\n'+piece(" group('7'","group('80 Weapon"))
 if a:
  # Scholar mantle, secured with twin bronze loops.
  lathe('Mantle',[(2.229,.623,.362,0),(2.267,.636,.362,0),(2.401,.54,.303,0),(2.516,.216,.173,0),(2.55,.177,.156,0)],'deep',sub=1,N=48,r=.017)
  lathe('Standing collar',[(2.402,.217,.228,0),(2.536,.18,.178,0),(2.562,.174,.17,0)],'deep')
  band('Piping',2.523,.189,.189,.028,'gold')
  band('Mantle braid',2.247,.627,.366,.023,'gold')
  for t in [-1,1]:
   ball('Clasp',(t*.055,-.368,2.274),(.068,.024,.066),'gold')
   ball('Enamel',(t*.055,-.392,2.274),(.044,.02,.046),'jade')
  for ob in G.objects:
   if ob.name.startswith(('Lapel facing','Cross lapel','Inner collar')):
    for p in ob.data.vertices:
     if p.co.z>2.33:p.co.y+=.091
   if ob.name.startswith(('Silk sash','Ribbon')):
    for p in ob.data.vertices:p.co.x=.194+(p.co.x-.194)*.42
 if not a:
  for ob in G.objects:
   if ob.name.startswith(('Silk sash','Ribbon')):
    for v in ob.data.vertices:
     v.co.x+=max(0,1.72-v.co.z)*.118-.047*max(0,1-abs(v.co.z-1.367)*3)
     v.co.z+=max(0,1.62-v.co.z)*.192
     v.co.y-=.075
  exec(piece("group('80 Weapon","group('90 Rig"))

  for j in range(6):
   x=-.509-j*.041;z=2.36+j*.066
   tube('Wrap',[(x,.457,z),(x-.013,.457,z+.021)],.046,'gold' if j in (0,5) else 'bronze',sub=0)
  for ob in G.objects:
   for v in ob.data.vertices:v.co.y-=.121+.055*(v.co.z-1.6)
  tube('Back lashing',[(.045,.165,1.672),(-.043,.37,1.617)],.084,'bronze',sub=0)
  tube('Back lashing',[(.223,.234,1.172),(.224,.389,1.183)],.072,'bronze',sub=0)
 group(name+' • Pleating')
 # The facing and two pinched folds follow the sleeve frames on both sides.
 for t in [-1,1]:
  path=arm_path(t)
  for side in [-1,1]:
   pts=[]
   for j in (1,2,3,4):
    d=([.16,.156,.164,.141,.116,.108] if a else [.155,.17,.173,.187,.194,.197])[j]
    tangent=(path[j+1]-path[j-1]).normalized()
    normal=V((0,-1,0));normal=(normal-tangent*normal.dot(tangent)).normalized()
    u=t*normal.cross(tangent)
    ang=side*(.80-.077*j)
    pts.append(path[j]+normal*cos(ang)*d+u*sin(ang)*d)
   tube('Pleat sleeve',pts,[.001,.016,.011,.002],'fold' if side>0 else 'glint',flat=.53,sub=2)
  if a:
   origin,along,back,outside=wrist_frame(t)
   def cuff(c,w,r):
    rows=[]
    for k in (-w/2,w/2):
     rows.append([origin+(c+k)*along+r*(cos(q)*outside+sin(q)*back) for q in (2*pi*j/24 for j in range(24))])
    return rows
   skin('Cuff wrap',cuff(-.058,.103,.116),'deep',sub=0,close=False)
   skin('Cuff stripe',cuff(-.084,.018,.119),'gold',sub=0,close=False)
  else:
   tube('Pleat side',[(t*.299,-.102,1.744),(t*.29,-.223,1.258),(t*.499,-.219,.422)], [.001,.023,.004],'fold',flat=.5)
 if not a:
  for j in range(3):
   z=1.253-j*.029
   ball('Knot',(-.07,-.362,z),(.026,.025,.023),'gold')
  for j in range(-2,3):
   tube('Fringe',[(-.07,-.373,1.171),(-.066+j*.016,-.405,.956),(-.061+j*.014,-.427,.827)],[.008,.014,.003],'jade' if j%2 else 'jadeLight',flat=.65)
  for t in [-1,1]:
   tube('Silk lapel',[(t*.163,-.144,2.504),(t*.181,-.211,2.413),(t*.07,-.316,2.248),(0,-.317,2.164)],.011,'gold')

 for t in [-1,1]:
  for j in range(3):
   q=t*(.2+j*.347)
   rows=[]
   for z,r,d,w in [(hem+.062,.583,.428,.038),(hem+.168,.56,.418,.07),(.999,.445,.344,.029),(1.624,.314,.227,.002)]:
    rows.append([((r+.001)*sin(b)*(1+.051*cos(12*b)),-(d+.001)*cos(b)*(1+.051*cos(12*b)),z) for b in (q-w,q+w)])
   mesh('Pleat',sum(rows,[]),[(0,1,3,2),(2,3,5,4),(4,5,7,6)],'deep' if a else 'gray')
 if a:
  for t in [-1,1]:
   tube('Cloud trim',[(t*.073,-.375,2.283),(t*.146,-.367,2.31),(t*.216,-.345,2.372),(t*.262,-.308,2.325),(t*.215,-.36,2.317)],[.01,.014,.018,.014,.002],'aqua',flat=.54,sub=2)
   tube('Clasp chain',[(t*.069,-.363,2.297),(t*.119,-.374,2.267),(t*.194,-.35,2.277),(t*.285,-.327,2.311)],[.008,.011,.008,.002],'gold',flat=.7,sub=2)
 else:
  for t in [-1,1]:
   ball('Lotus',(t*.061,-.121,3.649),(.047,.025,.027),'light',turn=-t*.49)
  ball('Coronet stone',(0,-.154,3.65),(.039,.027,.048),'jadeLight')
 for ob in set(bind)-before:
  ob.parent=root
  if not ob.name.startswith(('Pleat','Silk lapel','Fringe','Cuff stripe','Cloud trim','Clasp chain')):ink.objects.link(ob)
  if bind[ob]=='coat':
   if not ob.name.startswith('Continuous'):
    ob.hide_render=ob.hide_viewport=True
    continue
   me=ob.data
   start=len(me.vertices)-168
   me.materials.append(material('deep' if a else 'bronze'))
   for f in me.polygons:
    if min(f.vertices)>=start and (min(f.vertices)-start)//14%6==4:f.material_index=1
   for side,t in enumerate([-1,1]):
    path=arm_path(t)
    for j,loc in enumerate(path):
     tangent=(path[min(5,j+1)]-path[max(0,j-1)]).normalized()
     back=V((0,1,0));back=(back-tangent*back.dot(tangent)).normalized()
     across=t*tangent.cross(back)
     width=([.176,.169,.176,.141,.116,.108] if a else [.153,.158,.168,.191,.209,.22])[j]
     depth=([.16,.156,.164,.141,.116,.108] if a else [.155,.17,.173,.187,.194,.197])[j]
     for i in range(14):
      q=(i-2)*2*pi/14
      me.vertices[start+(side*6+j)*14+i].co=loc+back*sin(q)*depth-across*cos(q)*width
    end=start+(side*6+5)*14
    loop=[me.vertices[end+i].co.copy() for i in range(14)]
    origin,along,back,across=wrist_frame(t)
    for n,seq,c in [('Gilt edging',[(1.01,-.014),(1.015,.007)],'gold'),('Lining',[(1,.004),(.90,.004),(.71,-.021),(.39,-.042),(.21,-.055)],'aqua' if a else 'lining')]:
     lip=skin(n,[[origin+f*(p-origin)+k*along for p in loop] for f,k in seq],c,sub=1,close=False)
     lip.parent=root
   me.update()
 group(name+' • Shadow')
 ball('Foot shadow',(0,0,-.02),(.671,.411,.017),'gray').parent=root
for o in source:
 o.hide_render=True;o.hide_viewport=True
def render(label,yaw,tilt,height,width=0):
 view(0,tilt)
 for r in roots:r.rotation_euler[2]=radians(yaw)
 s.render.resolution_y=height;s.render.resolution_x=width or round(height*1.16)
 cam.ortho_scale=4.65*s.render.resolution_x/height
 line.linestyle.thickness=max(.97,height*.00315)
 s.render.filepath=str(D/(label+'.png'))
 B.ops.render.render(write_still=True)

def save_studio():
 # Keep original imports fully rigged and separate from the fitted stills.
 for i,key in enumerate(('Bai','Qing')):
  coll=B.data.collections.new('Original VRM • '+key);s.collection.children.link(coll)
  for o in source:
   if o.get('source_id')!=key:continue
   for old in list(o.users_collection):old.objects.unlink(o)
   coll.objects.link(o);o.hide_viewport=False;o.hide_render=False
   if not o.parent:o.location.x=(-1 if not i else 1)*1.1
  coll.hide_viewport=True;coll.hide_render=True
 for obj in B.data.objects:obj.select_set(False)
 B.context.view_layer.objects.active=None
 for screen in B.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    space=area.spaces.active
    space.overlay.show_overlays=False
    space.region_3d.view_perspective='CAMERA'
    space.shading.color_type='MATERIAL'
    space.region_3d.view_camera_zoom=12
 for m in B.data.materials:
  if m.name.startswith('Ink N00'):
   m.diffuse_color=(*rgb('302529' if 'HAIR' in m.name else 'f7c697' if 'SKIN' in m.name else '432e27'),1)
 for img in B.data.images:
  if img.source=='FILE' and not img.packed_file and img.users:img.pack()
 s.render.filepath='//Pair.png'
 s['D51']='F12 • Static wardrobe study. Hidden Original VRM collections contain the two unmodified rigs.'
 B.ops.wm.save_as_mainfile(filepath=str(D/'Daqianlu-Rest.blend'),compress=True)

def plate():
 # A camera-facing plane in the studio uses the unmodified D12 painting as a scale reference.
 view(0,20)
 cam.ortho_scale=640/37.7
 s.render.resolution_x=640;s.render.resolution_y=336
 line.linestyle.thickness=1.23
 for i,r in enumerate(roots):
  r.location.x=(-1 if i==0 else 1)*4.02
  r.rotation_euler[2]=0
 img=B.data.images.load(str(D.parent/'figures'/'bailu-alchemy.png'))
 w,h=img.size
 B.context.view_layer.update()
 B.ops.mesh.primitive_plane_add(size=1)
 card=B.context.object;card.name='Bailu • D12'
 card.matrix_world=camera.matrix_world @ Matrix.Translation(((w*.5-817)/37.7,(577-h*.5)/37.7,-16)) @ Matrix.Diagonal((w/37.7,h/37.7,1,1))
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

def detail(label,z,scale,width=960,height=320,yaw=0,tilt=14):
 view(0,tilt)
 camera.location.z+=z-2
 for r in roots:r.rotation_euler[2]=radians(yaw)
 s.render.resolution_x=width;s.render.resolution_y=height;cam.ortho_scale=scale
 line.linestyle.thickness=1.85
 s.render.filepath=str(D/(label+'.png'));B.ops.render.render(write_still=True)

if 'draft' in sys.argv:
 s.cycles.samples=7
 render('Round5',0,20,575)
 detail('Wrists5',1.57,4.23,1040,248,0,9)
else:
 render('Angle',42,20,530)
 render('Left',-42,20,530)
 render('Back',158,22,530)
 render('Side',90,20,530)
 detail('Wrists',1.57,4.23,1040,248,0,9)
 detail('Eyes',3.17,3.52,940,330,0,10)
 s.cycles.pixel_filter_type='BOX'
 render('Near',0,20,169)
 render('Town',0,23,77)
 s.cycles.pixel_filter_type='BLACKMAN_HARRIS'
 render('Pair',0,20,632)
 save_studio()
 plate()

