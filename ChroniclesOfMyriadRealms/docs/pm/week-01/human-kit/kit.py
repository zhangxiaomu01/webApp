"""Daqianlu D48. Run with blender -b --factory-startup -P kit.py -- test|all"""
import bpy as B, math as M, sys, os, json
from math import pi,sin,cos,radians,sqrt
from mathutils import Vector as V, Matrix
from pathlib import Path
D=Path(__file__).resolve().parent
if not B.app.background:
 raise RuntimeError('Use a separate Blender background process to build the study.')
full='all' in sys.argv
B.ops.wm.read_factory_settings(use_empty=True)
s=B.context.scene
s.render.engine='CYCLES'; s.cycles.samples=9 if full else 8
s.cycles.use_denoising=False;s.cycles.max_bounces=0
s.render.resolution_percentage=100;s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard';s.render.use_freestyle=True
ls=B.context.view_layer.freestyle_settings.linesets
line=ls[0] if len(ls) else ls.new('Ink')
line.linestyle=B.data.linestyles.new('Outline')
line.select_crease=False; line.select_border=False;line.select_silhouette=True
line.linestyle.color=(.029,.018,.026);line.linestyle.thickness=1.4
s.render.line_thickness_mode='ABSOLUTE'
s.world=B.data.worlds.new('Paper');s.world.color=(.25,.25,.25)
def rgb(x):
 return tuple(pow(int(x[i:i+2],16)/255,2.2) for i in (0,2,4))
pal=dict(ink='241d27',lash='281920',brow='4d302b',mouth='a15149',skin='ffdbb4',rose='f89b83',ear='d48668',white='fffdf0',coal='2b2024',hair='30232a',glow='674742',dark='18151f',shine='916455',iris='9f572c',sea='3b9484',silk='f9f3df',cream='fff9ed',gray='c5bcae',blue='364660',aqua='40938b',mint='acd9c1',deep='204957',wine='8e2324',red='d84331',gold='e2ae51',light='ffdf8c',bronze='865332',boot='483032',pants='71625e',jade='388e76',steel='9eb5b3')
mats={}
def material(key):
 if key in mats:return mats[key]
 m=B.data.materials.new(key);m.use_nodes=True;mats[key]=m
 c=rgb(pal[key]);m.diffuse_color=(*c,1)
 nt=m.node_tree;nt.nodes.clear();new=nt.nodes.new;link=nt.links.new
 normal=new('ShaderNodeNewGeometry');normal.location=(-650,0)
 dot=new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.45,-.52,.73);link(normal.outputs['Normal'],dot.inputs[0]);dot.location=(-460,0)
 ramp=new('ShaderNodeValToRGB');ramp.location=(-255,0);r=ramp.color_ramp
 r.elements.remove(r.elements[1])
 for i,(p,a) in enumerate([(0,.53),(.075,.68),(.13,.81),(.58,.90),(.61,1),(1,1.07)]):
  e=r.elements.new(p) if i else r.elements[0];e.color=(*(min(1,x*a) for x in c),1)
 link(dot.outputs['Value'],ramp.inputs[0])
 em=new('ShaderNodeEmission');out=new('ShaderNodeOutputMaterial');out.location=(220,0)
 link(ramp.outputs[0],em.inputs[0]);link(em.outputs[0],out.inputs[0]);return m
groups={};bind={}
def group(name):
 global G
 G=B.data.collections.new(name);s.collection.children.link(G);groups[name]=G
def mesh(n,points,faces,col,part='head',smooth=True,sub=0):
 me=B.data.meshes.new(n);me.from_pydata(points,[],faces);me.update()
 ob=B.data.objects.new(n,me);G.objects.link(ob);me.materials.append(material(col))
 if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
 if sub:
  mod=ob.modifiers.new('Silhouette','SUBSURF');mod.levels=mod.render_levels=sub
 bind[ob]=part
 return ob
