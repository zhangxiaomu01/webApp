"""D50 • Render imported VRoid characters in the project wardrobe. Run capture.py first."""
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
  link(mul.outputs[0],sheen.inputs[1]);link(sheen.outputs[0],em.inputs[0])
 transp=new('ShaderNodeBsdfTransparent');transp.location=(200,-160)
 mix=new('ShaderNodeMixShader');mix.location=(480,0)
 link(tex.outputs[1],mix.inputs[0]);link(transp.outputs[0],mix.inputs[1]);link(em.outputs[0],mix.inputs[2])
 link(mix.outputs[0],out.inputs[0])
 return newmat
def fitted(o):
 kind=o.name.split('.')[0]
 me=B.data.meshes.new_from_object(o.evaluated_get(B.context.evaluated_depsgraph_get()))
 if kind=='Body':
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index not in (0,4) or
   (abs(f.calc_center_median().x)<wrist-.065 and
    (f.calc_center_median().z<chin-.042 or (f.calc_center_median().z<chin+.02 and abs(f.calc_center_median().x)>.064)))],context='FACES')
  bm.to_mesh(me);bm.free()
 for i,m in enumerate(me.materials):
  if 'CLOTH' not in m.name: me.materials[i]=paint(m)
 for p in me.vertices:
  x,y,z=p.co;t=1 if x>0 else -1
  if kind=='Body' and abs(x)>wrist-.092:
   length=(abs(x)-wrist)*1.51
   axis=V((t*.035,-.56,-.86)).normalized()
   # Thumb faces forward, palm toward the robe.
   u=V((t*.92,.57,-.36)).normalized()
   v=t*axis.cross(u)
   if t<0 and a:
    p.co=V((-.183,-.429,2.048))+V((length*.974,-(z-arm_z)*1.71,-.18*length-(y-arm_y)*1.42))
    continue
   p.co=V((t*.56,-.318,1.61))+length*axis+(y-arm_y)*1.91*u+(z-arm_z)*1.92*v
  else:
   if kind=='Hair' and y<-.078:
    # Clear the brow line while keeping the side locks.
    z+=.073*max(0,1-abs(x)/.181)*min(1,max(0,(chin+.421-z)*5.3))
   k=max(0,min(1,(chin-z)*3.4))
   base=V((x*scale*(1-.22*k)*(1+.10*max(0,1-abs(z-chin)*6)),(y-.023)*scale*(1-.54*k)+k*.12,2.561+(z-chin)*scale))
   pivot=V((0,0,2.73))
   p.co=pivot+Matrix.Rotation(radians(-9*(1-k)),3,'X')@(base-pivot)
 if kind=='Body':
  # Hands inside folded sleeves are occluded. Retain the full source in the hidden VRM.
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<2.38 and not a],context='FACES')
  bm.to_mesh(me);bm.free()
 me.update()
 ob=B.data.objects.new(name+' • '+kind,me);G.objects.link(ob)
 ob['VRM source']=o.name
 ob.parent=root
 if kind=='Body':ink.objects.link(ob)
 if kind=='Face':
  pts=[me.vertices[v].co for p in me.polygons if 'Mouth' in me.materials[p.material_index].name for v in p.vertices]
  y=min(v.y for v in pts)
  z=sum(v.z for v in pts if v.y<y+.018)/sum(v.y<y+.018 for v in pts)
  lip=tube('Lip',[(-.045,y-.028,z+.002),(0,y-.036,z-.009),(.045,y-.028,z+.002)],[.004,.012,.003],'mouth')
  lip.parent=root
for o in source:
 o.hide_render=True;o.hide_viewport=True
roots=[]
for a,name in enumerate(['Bai','Qing']):
 root=B.data.objects.new(name+' • dressed',None);s.collection.objects.link(root);roots.append(root)
 root.location.x=1.075 if a else -1.075
 root.scale=(1.09,1.045,1.053) if a else (1.052,1,1)
 chin,scale,wrist,arm_y,arm_z=(1.492,2.175,.6185,.0285,1.4137) if a else (1.319,2.10,.5431,.0255,1.2742)
 group(name+' • VRM')
 for o in source:
  if o.get('source_id')==name and o.type=='MESH':fitted(o)
 group(name+' • Inner collar')
 lathe('Neck',[(2.418,.148,.123,0),(2.568,.122,.106,0),(2.755,.117,.121,0)],'skin')
 next(iter(G.objects)).parent=root
 before=set(bind)
 if not a:
  pal.update(silk='efe9dc',cream='fff6e3',bronze='885f41')
 if a:
  pal.update(coal='20212a',aqua='32566a',deep='172937',blue='212c3b',mint='9ad2bd',hair='22232d',glow='535564',pants='323448',boot='2a2330')
  mats.clear()
 group(name+' • Hairpin')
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
    v.co.z-=.043
    v.co.x*=.89
  for t in [-1,1]:
   ball('Jade drop',(t*.432,-.137,2.821),(.026,.025,.067),'jade')
   ball('Bead',(t*.432,-.137,2.895),(.03,.025,.027),'gold')
 group(name+' • Shoes')
 exec('for t in [-1,1]:\n'+piece(" tube('Leg'","# Face components"))
 exec('if True:\n'+piece(" group('7'","group('80 Weapon"))
 if not a:
  lathe('Under sleeves',[(1.996,.231,.129,-.45),(2.055,.214,.163,-.452),(2.162,.14,.142,-.443)],'cream')
 else:
  # Scholar mantle, secured with twin bronze loops.
  lathe('Mantle',[(2.229,.65,.362,0),(2.267,.659,.362,0),(2.401,.54,.303,0),(2.516,.216,.173,0),(2.55,.177,.156,0)],'deep',sub=1,N=48,r=.017)
  lathe('Standing collar',[(2.402,.217,.228,0),(2.536,.18,.178,0),(2.562,.174,.17,0)],'deep')
  band('Piping',2.523,.189,.189,.028,'gold')
  band('Mantle braid',2.247,.654,.366,.023,'gold')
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
     v.co.x+=max(0,1.72-v.co.z)*.115
     v.co.z+=max(0,1.62-v.co.z)*.192
     v.co.y-=.06
  exec(piece("group('80 Weapon","group('90 Rig"))

  for j in range(6):
   x=-.509-j*.041;z=2.36+j*.066
   tube('Wrap',[(x,.457,z),(x-.013,.457,z+.021)],.046,'gold' if j in (0,5) else 'bronze',sub=0)
  for ob in G.objects:
   for v in ob.data.vertices:v.co.y-=.121+.055*(v.co.z-1.6)
  tube('Back lashing',[(.045,.165,1.672),(-.043,.37,1.617)],.084,'bronze',sub=0)
  tube('Back lashing',[(.223,.234,1.172),(.224,.389,1.183)],.072,'bronze',sub=0)
 group(name+' • Pleating')
 for t in [-1,1]:
  for j in range(3):
   q=t*(.2+j*.347)
   rows=[]
   for z,r,d,w in [(hem+.062,.583,.428,.038),(hem+.168,.56,.418,.07),(.999,.445,.344,.029),(1.624,.314,.227,.002)]:
    rows.append([((r+.001)*sin(b)*(1+.051*cos(12*b)),-(d+.001)*cos(b)*(1+.051*cos(12*b)),z) for b in (q-w,q+w)])
   mesh('Pleat',sum(rows,[]),[(0,1,3,2),(2,3,5,4),(4,5,7,6)],'deep' if a else 'gray')
 for ob in set(bind)-before:
  ob.parent=root
  if not ob.name.startswith('Pleat'):ink.objects.link(ob)
  if bind[ob]=='coat':
   # Swing individual cross sections of the continuous D48 sleeve into the rest pose.
   jacket=ob.name.startswith('Continuous')
   body_end=len(ob.data.vertices)-168 if jacket else 0
   if a:frames=[(.423,-.005,2.25),(.493,-.052,2.117),(.522,-.159,1.972),(.464,-.321,1.913),(.314,-.412,1.94),(.153,-.434,2.012)]
   else:frames=[(.404,-.004,2.25),(.458,-.044,2.067),(.478,-.132,1.796),(.461,-.301,1.769),(.357,-.414,1.895),(.167,-.449,2.063)]
   for v in ob.data.vertices:
    if jacket and v.index<body_end:continue
    j=(v.index-body_end)//14
    t=(-1 if j<6 else 1) if jacket else (-1 if ob.data.vertices[0].co.x<0 else 1)
    j=j%6 if jacket else 5
    if t<0 or not a:
     q=((v.index-body_end)%14-2)*2*pi/14
     w=([.166,.166,.175,.157,.138,.131] if a else [.166,.166,.175,.192,.216,.226])[j]
     h=([.166,.181,.192,.164,.148,.136] if a else [.156,.158,.167,.19,.208,.209])[j]
     cx,cy,cz=frames[j]
     if a:cz+=.03*j/5
     if not jacket:
      if ob.name.startswith('Hem'):cx=.13 if v.index<14 else .11;w+=.012;h+=.015
      else:cx=.192 if v.index<14 else .117;w+=.009;h+=.011
      if not a:continue
     rot=radians(([30,20,-2,-39,-85,-97] if a else [25,13,-5,-40,-56,-54])[j])
     angle=radians([0,12,41,36,13,0][j])
     v.co=(t*(cx-h*cos(rot)*cos(q)),cy+w*sin(q)*cos(angle)-h*sin(rot)*cos(q)*sin(angle),cz-h*sin(rot)*cos(q)*cos(angle)-w*sin(q)*sin(angle))
     continue
    x,y,z=v.co
    amount=max(0,min(1,(2.2-z)/.57))*min(1,max(0,(abs(x)-.305)/.154))
    v.co.x-=(.143 if x>0 else -.143)*amount
    v.co.y-=.133*amount
   if not a:
    if not jacket:
     ob.hide_viewport=ob.hide_render=True
    else:
     # Dye the last row of the connected sleeve itself. No separate floating rims.
     me=ob.data
     me.materials.append(material('bronze'))
     me.materials.append(material('gold'))
     for f in me.polygons:
      if min(f.vertices)>=body_end and (min(f.vertices)-body_end)//14%6==4:
       f.material_index=1
     for side in [0,1]:
      start=body_end+(side*6+5)*14
      loop=[me.vertices[start+j].co.copy() for j in range(14)]
      lip=skin('Cuff braid',[[p+V((u*(-1 if side else 1),0,u*.74)) for p in loop] for u in [-.017,.009]],'gold',sub=0,close=False)
      lip.parent=root
      lip.modifiers.new('Smooth braid','SUBSURF').render_levels=2
 group(name+' • Shadow')
 ball('Foot shadow',(0,0,-.02),(.671,.411,.017),'gray').parent=root
def render(label,yaw,tilt,height,width=0):
 view(0,tilt)
 for r in roots:r.rotation_euler[2]=radians(yaw)
 s.render.resolution_y=height;s.render.resolution_x=width or round(height*1.16)
 cam.ortho_scale=4.65*s.render.resolution_x/height
 line.linestyle.thickness=max(1.04,height*.0033)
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
 s['D50']='F12 • Static wardrobe study. Hidden Original VRM collections contain the two unmodified rigs.'
 B.ops.wm.save_as_mainfile(filepath=str(D/'Daqianlu-VRoid.blend'),compress=True)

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
 pal['shadow']='554842'
 for o in B.data.objects:
  if o.name.startswith('Foot shadow'):
   o.data.materials[0]=material('shadow')
   o.scale.x=1.12;o.scale.y=1.23
 s.render.filepath=str(D/'Bailu.png')
 B.ops.render.render(write_still=True)

render('Angle',36,23,460)
render('Back',158,23,460)
render('Side',90,20,460)
s.cycles.pixel_filter_type='BOX'
render('Near',0,20,169)
render('Town',0,23,77)
s.cycles.pixel_filter_type='BLACKMAN_HARRIS'
render('Pair',0,20,632)
save_studio()
plate()