def skin(n,rows,col,part='head',sub=1,close=True):
 m=len(rows[0]);faces=[]
 for j in range(len(rows)-1):
  for i in range(m):
   a=j*m+i;b=j*m+(i+1)%m;faces.append((a,b,b+m,a+m))
 if close:faces+=[tuple(range(m-1,-1,-1)),tuple(range((len(rows)-1)*m,len(rows)*m))]
 return mesh(n,sum(rows,[]),faces,col,part,sub=sub)
def ring(z,x,y,a,b,N=24,ripple=0):
 return [(x+a*sin(t)*(1+ripple*cos(12*t)),y-b*cos(t)*(1+ripple*cos(12*t)),z) for t in (2*pi*i/N for i in range(N))]
def lathe(n,spec,col,part='head',sub=1,N=24,r=0):
 return skin(n,[ring(z,0,y,a,b,N,r) for z,a,b,y in spec],col,part,sub)
def ball(n,o,size,col,part='head',turn=0,N=16):
 a,b,c=size;R=Matrix.Rotation(turn,3,'Y');rows=[]
 for j in range(11):
  t=(j/10-.5)*3.134
  rows.append([V(o)+R@V(p) for p in ring(c*sin(t),0,0,a*cos(t),b*cos(t),N)])
 return skin(n,rows,col,part,0)
def tube(n,pts,rr,col,part='head',flat=1,sub=1,N=8):
 pts=list(map(V,pts));rows=[];axis=V((0,-1,0))
 for i,o in enumerate(pts):
  d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if abs(axis.dot(d))>.98:axis=V((1,0,0)) if abs(d.x)<.9 else V((0,0,1))
  u=axis.cross(d).normalized();axis=d.cross(u).normalized()
  a=rr[i] if isinstance(rr,list) else rr
  rows.append([o+a*(u*cos(t)+flat*axis*sin(t)) for t in (2*pi*k/N for k in range(N))])
 return skin(n,rows,col,part,sub)
def band(n,z,a,b,h,c,part='root',y=0):
 return lathe(n,[(z-h/2,a,b,y),(z+h/2,a,b,y)],c,part,0)
group('00 Base • Human')
lathe('Face',[(2.65,.065,.10,-.15),(2.69,.22,.235,-.11),(2.79,.35,.355,-.055),(2.95,.419,.416,-.024),(3.17,.44,.44,0),(3.4,.426,.42,.01),(3.58,.25,.29,0),(3.63,.04,.05,0)],'skin',sub=2,N=32)
lathe('Inner tunic',[(1.41,.246,.15,0),(1.7,.234,.149,0),(2.04,.292,.182,0),(2.34,.337,.179,0),(2.43,.25,.155,0),(2.51,.137,.117,0),(2.77,.137,.115,0)],'skin','root')
tube('Mouth',[(-.054,-.398,2.817),(0,-.409,2.803),(.053,-.398,2.816)],[.004,.012,.003],'mouth')
for t in [-1,1]:
 ball('Ear',(t*.41,-.014,2.965),(.083,.058,.116),'skin')
 ball('Earring',(t*.457,-.073,2.86),(.031,.025,.04),'gold')
 ball('Jade',(t*.457,-.073,2.798),(.023,.02,.043),'jade')
 tube('Leg',[(t*.16,0,1.55),(t*.18,0,.85),(t*.19,0,.36),(t*.19,0,.12)],[.148,.144,.115,.088],'pants','root')
 ball('Cloth shoe',(t*.193,-.067,.118),(.136,.231,.112),'boot','root')
 ball('Sole',(t*.193,-.068,.056),(.14,.232,.045),'dark','root')
 tube('Vamp',[(t*.193-.12,-.187,.141),(t*.193,-.21,.229),(t*.193+.12,-.187,.141)],.019,'gold','root')
# Face components are independent, paired in preview.
for a in range(2):
 group('1'+str(a)+' Brows')
 for t in [-1,1]:
  tube('Brow',[(t*.07,-.441,3.115),(t*.16,-.422,3.162 if not a else 3.14),(t*.232,-.386,3.154 if not a else 3.18),(t*.31,-.32,3.132 if not a else 3.174)],[.009,.024,.018,.002],'brow')
 group('2'+str(a)+' Eyes')
 for t in [-1,1]:
  x=.176*t;z=3.003
  ball('Iris',(x,-.411,z),(.049,.025,.079 if not a else .062),'lash')
  ball('Iris color',(x,-.432,z-.021),(.038,.014,.045 if not a else .038),'iris' if not a else 'sea')
  ball('Pupil',(x,-.442,z+.001),(.022,.008,.043 if not a else .036),'ink')
  ball('Catchlight',(x-.012,-.454,z+.023),(.015,.007,.018),'white')
 group('3'+str(a)+' Lashes')
 for t in [-1,1]:
  tube('Wing',[(t*.084,-.445,3.04-a*.024),(t*.127,-.445,3.072-a*.027),(t*.202,-.43,3.078-a*.026),(t*.256,-.395,3.069),(t*.295,-.365,3.08+a*.031)],[.005,.02,.026,.019,.002],'lash')
group('40 Hair • shared fringe')
rows=[]
for k in range(12):
 row=[]
 for i in range(40):
  a=i*pi/20;f=max(0,cos(a));p=(2.33-1.08*f**3)*(1-k/12)
  row.append((.495*sin(a)*sin(p),.029-.509*cos(a)*sin(p),3.126+.555*cos(p)))
 rows.append(row)
rows.append([(x,.029+y,3.681) for x,y,z in ring(0,0,0,.002,.002,40)])
skin('Hair cap',rows,'hair',close=False)
for t in [-1,1]:
 def strand(n,pts,w,col='hair',flat=.54):
  tube(n,[(t*x,y,z) for x,y,z in pts],w,col,flat=flat,sub=2)
 strand('Temple',[(.265,-.255,3.56),(.392,-.255,3.363),(.39,-.229,3.087),(.363,-.23,2.864),(.32,-.25,2.76)],[.06,.157,.095,.055,.001])
 strand('Side fringe',[(.04,-.248,3.636),(.163,-.393,3.515),(.27,-.409,3.324),(.391,-.288,3.13),(.472,-.124,3.095)],[.035,.175,.134,.077,.004])
 strand('Bang',[(.01,-.345,3.55),(.07,-.467,3.405),(.113,-.468,3.265),(.174 if t==1 else .087,-.464,3.137)],[.06,.127,.074,.002])
 strand('Reflected light',[(.12,-.503,3.451),(.174,-.506,3.406),(.22,-.494,3.363)],[.001,.019,.003],'glow')
 strand('Silk glint',[(.272,-.464,3.402),(.311,-.441,3.354),(.361,-.39,3.3)],[.004,.015,.001],'glow')
 strand('Tendril',[(.425,-.18,3.26),(.459,-.131,3.035),(.38,-.23,2.846),(.443,-.194,2.67)],[.02,.025,.024,.001],'coal')
 strand('Sheen',[(.043,-.526,3.432),(.071,-.526,3.37),(.105,-.519,3.312)],[.002,.022,.001],'glow')
 strand('Sheen',[(.137,-.493,3.456),(.21,-.499,3.39),(.284,-.468,3.356)],[.005,.019,.001],'glow')
 strand('Flyaway',[(.051,-.439,3.58),(.192,-.49,3.438),(.321,-.432,3.279),(.383,-.339,3.266)],[.001,.018,.017,.002],'dark')
for a in range(2):
 group('5'+str(a)+(' Twin knots' if a else ' High bun'))
 if not a:
  ball('Coil',(0,.171,3.762),(.282,.256,.238),'hair')
  for i in range(-2,3):
   x=i*.078
   tube('Knot detail',[(x-.101,-.009,3.704),(x-.05,-.114+.016*abs(i),3.784),(x+.057,-.079+.024*abs(i),3.872),(x+.084,.036,3.955)],[.004,.017,.012,.002],'glow',flat=.51)
  band('Coronet',3.625,.244,.224,.066,'gold','head',.14)
  tube('Hairpin',[(-.41,.015,3.606),(.436,-.09,3.77)],.024,'gold','head',sub=0)
  ball('Pin tip',(.421,-.088,3.765),(.05,.04,.046),'light')
  for t in [-1,1]:
   ball('Petal',(t*.062,-.096,3.675),(.065,.044,.033),'light','head',-.55*t)
  ball('Pin stone',(0,-.126,3.677),(.05,.025,.061),'jade')
  for i in range(-2,3):
   x=i*.146
   tube('Long fall',[(x,.235,3.49),(x*1.15,.297,2.96),(x*1.21,.279,2.597),(x*1.67+.079,.357,2.26),(x*1.34+.11,.385,1.90+abs(i)*.063),(x*1.33+.006,.42,1.754+abs(i)*.11)],[.118,.16,.144,.157,.079,.003],'hair' if i%2==0 else 'coal',flat=.8,sub=2)
 else:
  for t in [-1,1]:
   ball('Loop',(t*.378,.089,3.542),(.205,.198,.202),'coal')
   for i in range(5):
    q=i*2*pi/5
    ball('Flower',(t*(.454+.069*cos(q)),-.105,3.506+.069*sin(q)),(.043,.036,.047),'cream')
   ball('Stamen',(t*.454,-.133,3.506),(.04,.025,.041),'gold')
   tube('Tail',[(t*.4,.1,3.54),(t*.53,.16,3.3),(t*.49,.22,2.95),(t*.53,.303,2.62),(t*.424,.324,2.37)],[.101,.149,.083,.104,.003],'hair',flat=.87)
   tube('Cord',[(t*.46,-.05,3.49),(t*.577,.03,3.22),(t*.61,.144,2.87),(t*.573,.19,2.72)],[.02,.038,.03,.006],'red')
# Body with two openings. Each sleeve starts on the exact same 14 vertices as its armhole.
def coat(a,cloth,trim):
 specs=[(1.53,.325,.23),(1.81,.298,.202),(2.016,.36,.253),(2.13,.389,.263),(2.30,.397,.231),(2.406,.37,.192),(2.477,.258,.177),(2.546,.159,.143)]
 rows=[ring(z,0,0,x,y) for z,x,y in specs]
 pts=sum(rows,[]);faces=[]
 for j in range(7):
  for k in range(24):
   if 2<=j<5 and (4<=k<8 or 16<=k<20):continue
   p=j*24+k;q=j*24+(k+1)%24;faces.append((p,q,q+24,p+24))
 for t in [-1,1]:
  c=6 if t==1 else 18
  loop=[(j*24+c+k*t) for j,k in [(2,-2),(2,-1),(2,0),(2,1),(2,2),(3,2),(4,2),(5,2),(5,1),(5,0),(5,-1),(5,-2),(4,-2),(3,-2)]]
  def sleeve(x,y,z,w,h):
   C=V((t*x,y,z)); down=V((-t*.805,0,-.594));back=V((0,1,0))
   return [C+down*(cos(q)*h)+back*(sin(q)*w) for q in [(i-2)*2*pi/14 for i in range(14)]]
  for x,y,z,w,h in [(.425,0,2.253,.166,.166),(.49,-.012,2.113,.166,.181),(.578,-.04,1.927,.175,.192),(.641,-.1,1.775,.151 if a else .197,.148 if a else .237),(.696,-.163,1.632,.128 if a else .216,.125 if a else .259),(.714,-.174,1.59,.119 if a else .224,.116 if a else .263)]:
   r=sleeve(x,y,z,w,h);ids=list(range(len(pts),len(pts)+14));pts+=r
   for i in range(14):
    f=(loop[i],loop[(i+1)%14],ids[(i+1)%14],ids[i])
    faces.append(f if t<0 else f[::-1])
   loop=ids
  w,h=(.128,.126) if a else (.23,.272)
  skin('Edging',[sleeve(.69,-.16,1.65,w,h),sleeve(.72,-.18,1.579,w,h)],trim,'coat',0)
  skin('Hem',[sleeve(.71,-.178,1.599,w+.003,h+.004),sleeve(.722,-.184,1.575,w+.003,h+.004)],'gold','coat',0)
 keep=sorted(set(i for f in faces for i in f));remap={k:j for j,k in enumerate(keep)}
 ob=mesh('Continuous jacket',[pts[i] for i in keep],[tuple(remap[i] for i in f) for f in faces],cloth,'coat',sub=2)
 import bmesh
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
for t in [-1,1]:
 group('60 Hands '+str(t))
 part='fore'+str(t)
 ball('Hand',(t*.746,-.235,1.49),(.09,.106,.132),'skin',part,-t*.269)
 ball('Thumb',(t*.684,-.309,1.51),(.053,.055,.082),'skin',part,-t*.266)
group('61 Covered • arms')
for t in [-1,1]:
 tube('Inner sleeve',[(t*.263,0,2.329),(t*.42,0,2.266),(t*.548,-.031,1.997),(t*.602,-.067,1.902),(t*.705,-.174,1.595),(t*.744,-.219,1.493)],[.077,.119,.099,.096,.075,.066],'pants','coat')
G.hide_viewport=G.hide_render=True
for a in range(2):
 group('7'+str(a)+(' Jade' if a else ' Ivory'))
 cloth,trim,under=('aqua','deep','blue') if a else ('silk','bronze','cream')
 coat(a,cloth,trim)
 hem=.59 if a else .273
 lathe('Underskirt',[(hem-.074,.561,.403,0),(hem,.57,.4,0),(.95,.447,.318,0),(1.69,.28,.20,0)],under,'root',1,48,.039)
 lathe('Overrobe',[(hem,.586,.429,0),(hem+.032,.586,.429,0),(.96,.462,.354,0),(1.56,.318,.236,0),(1.68,.293,.216,0)],cloth,'root',1,48,.052)
 for z,r,c,h in [(hem,.59,trim,.038),(hem+.063,.581,'gold',.014)]:
  lathe('Skirt seam',[(z,r,.432,0),(z+h,r-.006,.428,0)],c,'root',0,48,.051)
 for t in [-1,1]:
  tube('Fold',[(t*.136,-.186,1.665),(t*.178,-.304,1.028),(t*.285,-.375,hem+.07)],[.011,.023,.006],'deep' if a else 'gray','root')
  tube('Inner collar',[(t*.119,-.08,2.553),(t*.16,-.19,2.435),(t*.06,-.274,2.279),(0,-.279,2.202)],.046,under,'root')
 for t in [-1,1]:
  path=[(t*.164,-.04,2.549),(t*.21,-.173,2.421),(t*.108,-.263,2.276),(-t*.016,-.295,2.118),(-t*.215,-.189,1.836)]
  if t<0:path=path[:3]+[(0,-.266,2.17)]
  tube('Cross lapel',path,.062,trim,'root',flat=.48)
  tube('Lapel facing',[(x,y-.024,z) for x,y,z in path],.043,'mint' if a else 'cream','root',flat=.4)
 band('Sash',1.774,.328,.24,.185,'deep' if a else 'bronze')
 for z in [1.69,1.853]:band('Braid',z,.333,.248,.022,'gold')
 band('Waist tie',1.76,.348,.253,.065,'red' if not a else 'mint')
 ball('Buckle',(0,-.257,1.774),(.108,.04,.085),'gold','root')
 ball('Buckle jade',(0,-.293,1.774),(.065,.027,.055),'jade','root')
 tube('Silk sash',[(.185,-.212,1.77),(.307,-.293,1.606),(.328,-.351,1.224),(.609,-.346,.983),(.692,-.354,.789),(.641,-.334,.673)],[.053,.081,.081,.077,.05,.009],'mint' if a else 'red','root',flat=.24,sub=2)
 tube('Ribbon',[(.194,-.199,1.765),(.209,-.295,1.47),(.553,-.34,1.019),(.443,-.377,.789)],[.034,.053,.044,.003],'deep' if a else 'wine','root',flat=.23)
 tube('Pendant cord',[(-.055,-.279,1.737),(-.07,-.338,1.398)],.013,'gold','root',sub=0)
 ball('Pendant',(-.07,-.341,1.372),(.063,.047,.114),'jade','root')
 ball('Gilt bead',(-.07,-.353,1.496),(.037,.037,.037),'light','root')
 # Flower and leaf motif on the visible pleats
 for t in [-1,1]:
  for k in range(2):
   x=t*(.315+.04*k);z=hem+.133+k*.08
   y=-.425*sqrt(1-(x/.56)**2)+.018*k-.029
   tube('Embroidered stem',[(x-t*.026,y,z-.085),(x,y,z),(x+t*.042,y+.052,z+.107)],.009,'gold','root')
   ball('Embroidered leaf',(x-.039*t,y-.023,z+.032),(.023,.012,.061),'mint' if a else 'gold','root',-.84*t)
   if k<2:
    ball('Embroidered bud',(x+.019*t,y-.005,z+.034),(.018,.012,.027),'light','root',.39*t)
group('80 Weapon • sheathed')
def haft(A,C,width,col):
 tube('Jian',[(x,.457,z) for x,z in [A,C]],width,col,'root',sub=0,N=12)
haft((.522,.746),(-.47,2.313),.059,'blue');haft((-.484,2.32),(-.766,2.774),.044,'wine')
haft((-.361,2.414),(-.61,2.251),.046,'gold')
haft((.545,.701),(.498,.784),.066,'gold');haft((-.454,2.29),(-.422,2.23),.065,'gold')
ball('Pommel',(-.765,.458,2.774),(.061,.06,.071),'gold','root')
group('90 Rig')
arm=B.data.armatures.new('Human');rig=B.data.objects.new('Human',arm);G.objects.link(rig)
B.context.view_layer.objects.active=rig;rig.select_set(True);B.ops.object.mode_set(mode='EDIT')
def bone(n,p,q,parent=None):
 b=arm.edit_bones.new(n);b.head=p;b.tail=q
 if parent:b.parent=arm.edit_bones[parent]
bone('root',(0,0,0),(0,0,2.484));bone('head',(0,0,2.484),(0,0,3.78),'root')
for t in [-1,1]:
 p=(t*.335,0,2.27);e=(t*.565,-.041,1.942);q=(t*.748,-.225,1.49)
 bone('arm'+str(t),p,e,'root');bone('fore'+str(t),e,q,'arm'+str(t))
B.ops.object.mode_set(mode='OBJECT');rig.hide_render=True;rig.show_in_front=False
for ob,part in bind.items():
 def weight(n,idx,v):
  if v>0:(ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add(idx,v,'REPLACE')
 if part=='coat':
  for pt in ob.data.vertices:
   x,y,z=pt.co;t=-1 if x<0 else 1
   u=max(0,min(1,(abs(x)-.31)/.151));f=max(0,min(1,(2.069-z)/.284))
   weight('root',[pt.index],1-u);weight('arm'+str(t),[pt.index],u*(1-f));weight('fore'+str(t),[pt.index],u*f)
 else:weight(part,list(range(len(ob.data.vertices))),1)
 mod=ob.modifiers.new('Human','ARMATURE');mod.object=rig;ob.modifiers.move(len(ob.modifiers)-1,0)
 ob.parent=rig
rig.select_set(False)
cam=B.data.cameras.new('Paper');camera=B.data.objects.new('Ortho',cam);s.collection.objects.link(camera);s.camera=camera;cam.type='ORTHO'
def view(yaw,tilt=22):
 a=radians(yaw);t=radians(tilt);target=V((0,0,2))
 camera.location=target+V((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))*10
 camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
def choose(hair,face,outfit,brow=None,lash=None):
 for key,grp in groups.items():
  kind=int(key[0]);choice={1:face if brow is None else brow,2:face,3:face if lash is None else lash,5:hair,7:outfit}.get(kind)
  grp.hide_render=grp.hide_viewport=key.startswith('61') or (choice!=None and int(key[1])!=choice)
def render(n,res=420):
 s.render.resolution_x=res;s.render.resolution_y=res;cam.ortho_scale=4.48
 line.linestyle.thickness=max(.84,res*.0043)
 s.render.filepath=str(D/(n+'.png'))
 B.ops.render.render(write_still=True)
view(0);choose(0,0,0)
# Tuck relaxed upper arms closer to the waist.
def rest():
 for i in [-1,1]:
  b=rig.pose.bones['arm'+str(i)]
  target=V((i*.472,-.27,-.86)).normalized()
  pivot=b.bone.head_local.copy()
  delta=(b.bone.tail_local-b.bone.head_local).normalized().rotation_difference(target).to_matrix().to_4x4()
  b.matrix=Matrix.Translation(pivot)@delta@Matrix.Translation(-pivot)@b.bone.matrix_local
 B.context.view_layer.update()
rest()
def reach(active=True):
 b=rig.pose.bones['arm-1']
 b.matrix_basis.identity()
 B.context.view_layer.update()
 if active:
  p=b.head.copy();v=(b.tail-b.head).normalized()
  rot=v.rotation_difference(V((-.165,-1,.07)).normalized()).to_matrix().to_4x4()
  b.matrix=Matrix.Translation(p)@rot@Matrix.Translation(-p)@b.matrix
 else:rest()
 B.context.view_layer.update()
if not full:
 render('check')
 view(-65);reach();render('reach')
 view(150);render('rear')
 view(28);choose(1,1,1);render('second')
 reach(False);render('jade')
else:
 import itertools, bmesh
 (D/'views').mkdir(exist_ok=True)
 
 report={'blender':B.app.version_string,'bones':list(arm.bones.keys()),'jackets':[],'frames':[]}
 for ob in bind:
  assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in ob.data.vertices), ob.name
  if ob.name.startswith('Continuous jacket'):
   bm=bmesh.new();bm.from_mesh(ob.data)
   unseen=set(bm.verts);components=0
   while unseen:
    components+=1; todo=[unseen.pop()]
    while todo:
     v=todo.pop()
     for e in v.link_edges:
      w=e.other_vert(v)
      if w in unseen:unseen.remove(w);todo.append(w)
   boundary=sum(e.is_boundary for e in bm.edges)
   assert components==1 and boundary==76,(components,boundary)
   report['jackets'].append({'name':ob.name,'components':components,'open_edges':boundary})
   bm.free()
 reach(False);view(0);choose(0,0,0)
 s.render.resolution_x=s.render.resolution_y=640;cam.ortho_scale=4.48;line.linestyle.thickness=2.75
 for area in B.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False
   sp.shading.color_type='MATERIAL';sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10
 s.render.filepath='//Preview.png'
 B.context.preferences.filepaths.save_version=0
 B.ops.wm.save_as_mainfile(filepath=str(D/'Daqianlu-Human.blend'),compress=True)
 for name,yaw,raised in [('front',0,False),('back',158,False),('turn',36,False),('reach',-62,True)]:
  view(yaw);reach(raised)
  for h,b,e,l,c in itertools.product(range(2),repeat=5):
   if name=='back' and b+e+l:continue
   choose(h,e,c,b,l)
   code=f'{h}{b}{e}{l}{c}'
   path='views/'+name+code
   render(path,448)
   report['frames'].append(path+'.png')
 (D/'checks.json').write_text(json.dumps(report,indent=2))


