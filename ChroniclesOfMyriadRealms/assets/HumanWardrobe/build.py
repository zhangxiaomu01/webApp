"""D59. Blender 5.3 wardrobe extension of the D57 R9 real-time human.
Run with --background --factory-startup --disable-autoexec --python build.py.
Source geometry stays editable in the .blend with vertex colours and separate fabric slots.
"""
import re, bpy as B, math as M, sys, os, json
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
s.render.resolution_percentage=100;s.render.film_transparent=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard';s.render.use_freestyle=False
ls=B.context.view_layer.freestyle_settings.linesets
line=ls[0] if len(ls) else ls.new('Ink')
line.linestyle=B.data.linestyles.new('Outline')
line.select_crease=False; line.select_border=False;line.select_silhouette=True
line.linestyle.color=(.029,.018,.026);line.linestyle.thickness=1.4
s.render.line_thickness_mode='ABSOLUTE'
s.world=B.data.worlds.new('Paper');s.world.color=(.787,.74,.633)
s.cycles.samples=5;s.render.use_persistent_data=True
B.context.preferences.filepaths.save_version=0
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
  mod=ob.modifiers.new('Silhouette','SUBSURF');mod.levels=mod.render_levels=min(1,sub)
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

pal.update(hair='33242a',coal='2a2125',glow='68483b',dark='20191d',silk='f6eedc',aqua='28676b',deep='193844',blue='233041',bronze='845130',skin='ffd4a4',silver='c5e1dd',edge='faffff',shade='64898e',cord='a83b2b',mint='abd7bf')
pal.update(hair='473538',coal='392932',dark='2d232c',glow='916957',shine='c3976c',skin='ffdfb8',iris='b8733b',boot='654336',sole='493139',bronze='965831',aqua='338584',deep='245262',blue='334a63',silk='fff6e6',hemp='d9b691',liner='ba9c7e',cloud='b8915b',steelblue='4c7187',chestnut='5b4142',braid='785349',rim='eeb162',seagreen='508f8c')
def clamp(a,lo=0,hi=1):return max(lo,min(hi,a))
def T(v):return Matrix.Translation(V(v))
def rot(c,d):return Matrix.Rotation(radians(d),4,c)
def ax(v):return V(v).normalized()
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y
side={-1:'_R',1:'_L'}
hip=V((0,0,1.49));shoulder=V((.299,0,2.30))
def sym(v,t):return V((v[0]*t,v[1],v[2]))
elbow=V((.535,-.046,1.921));wrist=V((.615,-.206,1.551))
knee=V((.185,-.067,.83));ankle=V((.193,0,.166))
pelvis=V((.167,0,1.49))
group('Body')
lathe('Inner tunic',[(1.324,.241,.147,0),(1.5,.258,.16,0),(1.76,.229,.147,0),(2.04,.279,.174,0),(2.32,.304,.151,0),(2.43,.214,.127,0),(2.495,.125,.104,0),(2.73,.113,.105,0)],'skin','torso')
for t in (-1,1):
 tag=side[t]
 tube('Leg',[(t*.187,-.052,.598),(t*.193,-.01,.37),(t*.193,0,.127)],[.1,.085,.082],'pants','leg'+tag)
 tube('Arm',[sym(p,t) for p in ((.266,0,2.328),shoulder,(.45,-.026,2.09),elbow,(.57,-.115,1.78),wrist,(.615,-.206,1.52))],[.055,.091,.075,.066,.061,.058,.061],'skin','arm'+tag)
 ball('Cloth shoe',(t*.193,-.067,.109),(.134,.246,.109),'boot','foot'+tag)
 ball('Sole',(t*.193,-.068,.045),(.136,.244,.044),'sole','foot'+tag)
 tube('Vamp',[(t*.193-.117,-.187,.134),(t*.193,-.215,.228),(t*.193+.117,-.187,.134)],.016,'hemp','foot'+tag)
 skin('Shoe welt',[ring(z,.193*t,-.068,.135,.247,20) for z in (.062,.083)],'liner','foot'+tag,0,False)
 tube('Vamp stitch',[(t*.193-.089,-.236,.132),(t*.193,-.273,.19),(t*.193+.089,-.236,.132)],.012,'hemp','foot'+tag)
 # Five separately articulated digits. Grip is authored in hand space.
 w=sym(wrist,t)
 tube('Wrist',[w-Z*.057,w+Z*.015,w+Z*.069],[.059,.061,.052],'skin','hand'+tag,sub=0)
 ball('Palm',w-Z*.062,(.066,.079,.087),'skin','hand'+tag)
 for i,n in enumerate(('index','middle','ring','little')):
  v=w+Y*((i-1.5)*.036)-Z*.115
  lengths=(.052,.04,.032)
  for j,h in enumerate(lengths):
   h=h*[.93,1,.93,.77][i]
   tube(n+str(j),[v+Z*.012,v-Z*h*.46,v-Z*(h+.009)],[.019,.02,.017],'skin',n+str(j)+tag,sub=0,N=8)
   v-=Z*h
  ball('Pad',v,(.017,.017,.02),'skin',n+'2'+tag,N=8)
 v=w+V((-t*.025,-.058,-.036))
 for j,h in enumerate((.059,.053)):
  tube('Thumb',[v+Z*.012,v-Z*h*.5,v-Z*(h+.013)],[.027,.029,.024],'skin','thumb'+str(j)+tag,sub=0)
  v-=Z*h

group('FaceF')
lathe('Face',[(2.571,.074,.101,-.142),(2.613,.146,.147,-.115),(2.705,.255,.247,-.087),(2.838,.363,.337,-.036),(2.964,.399,.382,0),(3.16,.407,.398,0),(3.392,.377,.355,.014),(3.51,.245,.248,.013),(3.57,.05,.05,.01)],'skin',sub=2,N=44)
for t in (-1,1):
 ball('Ear',(t*.372,-.06,2.917),(.062,.048,.086),'skin')
 ball('Drop',(t*.435,-.14,2.817),(.026,.023,.064),'jade')
 ball('Bead',(t*.435,-.14,2.884),(.028,.022,.028),'gold')
 x=.153*t
 ball('Ink',(x,-.352,2.966),(.041,.025,.052),'lash')
 ball('Iris',(x,-.376,2.959),(.026,.012,.023),'iris')
 ball('Pupil',(x,-.382,2.972),(.019,.009,.027),'ink',N=10)
 ball('Glint',(x-.015,-.393,2.984),(.012,.008,.012),'cream',N=8)
 tube('Eyelid',[(.094*t,-.38,2.989),(.125*t,-.378,3.015),(.183*t,-.357,3.012),(.23*t,-.32,2.999)],[.004,.014,.018,.005],'lash')
 tube('Brow',[(.079*t,-.398,3.096),(.135*t,-.387,3.111),(.205*t,-.356,3.094),(.252*t,-.314,3.065)],[.004,.014,.014,.002],'brow')
tube('Nose',[(0,-.374,2.934),(-.005,-.409,2.871),(.014,-.389,2.856)],[.005,.015,.002],'skin')
tube('Mouth',[(-.042,-.37,2.789),(.0,-.379,2.781),(.044,-.37,2.791)],[.003,.012,.003],'mouth')

# Broader mandible, longer chin, straighter eyes with a dark outer wing.
group('FaceM')
lathe('Face',[(2.505,.122,.124,-.144),(2.576,.204,.163,-.126),(2.661,.321,.271,-.085),(2.759,.349,.314,-.051),(2.958,.398,.379,0),(3.16,.405,.398,0),(3.392,.377,.355,.014),(3.51,.245,.248,.013),(3.57,.05,.05,.01)],'skin',sub=2,N=44)
for t in (-1,1):
 ball('Ear',(t*.371,-.052,2.913),(.065,.054,.097),'skin')
 x=.154*t
 ball('Ink',(x,-.353,2.964),(.042,.026,.041),'lash')
 ball('Iris',(x,-.374,2.955),(.027,.012,.019),'iris')
 ball('Glint',(x-.011,-.392,2.975),(.012,.008,.012),'cream',N=8)
 tube('Lid',[(.076*t,-.374,2.967),(.123*t,-.375,2.996),(.185*t,-.347,2.997),(.213*t,-.332,2.998),(.246*t,-.302,3.017)],[.003,.014,.014,.015,.002],'lash')
 tube('Brow',[(.068*t,-.398,3.059),(.095*t,-.39,3.078),(.18*t,-.365,3.101),(.211*t,-.35,3.109),(.264*t,-.298,3.086)],[.012,.024,.028,.021,.003],'brow')
tube('Mouth',[(-.062,-.38,2.746),(-.01,-.39,2.749),(.066,-.377,2.756)],[.003,.012,.003],'mouth')
tube('Nose',[(0,-.372,2.938),(-.005,-.417,2.858),(.016,-.379,2.835)],[.007,.016,.002],'skin')

def lock(n,i,pts,rr,col):
 return tube(n,pts,rr,col,'fall'+('_L' if i>0 else '_R' if i<0 else '_C'),flat=.80,sub=1)
for pony in [False, True]:
 group('HairPony' if pony else 'HairLong')
 rows=[]
 for k in range(12):
  row=[]
  for i in range(40):
   a=i*pi/20;f=max(0,cos(a));p=(2.33-1.08*f**3)*(1-k/12)
   row.append((.495*sin(a)*sin(p),.029-.509*cos(a)*sin(p),3.126+.555*cos(p)))
  rows.append(row)
 rows.append([(x,.029+y,3.681) for x,y,z in ring(0,0,0,.002,.002,40)])
 skin('Hair cap',rows,'hair',close=False)
 # Broken contour above the temples. Arc endpoints follow the curvature of the cap.
 for t in [-1,1]:
  for i in range(5):
   pts=[]
   for j in range(7):
    h=.22+j*.203
    a=.43+i*.563+.19*sin(h*1.94)+.12*t
    pts.append((t*.5*sin(a)*sin(h),.029-.513*cos(a)*sin(h),3.126+.558*cos(h)))
   tube('Silk glint track',pts,[.002,.009,.018,.021,.013,.008,.001],('braid','dark','braid','chestnut','dark')[i],flat=.79,N=6)

  def strand(n,pts,w,col='hair',flat=.54):
   tube(n,[(t*x,y,z) for x,y,z in pts],w,col,flat=flat,sub=2)
  strand('Temple',[(.265,-.255,3.56),(.392,-.255,3.363),(.39,-.229,3.087),(.363,-.23,2.864),(.32,-.25,2.76)],[.06,.157,.095,.055,.001])
  strand('Side fringe',[(.04,-.248,3.636),(.163,-.393,3.515),(.27,-.409,3.324),(.391,-.288,3.13),(.472,-.124,3.095)],[.035,.175,.134,.077,.004])
  strand('Temple edge',[(.29,-.315,3.526),(.417,-.359,3.301),(.414,-.299,3.094),(.392,-.29,2.912),(.333,-.323,2.785)],[.002,.023,.027,.017,.001],'chestnut')
  strand('Tendril curl',[(.353,-.344,3.273),(.369,-.332,3.064),(.36,-.301,2.919),(.398,-.322,2.772),(.433,-.287,2.741)],[.033,.025,.019,.012,.001],'coal')
  strand('Tendril sheen',[(.338,-.406,3.36),(.388,-.352,3.271),(.391,-.327,3.157)],[.002,.016,.002],'glow')
  strand('Tendril wisp',[(.42,-.21,3.244),(.452,-.201,2.963),(.417,-.227,2.832),(.48,-.205,2.688),(.46,-.18,2.592)],[.008,.019,.016,.013,.001],'braid')
  strand('Bang crest',[(.02,-.266,3.613),(.072,-.371,3.544),(.145,-.457,3.448),(.224,-.479,3.36),(.325,-.385,3.211)],[.004,.027,.028,.02,.001],'chestnut')

  if pony:
   strand('Bang',[(.005,-.345,3.55),(.045,-.444,3.476),(.183,-.453,3.342),(.29,-.389,3.21),(.376,-.31,3.04)],[.056,.113,.112,.059,.002])
   strand('Sheen',[(.056,-.488,3.472),(.132,-.507,3.409),(.216,-.493,3.334)],[.002,.018,.001],'glow')
   strand('Flyaway',[(.034,-.456,3.532),(.158,-.5,3.381),(.302,-.409,3.174),(.302,-.39,3.008)],[.002,.017,.014,.001],'dark')
   strand('Tendril',[(.425,-.18,3.26),(.453,-.146,3.035),(.393,-.225,2.872),(.367,-.221,2.771)],[.02,.027,.019,.001],'coal')
   continue
  strand('Bang',[(.01,-.345,3.55),(.081,-.463,3.399),(.122,-.468,3.269),(.181 if t==1 else .098,-.464,3.102)],[.06,.127,.074,.002])
  if t==1:strand('Bang central',[(.013,-.413,3.509),(.027,-.519,3.392),(.048,-.502,3.192),(-.01,-.451,3.122)],[.002,.054,.031,.002],'hair')
  strand('Bang rim',[(.026,-.424,3.545),(.076,-.535,3.39),(.101,-.516,3.258),(.153 if t==1 else .094,-.485,3.147)],[.001,.014,.013,.001],'braid')
  strand('Reflected light',[(.12,-.503,3.451),(.174,-.506,3.406),(.22,-.494,3.363)],[.001,.019,.003],'glow')
  strand('Silk glint',[(.272,-.464,3.402),(.311,-.441,3.354),(.361,-.39,3.3)],[.004,.015,.001],'glow')
  strand('Tendril',[(.425,-.18,3.26),(.459,-.131,3.035),(.38,-.23,2.846),(.443,-.194,2.67)],[.02,.025,.024,.001],'coal')
  strand('Sheen',[(.043,-.526,3.432),(.071,-.526,3.37),(.105,-.519,3.312)],[.002,.022,.001],'glow')
  strand('Sheen',[(.137,-.493,3.456),(.21,-.499,3.39),(.284,-.468,3.356)],[.005,.019,.001],'glow')
  strand('Flyaway',[(.051,-.439,3.58),(.192,-.49,3.438),(.321,-.432,3.279),(.383,-.339,3.266)],[.001,.018,.017,.002],'dark')

 if pony:
  ball('Knot',(0,.235,3.709),(.195,.235,.175),'hair')
  band('Crest',3.671,.213,.254,.084,'wine','head',.219)
  for z in (3.623,3.714):band('Gold rim',z,.215,.257,.018,'gold','head',.219)
  ball('Comb',(0,-.041,3.701),(.092,.057,.097),'gold',N=10)
  ball('Seal',(0,-.093,3.701),(.046,.027,.064),'jade',N=9)
  for t in [-1,1]:tube('Feather',[(t*.029,-.065,3.666),(t*.12,-.014,3.72),(t*.196,.04,3.849)],[.034,.031,.002],'gold',N=6)
  tube('Pin',[(-.278,.104,3.748),(.299,.104,3.763)],.019,'gold',sub=0)
  for i in range(-1,2):
   x=i*.108
   pts=[(x*.58,.311,3.793),(x*.83,.589,3.72),(x,.651,3.452),(x*1.1,.637,3.006),(x*1.11,.595,2.641),(x*.89-.025,.633,2.202+.089*i),(x*.78+.04,.685,1.968+.112*i)]
   lock('Tail',i,pts,[.083,.123,.092,.087,.102,.062,.002],'hair' if i else 'coal')
   lock('Hair glint',i,[(xx+.024,yy+d,zz) for (xx,yy,zz),d in zip(pts,[0,.11,.075,.073,.08,.05,0])],[.001,.011,.009,.004,.008,.006,.001],'glow')
   if i:lock('Knot silk',i,[(x*.77,.371,3.698),(x*1.7,.528,3.543),(x*1.8,.572,3.29),(x*2.34,.621,3.035),(x*2.24,.619,2.76)],[.021,.035,.03,.025,.002],'red')
 else:
  ball('Coil',(0,.171,3.762),(.282,.256,.238),'hair')
  for i in range(9):
   pts=[]
   for j in range(7):
    a=2*pi*i/9-j*.144;h=.34+j*.382
    pts.append((.29*sin(a)*sin(h),.171-.261*cos(a)*sin(h),3.762+.244*cos(h)))
   tube('Knot fold',pts,[.001,.014,.018,.021,.016,.011,.001],'chestnut' if i%2 else 'hair',flat=.76,N=6)
  for i in range(-2,3):
   x=i*.078
   tube('Knot detail',[(x-.101,-.009,3.704),(x-.05,-.114+.016*abs(i),3.784),(x+.057,-.079+.024*abs(i),3.872),(x+.084,.036,3.928)],[.004,.016,.011,.002],'glow' if i in (-1,1) else 'braid',flat=.51)
  band('Coronet',3.625,.244,.224,.066,'gold','head',.14)
  tube('Hairpin',[(-.442,.015,3.619),(.413,-.09,3.749)],.019,'gold','head',sub=0)
  ball('Pin tip',(.41,-.088,3.75),(.038,.031,.036),'light',N=8)
  # Five ivory petals around a celadon centre, with a dark gold underside.
  for i in range(5):
   q=i*2*pi/5
   x=.078*sin(q);z=3.702+.063*cos(q)
   ball('Flower seat',(x,-.121,z),(.052,.024,.069),'bronze','head',q,N=7)
   ball('Petal',(x,-.143,z),(.041,.023,.056),'cream','head',q,N=7)
  ball('Pin stone',(0,-.16,3.702),(.066,.044,.062),'jade',N=9)
  ball('Jade glint',(-.016,-.199,3.724),(.015,.009,.015),'cream',N=7)
  for t in [-1,1]:
   tube('Gold curl',[(t*.082,-.126,3.681),(t*.157,-.119,3.69),(t*.184,-.108,3.746),(t*.134,-.12,3.737)],[.009,.021,.012,.004],'gold',sub=0,N=6)
   ball('Willow',(t*.155,-.131,3.694),(.027,.012,.061),'jade','head',t*.91,N=7)
  for i in range(-2,3):
   x=i*.136
   pts=[(x,.235,3.49),(x*1.141,.38,2.946),(x*1.2+.017,.536,2.568),(x*1.53+.043,.578,2.272+.09*sin(i)),(x*1.52+.094*cos(i*.93),.568+.032*sin(i),1.962+abs(i)*.079),(x*1.31+.114*cos(i*1.73),.588+.085*sin(i*1.41),[2.048,1.887,1.636,1.935,1.814][i+2])]
   lock('Long fall',i,pts,[.118,.153,.138,.142,.083,.003],'hair' if i%2==0 else 'coal')
   lock('Long shading',i,[(xx-.035,yy+d,zz) for (xx,yy,zz),d in zip(pts,[0,.11,.098,.104,.068,0])],[.002,.023,.029,.031,.017,.002],'chestnut')
   lock('Long silk',i,[(xx-.035+sin(8*zz+i)*.016,yy+d,zz) for (xx,yy,zz),d in zip(pts,[0,.125,.12,.126,.075,0])],[.001,.014,.012,.006,.008,.001],'braid')
   if abs(i)==2:
    lock('Wisp',i,[(xx*1.16+.027*sin(5*zz),yy-.053,zz-.102) for xx,yy,zz in pts],[.001,.03,.065,.049,.044,.002],'chestnut')
 for ob in G.objects:
  if bind[ob].startswith('fall'):continue
  elif ob.name.startswith(('Temple','Hair cap','Side fringe','Bang','Tendril','Reflected','Silk glint','Sheen','Flyaway')):
   for v in ob.data.vertices:
    x,y,z=v.co
    shift=clamp((3.325-z)/.26)*clamp((abs(x)-.25)/.083)
    if ob.name.startswith(('Temple','Tendril')):shift*=1.32
    v.co=(x*.916,y*.91+.061*shift,3.05+(z-3.05)*.924+.029*shift)
  else:
   for v in ob.data.vertices:v.co.x*=.89;v.co.z-=.025

pal.update(plum='543957',night='2d243d',mulberry='832f45',ivory='e4d6bf',russet='aa3742',rosewood='4d2b2a',inkline='685449',paper='fffced',copper='ae6e3a',pearl='fde6ad',glaze='398d7a',lagoon='155653',ice='f5feff',mist='d7d9d8',orchid='a0748a',dusk='694564',brass='c59040')
pal.update(inkstone='4f4241',lichen='7f8775',patina='989e88',cattail='ad8e70',
 pale='d1b991',mist='ebdfce',waistink='512f27',vermilion='b33224',wind='d7c8b2',
 silk='f7f0e2',paper='fcf7ee',lake='364851',iris='85482c')
def brushwork(name,project,part):
 # Paint tapered ribbons into the same skinned surface with a few quads per stroke.
 pts=[];faces=[];swatches=[];palette=[]
 def brush(path,width,col,level=0):
  if col not in palette:palette.append(col)
  first=len(pts)
  for i,(x,z) in enumerate(path):
   a=path[max(0,i-1)];b=path[min(len(path)-1,i+1)]
   dx=b[0]-a[0];dz=b[1]-a[1];l=max(.000001,sqrt(dx*dx+dz*dz))
   s=(width[i] if isinstance(width,(tuple,list)) else width)/l
   for t in [-1,1]:pts.append(project(x+t*dz*s,z-t*dx*s,level))
   if i:
    q=first+2*i
    faces.append((q-2,q-1,q+1,q));swatches.append(palette.index(col))
 def finish():
  ob=mesh(name,pts,faces,palette[0],part,False)
  for c in palette[1:]:ob.data.materials.append(material(c))
  for face,c in zip(ob.data.polygons,swatches):face.material_index=c
  return ob
 return brush,finish
def painted_hem(rows,kind):
 # Coordinates sample the pleat rings, so the motifs follow each fold.
 hem=rows[0][0][2]
 def fabric(x,z,level):
  z+=hem
  r=x*64/(2*pi*.56);c=M.floor(r);f=r-c
  for k in range(len(rows)-1):
   lo=rows[k];hi=rows[k+1]
   if z<=hi[0][2]:break
  v=clamp((z-lo[0][2])/(hi[0][2]-lo[0][2]))
  p=(V(lo[c%64]).lerp(V(lo[(c+1)%64]),f)).lerp(V(hi[c%64]).lerp(V(hi[(c+1)%64]),f),v)
  return p+ax((p.x,p.y,0))*(.008+.004*level)
 b,finish=brushwork('Reed garden' if kind==0 else 'Lotus leaves',fabric,'lower')
 def leaf(x,z,dx,dz,w,col):
  b([(x,z),(x+dx*.38+dz*.16,z+dz*.45),(x+dx*.71+dz*.1,z+dz*.76),(x+dx,z+dz)],[.002,w,w*.63,.001],col,2)
 for back in [0,1]:
  o=pi*.56*back
  for t in [-1,1]:
   # The longer front sprig sits opposite the silk tie.
   high=1 if t<0 else .74
   if back:high=1.12 if t>0 else .78
   if kind:high*=.68
   u=o+t*(.432 if back else .387)
   stem=[(u-t*.129,.106),(u-t*.065,.119),(u+t*.014,.164),(u+t*.046,.247*high+.057),(u,.406*high+.052)]
   b(stem,[.003,.011,.011,.008,.001],'cattail' if not kind else 'brass')
   for i,(x,z) in enumerate(stem[1:4]):
    shade=['lichen','patina','cattail'][i] if not kind else ['mint','gold','mint'][i]
    leaf(x,z,t*(.107+i*.013),(.07+.024*i)*high,.024,shade)
    leaf(x,z,-t*(.107-i*.009),(.115+.017*i)*high,.02,'patina' if not kind else 'seagreen')
   # One three-petal blossom, viewed at a slight angle.
   x,z=stem[-1]
   for i in (-1,0,1):leaf(x,z,i*.051,(.067-.027*abs(i))*.89,.018,'pale' if i else 'brass')
   if not kind:
    path=[(o+t*(.195-.116*(v/1.37)),v) for v in (.087,.119,.151,.21,.29,.35,.43,.52,.65,.82,1.01,1.19,1.37)]
    b(path,.011,'cattail',1)
    b([(x-t*.023,v) for x,v in path],.005,'wind',1)
    b([(o+t*.041,.11),(o+t*.087,.132),(o+t*.112,.177),(o+t*.098,.203),(o+t*.074,.194),(o+t*.075,.169)],(.002,.008,.008,.007,.007,.001),'cattail')
  if not kind:
   for j in range(-5,6):
    x=o+j*.152
    b([(x-.058,.096),(x-.027,.113),(x,.105),(x+.022,.092),(x+.06,.099)],[.001,.008,.009,.008,.001],'cattail')
 finish()

# Male collar piece is parented to the same clothes rig, leaving all sockets in place.
def male_binding():
 group('MaleBinding')
 for t in (-1,1):
  def half(u,z,layer):
   # u runs along the shoulder, z across the guard.
   a=(u-.113)/.465
   v=(z-.2)/.22
   x=.151+.386*a
   height=2.565-.123*a-.088*a*a-.149*v*v-.024*v
   return (x*t,-v*((.115 if v<0 else .17)+.025*sin(pi*a)),height+.004*layer)
  b,done=brushwork('Lamellar shoulder',half,'mantle')
  for j in range(9):
   x=.138+j*.051
   w=.169+.032*sin(j*.349)
   b([(x,.2-w),(x,.2-w*.68),(x,.2-w*.43),(x,.2),(x,.2+w*.43),(x,.2+w*.75),(x,.2+w)],.02551,
     ['brass','inkstone','lake','lake','lake','lake','lake','brass','inkstone'][j])
  for j in (-1,1):
   path=[(.138+k*.051,.2+j*(.169+.032*sin(k*.349))) for k in range(9)]
   b(path,.01,'brass',1)
   b([(x,z-j*.03) for x,z in path],.007,'inkstone',1)
  b([(.25,.29),(.3,.265),(.373,.299),(.414,.27),(.388,.229),(.354,.233),(.369,.251)],(.003,.014,.012,.009,.011,.008,.001),'brass',2)
  b([(.25,.251),(.293,.225),(.326,.247)],(.002,.009,.001),'brass',2)
  done()
  tube('Collar cord',[(t*.16,-.162,2.485),(t*.138,-.226,2.397),(t*.067,-.3,2.26),(t*.022,-.345,2.219)],.028,'lake','torso',N=6)
  tube('Collar thread',[(t*.16,-.179,2.485),(t*.168,-.261,2.397),(t*.091,-.333,2.26),(t*.021,-.366,2.215)],.009,'gold','torso',N=5)
 ball('Collar weight',(0,-.349,2.211),(.057,.023,.067),'brass','torso',N=8)
 ball('Seal',(0,-.37,2.211),(.037,.016,.046),'lagoon','torso',N=8)

male_binding()
def strip(n,rows,col,part):
 # Open textile strip. Border vertices on adjacent color strips coincide.
 m=len(rows[0]);faces=[]
 for j in range(len(rows)-1):
  for i in range(m-1):
   a=j*m+i
   faces.append((a,a+1,a+1+m,a+m))
 return mesh(n,sum(rows,[]),faces,col,part)
def cloud_shoulder():
 # Six lobes sit over the shoulder slope. Bind outer lobes to the upper arms.
 levels=[(2.542,.169,.16),(2.507,.242,.182),(2.479,.318,.217),(2.435,.422,.242),(2.386,.481,.254),(2.342,.54,.267),(2.31,.558,.271)]
 def point(i,q):
  z,w,d=levels[i];f=i/(len(levels)-1)
  z+=f*f*(.048*cos(q*6)-.036*cos(q*2))
  z-=f*.082*abs(sin(q))**4
  z-=f*.019*max(0,cos(q))
  return (sin(q)*w,-cos(q)*d,z)
 for i,c in enumerate(('gold','mulberry','plum','dusk','night','gold')):
  skin('Cloud yoke',[[point(j,k*pi/36) for k in range(72)] for j in [i,i+1]],c,'mantle',0,False)
 for t in [-1,1]:
  for back in [False,True]:
   y=1 if back else -1
   def curl(n,pts,color,r=.009):
    tube(n,[(t*x,y*b,z) for x,b,z in pts],r,color,'mantle',N=6)
   curl('Cloud scroll',[(.189,.249,2.361),(.254,.247,2.35),(.32,.21,2.359),(.368,.196,2.399),(.33,.207,2.411),(.305,.223,2.389),(.318,.231,2.373)],'brass',.011)
   curl('Cloud flame',[(.352,.204,2.366),(.417,.164,2.366),(.426,.149,2.321),(.469,.131,2.31)],'gold')
def outer_panels(short,cloth_rows):
 # Cut draped over-panels by interpolating the shared skirt profile.
 def profile(z):
  for (za,ra,ba),(zb,rb,bb) in zip(cloth_rows,cloth_rows[1:]):
   if z<=zb:
    a=clamp((z-za)/(zb-za))
    return ra+(rb-ra)*a,ba+(bb-ba)*a
  return cloth_rows[-1][1:]
 def sample_point(phi,z,thick):
  r,b=profile(z)
  m=1+.043*cos(12*phi)
  return (sin(phi)*(r*m+thick),-cos(phi)*(b*m+thick),z)
 for t in (-1,1):
  # The travelling garment leaves its lower leg wraps clear.
  for back in (False,True):
   def panel(u,v):
    phi=.025+.491*(1-v)**1.6+(1.51-.388*(1-v))*u
    hem=(.603 if short else .407)+.19*(1-u)**2+.141*u**3+.047*(1+cos(2*pi*u))
    if back:
     phi=pi-phi
     hem-=.078
    z=hem+(1.694-hem)*v
    return sample_point(t*phi,z,.03+.016*(1-v)+.027*sin(v*pi))
   uvalues=[0,.025,.057]+[.057+.923*k/19 for k in range(1,20)]+[1]
   vvalues=[0,.022,.055,.075,.101,.152,.214,.287,.358,.457,.53,.64,.72,.78,.84,.91,1]
   grid=[[panel(u,v) for u in uvalues] for v in vvalues]
   ob=strip('Silk panel',grid,'plum','lower')
   for c in ['gold','mulberry','night','dusk','copper']:ob.data.materials.append(material(c))
   for poly in ob.data.polygons:
    j,i=divmod(poly.index,len(uvalues)-1)
    poly.material_index=1 if j in (0,2) or i==0 else 2 if j==1 or i==1 else 5 if i==len(uvalues)-2 else 3 if i in (2,len(uvalues)-3) else 4 if j==3 else 0
   # Broken-gold ginkgo leaf at either side of the fan.
   for k in range(3):
    u=.32+k*.16
    pos=[]
    for du,dv in [(-.045,.128),(0,.154),(.032,.174),(.032,.217),(.003,.226),(-.008,.21)]:
     x,y,z=panel(u+du,dv+(.042 if k==1 else 0));pos.append((1.027*x,1.027*y,z))
    tube('Ginkgo scroll',pos,[.004,.01,.012,.01,.008,.003],'gold','lower',N=6)
def binding(a):
 # Soft under-collar under the crossing lapels. Each layer has its own facing.
 inner=('mist','blue','night')[a]
 collar=lathe('Under collar',[(2.179,.235,.277,0),(2.323,.233,.259,0),(2.439,.205,.208,0),(2.535,.16,.161,0),(2.59,.133,.132,0)],inner,'torso',1,28)
 for v in collar.data.vertices:
  if v.co.y>0:v.co.y*=.79
 for t in (-1,1):
  fold=[(t*.121,-.089,2.563),(t*.094,-.184,2.478),(t*.024,-.241,2.371),(-t*.055,-.265,2.296)]
  if t<0:fold=fold[:3]+[(0,-.251,2.349)]
  tube('Under collar edge',fold,.034,('inkline','deep','orchid')[a],'torso',flat=.55)
  tube('Under collar fold',[(x,y-.012,z+.003) for x,y,z in fold],.022,('paper','mint','pearl')[a],'torso',flat=.64)
 for t in [-1,1]:
  path=[(t*.147,-.069,2.555),(t*.185,-.197,2.437),(t*.113,-.267,2.314),(-t*.017,-.31,2.174),(-t*.14,-.264,2.014),(-t*.216,-.18,1.836)]
  if t<0:path=path[:3]+[(-.007,-.294,2.163)]
  tube('Cross lapel',path,.082,('inkline','deep','night')[a],'torso',flat=.643)
  tube('Lapel facing',[(x,y-.035,z) for x,y,z in path],.066,('paper','mint','russet')[a],'torso',flat=.614)
  tube('Lapel stitch',[(x+t*.032,y-.07,z+.004) for x,y,z in path],.012,('copper','gold','gold')[a],'torso',flat=.64)
  if a!=1:
   tube('Lapel welt',[(x-t*.044,y-.059,z) for x,y,z in path],.008,'ivory' if a==0 else 'gold','torso',flat=.59)
 if a==2:cloud_shoulder()
def brass_buckle(a):
 band('Sash',1.774,.329,.245,.202,('rosewood','deep','night')[a])
 for z in [1.682,1.858]:
  band('Braid',z,.342,.254,.024,'gold')
 band('Waist tie',1.764,.354,.261,.072,('wine','mint','mulberry')[a])
 for t in (-1,1):
  tube('Clasp wing',[(t*.054,-.273,1.736),(t*.15,-.257,1.738),(t*.178,-.234,1.782),(t*.126,-.266,1.813),(t*.068,-.281,1.8)],.019,'copper','waist')
  ball('Stud',(t*.14,-.26,1.77),(.027,.017,.027),'pearl','waist',N=8)
  if a!=1:
   tube('Knot',[(t*.148,-.243,1.75),(t*.194,-.282,1.812),(t*.251,-.223,1.843),(t*.241,-.215,1.764),(t*.199,-.259,1.732),(t*.165,-.265,1.786)],[.019,.027,.033,.029,.028,.023],'vermilion','waist',N=6)
   tube('Knot shadow',[(t*.156,-.246,1.737),(t*.201,-.271,1.691),(t*.278,-.201,1.718),(t*.248,-.191,1.767)],.027,'wine','waist',N=6)
 ball('Buckle lip',(0,-.265,1.768),(.102,.039,.09),'copper','waist')
 ball('Buckle mount',(0,-.297,1.768),(.085,.022,.076),'gold','waist')
 ball('Buckle jewel',(0,-.316,1.768),(.063,.025,.057),'glaze' if a!=2 else 'russet','waist')
 ball('Buckle glint',(-.018,-.345,1.789),(.014,.008,.014),'ice','waist',N=8)

def coat(a,cloth,trim):
 specs=[(1.53,.325,.23),(1.81,.298,.202),(2.016,.36,.253),(2.13,.357,.263),(2.30,.356,.231),(2.406,.323,.192),(2.477,.233,.177),(2.546,.159,.143)]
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
   C=V((t*x,y,z)); u=ax(sym(wrist-elbow,t));back=ax(Y-u*u.dot(Y));down=-t*u.cross(back)
   # Fouling is most visible with the wrists crossed. Flatten the opening,
   # fan the outer fold, and pull the upper edge close to the wrist.
   f=clamp((1.932-z)/.202)
   def fall(q):
    drape=(.094,.015,.065)[a]
    depth=w*(1-f*(.155,.04,.10)[a])
    drop=f*max(0,sin(q))**2
    return C+down*(cos(q)*h*(1+.048*f*cos(q*4)))+back*(sin(q)*depth*(1+.061*f*sin(3*q))+drape*drop)-u*(drape*(1.71*drop+.14*f*cos(q)))
   return [fall((i-2)*2*pi/14) for i in range(14)]

  for x,y,z,w,h in [(.406,0,2.259,.16,.162),(.476,-.022,2.091,.16,.164),(.52,-.04,1.975,.16,.17),(.542,-.052,1.898,.16,.175),(.562,-.099,1.807,.144 if a else .182,.148 if a else .19),(.584,-.142,1.702,.117 if a else .194,.127 if a else .217),(.595,-.168,1.647,.113 if a else .201,.118 if a else .221),(.604,-.183,1.606,.112 if a else .203,.116 if a else .224)]:
   if a==2:
    swell=clamp((1.943-z)/.202);w+=.055*swell;h+=.079*swell
   r=sleeve(x,y,z,w,h);ids=list(range(len(pts),len(pts)+14));pts+=r
   for i in range(14):
    f=(loop[i],loop[(i+1)%14],ids[(i+1)%14],ids[i])
    faces.append(f if t<0 else f[::-1])
   loop=ids

  w,h=[(.204,.225),(.113,.117),(.168,.196)][a]
  d=ax(wrist-elbow)
  def cuff(offset,k=1):
   x,y,z=wrist+d*(offset-.041)
   return sleeve(x,y,z,k*w,k*h)
  cuff_rows=[(-.107,1.074),(-.088,1.06),(-.064,1.047),(-.037,1.05),(-.017,1.054),(.005,1.05),(.009,.964),(-.041,.61),(-.057,.31)]
  layers=[['inkstone','paper','wind','inkline','pale','inkstone','cattail','inkline'],['gold','deep','seagreen','deep','gold','deep','blue','deep'],['gold','night','mulberry','night','gold','brass','dusk','night']][a]
  for idx,c in enumerate(layers):
   skin('Sleeve facing',[cuff(*row) for row in cuff_rows[idx:idx+2]],c,'cuff'+side[t],0,False)
  if a==0:
   # Dyed cuff border and short creases sampled along the same rings as the facing.
   def margin(u,z,level):
    i=M.floor(u)
    r=cuff(z,1.087+.01*level)
    return V(r[i%14]).lerp(V(r[(i+1)%14]),u-i)
   b,final=brushwork('Cloud stitches',margin,'cuff'+side[t])
   for j in range(7):
    v=j*2
    b([(v,-.074),(v+.48,-.05),(v+.94,-.084),(v+1.32,-.053),(v+1.96,-.073)],(.001,.007,.008,.007,.001),'cattail',0)
    b([(v+.48,-.079),(v+.5,-.071),(v+.53,-.078)],(.002,.007,.002),'brass',1)
   final()
 keep=sorted(set(i for f in faces for i in f));remap={k:j for j,k in enumerate(keep)}
 ob=mesh('Continuous jacket',[pts[i] for i in keep],[tuple(remap[i] for i in f) for f in faces],cloth,'coat',sub=2)
 import bmesh
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()

 sleeves=list(ob.data.vertices)[-224:]
 # The 112 vertices per side are shared with the shoulder opening.
 ob['body_end']=len(ob.data.vertices)-224
for a in range(3):
 group(('RobeWhite','RobeJade','RobePlum')[a])
 cloth,trim,under=[('silk','inkline','ivory'),('aqua','deep','blue'),('night','brass','plum')][a]
 coat(a,cloth,trim)
 hem=(.304,.768,.42)[a]
 skin('Underskirt',[ring(z,0,0,r*(.932 if a==2 else 1),b*(.94 if a==2 else 1),48,.032) for z,r,b in [(hem-.06,.548,.399),(hem,.536,.39),(.95,.39,.269),(1.69,.243,.162)]],under,'root',1,False)
 # The hem and its braiding share edge positions, avoiding ribbons which intersect the skirt.
 cloth_rows=[(hem,.586,.429),(hem+.038,.584,.427),(hem+.06,.577,.423),(hem+.081,.574,.422),(hem+.114,.566,.416),(hem+.157,.555,.409)]
 cloth_rows += [(1.09,.472,.352),(1.318,.394,.296)] if a==1 else [(.629,.519,.393),(.95,.46,.355),(1.318,.394,.296)]
 cloth_rows += [(1.56,.318,.236),(1.68,.293,.216)]
 rows=[ring(z,0,0,r,b,64,.043) for z,r,b in cloth_rows]
 if a==2:
  for level,row in enumerate(rows):
   shrink=.935+.065*clamp((cloth_rows[level][0]-1.11)/.46)
   rows[level]=[(x*shrink,y*shrink,z) for x,y,z in row]
 over=skin('Overrobe',rows,cloth,'root',0,False)
 for i,color in enumerate([trim,('ivory','seagreen','mulberry')[a],'cattail' if not a else 'gold',cloth]):
  over.data.materials.append(material(color))
  for poly in list(over.data.polygons)[64*i:64*(i+1)]:poly.material_index=i+1
 binding(a)
 brass_buckle(a)
 if a==2:outer_panels(False,cloth_rows)
 tube('Silk sash',[(.185,-.212,1.77),(.307,-.293,1.606),(.328,-.351,1.224),(.609,-.346,.983),(.692,-.354,.789),(.641,-.334,.673)],[.057,.094,.093,.089,.056,.012],('red','mint','russet')[a],'root',flat=.24,sub=2)
 tube('Ribbon',[(.194,-.199,1.765),(.209,-.295,1.47),(.553,-.34,1.019),(.443,-.377,.789)],[.034,.053,.044,.003],('wine','deep','gold')[a],'root',flat=.23)

 if a!=2:painted_hem(rows,a)

 if a==1:
  for t in [-1,1]:
   tag=side[t]

   tube('Pant',[(t*.181,-.063,1.00),(t*.185,-.066,.845),(t*.187,-.052,.663),(t*.191,-.026,.49)],[.097,.095,.102,.088],'pants','leg'+tag)
   tube('Gaiter',[(.19*t,-.046,.68),(.19*t,-.029,.589),(.193*t,0,.223),(.193*t,0,.132)],[.124,.13,.103,.099],'deep','shin'+tag)
   for z in [.24,.56,.6]:
    y=-.03 if z>.4 else -.004
    skin('Boot tie',[ring(z,t*.193,y,.134 if z>.4 else .113,.137 if z>.4 else .114),ring(z+.023,t*.193,y,.135 if z>.4 else .115,.138 if z>.4 else .115)],'gold' if z==.6 else 'aqua','shin'+tag,0)
   tube('Shoulder braid',[(t*.126,-.122,2.498),(t*.25,-.156,2.434),(t*.35,-.136,2.392),(t*.424,-.117,2.314)],.028,'deep','torso')
  for ob in G.objects:
   if ob.name.startswith(('Silk sash','Ribbon')):
    for p in ob.data.vertices:p.co.x=.194+(p.co.x-.194)*.34;p.co.z+=.19*max(0,1.76-p.co.z)
 else:

  for t in [-1,1]:
   tube('Loop',[(t*.044,-.27,1.767),(t*.124,-.28,1.812),(t*.217,-.221,1.791),(t*.156,-.27,1.726),(t*.056,-.264,1.747)],.021,'wine','root')
 for ob in G.objects:
  if bind[ob]=='root':
   bind[ob]='torso' if 'collar' in ob.name.lower() or 'lapel' in ob.name.lower() else 'sash' if ob.name.startswith(('Silk sash','Ribbon')) else 'lower' if ob.name.startswith(('Overrobe','Underskirt','Skirt','Embroidered','Fold','Fringe','Pendant','Gilt')) else 'waist'

# D59. Foundations for a shared wardrobe. Garment measurements are in bind
# space. Sleeve rings follow the axis of each arm, and their material bands
# share the exact profiles of each neighbouring cloth section.
wardrobe=('RobeWhite','RobeJade','RobePlum','RobeWind','RobeNight','RobePine','RobeHerb','RobeRain','RobeGuard','RobeFerry')
pal.update(indigo='484554',shadow='252434',dye='363449',lead='727489',smoke='676272',darkash='413432',
 bark='47332b',oak='694732',cognac='a36839',toffee='986039',fox='855039',rope='dbac68',suede='bc8755',dirt='806043',
 flax='b39467',wheat='daba90',oat='e4ceb1',sage='766439',moss='564e2f',peat='393121',ruff='d0a46e',ermine='f4d6ae',
 pelt='94633f',mink='b7865d',bracken='9a7850',blueblack='221f2a',cinder='4e4543',storm='585467',rust='864c31')
def multicolour(o,lookup):
 # A single surface with independent dye by interval. Reuse colour slots.
 names=[m.name for m in o.data.materials]
 for f in o.data.polygons:
  c=lookup(f.index)
  if c:
   if c not in names:o.data.materials.append(material(c));names.append(c)
   f.material_index=names.index(c)
 return o

def tiered(name,rows,colours,weight,closed=False):
 o=skin(name,rows,colours[0],weight,0,closed)
 return multicolour(o,lambda i:colours[min(i//len(rows[0]),len(colours)-1)])

def overlay(name,rows,colours,weight):
 o=strip(name,rows,colours[0],weight)
 return multicolour(o,lambda i:colours[min(i//(len(rows[0])-1),len(colours)-1)])

def rib(n,path,w,col,part):
 return tube(n,path,w,col,part,N=6,sub=0)

def arm_loop(t,z,r,b=None,xshift=0,tilt=0,wrinkle=.017,N=20):
 # At the elbow, the cross-section gradually rotates to follow the forearm.
 blend=clamp((2.026-z)/.194)
 upper=ax(elbow-shoulder);lower=ax(wrist-elbow)
 center=elbow+(upper if z>elbow.z else lower)*((z-elbow.z)/(upper.z if z>elbow.z else lower.z))
 center.x+=xshift
 axis=ax(upper.lerp(lower,blend))
 sideward=ax(axis.cross(Y));forward=ax(axis.cross(sideward))
 row=[]
 for i in range(N):
  q=i*2*pi/N
  p=center+((b or r)*cos(q)*forward+r*sin(q)*sideward)*(1+wrinkle*cos(q*5+3*z))+axis*(sin(q)*tilt)
  row.append(sym(p,t))
 return row if t==1 else row[::-1]

def sleeve_piece(t,spec,colors,part=None):
 return tiered('Sleeve', [arm_loop(t,*entry) for entry in spec],colors,part or 'fitted'+side[t])
def chausses(t,n,spec,colors,part):
 # Start a little above the ankle, never double the skin of the boot.
 rows=[]
 for z,r,d,*extra in spec:
  f=clamp((z-.166)/.664)
  y=-.067*f if z<.83 else -.067*(1-(z-.83)/.66)
  x=.193-.008*f if z<.83 else .185-.018*(z-.83)/.66
  rows.append(ring(z,x*t,y,r,d,24,extra[0] if extra else 0))
 return tiered(n,rows,colors,part+side[t])

def wrapped_arms(t,hunt):
 tag=side[t];part='fore'+tag
 # Narrow split leather guard and raised binding at either end.
 sleeve_piece(t,[(1.88,.103),(1.857,.112),(1.844,.113),(1.823,.116),(1.784,.113),(1.662,.10),(1.612,.093),(1.60,.095),(1.582,.094),(1.569,.085)],
  ['bark','toffee','oak','bark','oak','oak','bark','toffee','bark'] if hunt else ['blueblack','cinder','bark','darkash','cinder','darkash','shadow','indigo','blueblack'],part)
 for j in range(2):
  for k in (-1,1):
   z0=1.818-j*.103
   path=[]
   for i in range(8):
    z=z0-.098*i/7+(.004 if k>0 else 0)
    q=(-.645+i*.184)*k
    r=.124-(1.82-z)*.11
    p=arm_loop(t,z,r,N=40)
    h=q*40/(2*pi)
    a=M.floor(h);o=V(p[a%40]).lerp(V(p[(a+1)%40]),h-a)
    path.append(o)
   if hunt:
    for pp in [path[0],path[-1]]:ball('Eyelet',pp,(.016,.014,.016),'cognac',part,N=6)
   rib('Guard lace',path,.009 if hunt else .015,'rope' if hunt else ('pants' if k<0 else 'cinder'),part)

def soft_breeches(t,hunt=False):
 # Dark slipper and heavy welt sit over the shared sole without touching
 # its ground plane. Hide the bright silk vamp in work clothes.
 shoe='foot'+side[t]
 ball('Boot cap',(t*.193,-.083,.116),(.145,.265,.124),'oak' if hunt else 'darkash',shoe,N=20)
 tiered('Stacked sole',[ring(z,.193*t,-.081,r,d,24) for z,r,d in [(.0006,.146,.271),(.084,.149,.271),(.113,.151,.271),(.114,.116,.216)]],['bark' if hunt else 'blueblack','oak' if hunt else 'darkash','oak' if hunt else 'darkash'],shoe,True)
 skin('Leather welt',[ring(z,.193*t,-.081,.15,.272,24) for z in (.067,.079)],'toffee' if hunt else 'cinder',shoe,0,False)

 # The generous trouser gathers are tucked into the narrower leather gaiter.
 breeches=chausses(t,'Breeches',[(.624,.133,.133),(.654,.154,.167,.021),(.714,.188,.183,.033),(.786,.184,.201,.046),(.875,.176,.193,.023),(1.09,.176,.185,.018),(1.24,.161,.181),(1.49,.149,.161)],
  ['bark','oak','oak','oak','oak','oak','oak'] if hunt else ['blueblack','darkash','darkash','darkash','darkash','darkash','darkash'],'leg')
 for point in breeches.data.vertices:
  point.co.x-=t*.034*clamp((point.co.z-.79)/.236)*clamp((.135-abs(point.co.x))/.123)
 tag=side[t]
 if hunt:
  chausses(t,'Greave',[(.128,.104,.114),(.214,.132,.135),(.256,.133,.139),(.278,.13,.128),(.512,.144,.15),(.601,.151,.16),(.608,.161,.166),(.662,.163,.167),(.679,.16,.16)],['bark','cognac','bark','oak','oak','bark','toffee','bark'],'shin')
 else:
  chausses(t,'Leg wraps',[(.13,.106,.113),(.224,.114,.121),(.239,.128,.133),(.55,.138,.149),(.594,.145,.152),(.615,.148,.155),(.642,.146,.153)],['darkash','shadow','cinder','darkash','cinder','blueblack'],'shin')
 for k in (-1,1):
  for j in range(3):
   path=[]
   for i in range(9):
    f=i/8;q=(f-.5)*k*(1.16 if hunt else 2.05)
    z=(.57 if hunt else .563)-j*.092-.086*f
    r=(.142 if hunt else .139)+.043*(z-.25)
    p=V((t*.19+sin(q)*r,-(z-.166)*.101-cos(q)*(r+.009)-.003*k,z))
    if i in (0,8) and hunt:ball('Boot ring',p,(.017,.012,.016),'cognac','shin'+tag,N=5)
    path.append(p)
   rib('Tie',path,.009 if hunt else .014,'rope' if hunt else ('pants' if k==1 else 'shadow'),'shin'+tag)
 if hunt:
  for i in range(19):
   q=i*2*pi/19
   c=V((t*.193,-.008,.241))
   d=V((sin(q),-cos(q),0))
   tube('Fleece trim',[c+.10*d+Z*.048,c+.133*d+Z*.023,c+.154*d-Z*(.023+.024*cos(i*7))],[.026,.038,.004],('ruff','wheat','mink')[i%3],'shin'+tag,N=5,sub=0)
def fitted_top(cloth,hem,trim,inner):
 lathe('Short coat',[(1.58,.325,.225,0),(1.807,.296,.204,0),(2.003,.345,.238,0),(2.209,.368,.245,0),(2.362,.344,.199,0),(2.434,.251,.178,0),(2.499,.165,.143,0),(2.531,.131,.123,0)],cloth,'torso',1,32)
 for t in [-1,1]:
  path=[(t*.128,-.089,2.565),(t*.144,-.171,2.47),(t*.113,-.222,2.349),(t*.036,-.256,2.216),(-t*.114,-.245,2.04),(-t*.22,-.172,1.876),(-t*.23,-.135,1.815)]
  if t<0:path=path[:3]+[(0,-.252,2.185)]
  elif cloth=='willow':path=path[:3]+[(0,-.252,2.185)]
  if cloth=='dye':
   # The high scarf covers the jacket and edging around the throat.
   path=[(x,y+.12*clamp((z-2.188)/.151),min(z,2.345)) for x,y,z in path[2:]]
  if cloth=='rain' and t==1:
   # Turn the end of the placket in under the belt, over the existing piping.
   path[-3:]=[(-.107,-.248,2.04),(-.17,-.221,1.935),(-.187,-.191,1.877),(-.192,-.128,1.798)]
  if cloth in ('willow','moss'):
   # The visible cream shirt folds across the centre above a second layer
   # of coloured linen. Both finish high enough to clear the frog buttons.
   path[:3]=[(.133*t,-.102,2.558),(.143*t,-.172,2.478),(.117*t,-.221,2.365)]
   if t<0:path[3:]=[(.026,-.261,2.191)]
   elif cloth=='willow':path[3:]=[(.051,-.257,2.266),(-.024,-.269,2.184)]
   else:path[3]=(.023,-.26,2.215)
  if cloth=='brick':path=[(x,y+.051*clamp((2.349-z)/.104),z) for x,y,z in path]
  if cloth=='willow' and t==1:
   rib('Tunic seam',[(0,-.252,2.19),(0,-.243,2.092),(0,-.207,1.832)],.01,'fern','torso')
  for k,c,w in [(0,hem,.069),(1,trim,.054),(2,cloth,.039)]:
   tube('Facing',[(x,y-.017*k,z) for x,y,z in path],w,('oak' if cloth=='windblue' else 'rainink' if cloth=='rain' else 'linen' if cloth=='willow' else c) if k==2 else c,'torso',flat=.567,N=7)
  if cloth not in ('rain','dye'):tube('Fine edge',[(x+t*.043,y-.047,z) for x,y,z in path],.006,trim,'torso',N=6)
  if cloth not in ('rain','dye'):tube('Lining',[(t*.105,-.084,2.541),(t*.08,-.166,2.46),(.03*t,-.226,2.345),(0,-.245,2.311)],.023,inner,'torso')
 lining=lathe('Inner collar',([(2.213,.042,.263,0),(2.305,.084,.258,0)] if cloth=='rain' else [])+[(2.324,.163,.234,0),(2.432,.165,.19,0),(2.514,.145,.155,0),(2.547,.14,.154,0),(2.571,.126,.132,0)],inner,'torso',0)
 if cloth in ('willow','moss'):
  # Underlap lies slightly recessed. One edge continues down to the top button.
  for t in (-1,1):
   q=.013 if t==1 else 0
   edge=[(t*.106,-.125,2.53),(t*.092,-.216-q,2.449),(t*.029,-.264-q,2.35),(-t*.046,-.282-q,2.275)]
   if t<0:edge[-1]=(0,-.268,2.32)
   for j,(offset,w,c) in enumerate([(.0,.032,'fern' if cloth=='willow' else 'peat'),(.012,.026,'silk' if cloth=='willow' else 'oat')]):
    tube('Overlapped shirt',[(x,y-offset,z) for x,y,z in edge],w,c,'torso',flat=.61,N=8)
   tube('Folded lapel',[(x+.021*t,y-.022,z) for x,y,z in edge],.005,'fern' if cloth=='willow' else 'sage','torso',N=6)
 for p in lining.data.vertices:
  if p.co.y>0:p.co.y*=.59
  if p.co.z>2.48:p.co.x*=.945

def flap(name,q0,q1,edge,cloth,trim,depth=0,under=None,frayed=False,part='lower'):
 # Open panels may wrap around the back; the lower contour can vary independently
 # at every angle. Only the border follows the raw edge. No stacked full skirts.
 def point(q,v):
  end=edge(q)
  z=end+v*(1.738-end)
  u=max(0,1.68-z)
  pleat=1+.025*cos(13*q+.49*u)+.012*sin(8*q)
  w=(.305+.236*u+.018*sin(u*3.3)+depth)*pleat
  d=(.225+.205*u+depth)*pleat
  if name=='Work shirt':d-=.051*max(0,-cos(q))**3
  return V((sin(q)*w,-cos(q)*d,z))
 N=max(14,int((q1-q0)*11))
 qs=[q0+(q1-q0)*i/N for i in range(N+1)]
 grid=[[point(q,v) for q in qs] for v in (0,.019,.045,.058,.22,.42,.6,.83,1)]
 ob=overlay(name,grid,[under or trim,cloth,trim,cloth,cloth,cloth,cloth,cloth],part)
 for first,q in enumerate([q0,q1]):
  if q1-q0>6.28:break
  path=[point(q,k/14) for k in range(15)]
  rib('Side welt',path,.008,trim,part)
 if frayed:
  for j,q in enumerate(qs[:-1]):
   p=point(q,.036);q2=q+(qs[1]-qs[0])*.81
   d=point(q2,.036)
   x=p.lerp(d,.41)-Z*(.028+.04*(.58+.42*sin(j*7.6)))+V((.004*sin(q),-.007*cos(q),0))
   mesh('Cut edge',[p,d,x],[(0,1,2)],(trim,cloth,trim)[j%3],part)
 return point
pal.update(pelage='c59b74',softfur='b99065',umberfur='9d6c46',russetfur='b48458',tipfur='e0c397',creamfur='ebcea5',lightfur='d6b588',
 nightfog='59586b',ashfold='4e4e66',bluefold='44465e',silvercord='838495')
def dark_cape():
 # Open front short mantle, two nested panels with a rounded back.
 def project(q,v):
  f=v**.74
  r=.218+.421*f;d=.208+.115*f
  ripple=1+.055*f*cos(16*q)
  z=2.431-.40*v-.038*f*abs(sin(q))+.037*f*cos(6*q)
  return V((r*sin(q)*ripple,-d*cos(q)*ripple,z))
 qs=[.542+(2*pi-1.084)*i/68 for i in range(69)]
 rows=[[project(q,v) for q in qs] for v in [0,.066,.153,.32,.54,.78,.918,.927,.968,1]]
 overlay('Night mantle',rows,['shadow','bluefold','bluefold','ashfold','bluefold','bluefold','silvercord','ashfold','shadow'],'mantle')
 for q in [qs[0],qs[-1]]:
  rib('Mantle facing',[project(q,v/12) for v in range(13)],.014,'ashfold','mantle')

 lathe('Collar facing',[(2.343,.179,.184,0),(2.511,.173,.185,0),(2.557,.158,.165,0),(2.584,.144,.143,0)],'ashfold','torso',0)
 for row in range(3):
  paths=[]
  for z0,r,d in [(-.097,.18,.174),(-.049,.226,.231),(.015,.228,.238),(.037,.211,.205)]:
   pts=[]
   for i in range(48):
    q=2*pi*i/48
    z=2.548-.068*row+z0-.062*max(cos(q),0)+.036*sin(q)*(1 if row==1 else -1)
    pts.append(((r+.068*row)*sin(q),-(d+.055*row)*cos(q),z))
   paths.append(pts)
  tiered('Cowl',paths,['shadow','ashfold' if row!=1 else 'nightfog','bluefold'],'torso')
  rib('Cowl lip',paths[2]+[paths[2][0]],.009,'lead','torso')

def pelt():
 # A continuous nap follows the shoulder, with fine curved locks along
 # its silhouette. Split fibres share the same direction as the undercoat.
 import random
 rng=random.Random(65)
 U=rng.uniform
 ball('Hide',(.406,.004,2.303),(.277,.205,.166),'pelt','mantle',.68,N=21)
 def point(q,v,depth):
  a=sin(q);b=cos(q)
  h=sin(v*pi*.83)
  x=.237+.278*v+.106*h+.121*a*(.65+.35*v)
  y=-b*(.154+.111*h)-.014*(1-v)
  z=2.496+.044*a-.374*max(0,v)**1.39-.049*b*b+.016*sin(4.69*q+2.95*v)
  surface=ax(V((.265+a*.57,-.87*b,.25+.58*(1-v))))
  return V((x,y,z))+surface*depth
 # The nap's lower edge is deliberately uneven, with the last row of locks
 # extending just beyond it. Dark roots only show between neighbouring tufts.
 q0=-.455;q1=pi+.41
 base=[]
 for j in range(16):
  ring=[]
  for i in range(47):
   q=q0+(q1-q0)*(1-i/46)
   v=.016+j/15*(.835+.043*sin(8*q))
   ring.append(point(q,v,.005*sin(q*24-v*5)))
  base.append(ring)
 overlay('Undercoat',base,['pelt']*15,'mantle')
 # Low-profile ridges avoid the outlined beads of individual cylinders.
 for band_id,count in enumerate([18,22,25,24,20]):
  for i in range(count):
   q=q0+(q1-q0)*(i+U(.21,.88))/count
   root=band_id*.18+U(-.018,.072)
   length=U(.213,.374) if band_id<4 else U(.216,.381)
   curvature=U(-.158,.124)
   drift=U(-.162,.16)-.03*cos(q)
   hue=rng.choice(('pelage','softfur','softfur','umberfur','russetfur','pelage'))
   for j in range(3):
    wide=[U(.093,.176),U(.027,.052),U(.009,.023)][j]
    offset=U(-.087,.087) if j else 0
    depth=[.019,.029,.035][j]+U(-.004,.005)
    turn=drift+U(-.048,.049)
    end=length*U(.85,1.16)
    tint=hue if j==0 else rng.choice(('pelage','lightfur','softfur')) if j==1 else rng.choice(('tipfur','creamfur','lightfur'))
    rows=[]
    for u,spread in [(0,.19),(.14,.72),(.42,1),(.68,.74),(.88,.37),(1,.026)]:
     v=root+end*u
     a=q+offset+turn*u+sin(pi*u)*curvature
     d=depth-.031*(1-u)**4+.014*sin(pi*u)
     rows.append([point(a-w*wide*spread,v,d+(.007 if w==0 else 0)) for w in (-1,0,1)])
    overlay('Nap',rows,[tint]*5,'mantle')

def hunter_strap():
 for t in (-1,1):
  points=[(-.279,.129,1.825),(-.219,.208,1.916),(-.075,.256,2.058),(.075,.276,2.214),(.214,.234,2.344),(.301,.116,2.459),(.305,-.012,2.468)]
  rows=[]
  for j,(x,y,z) in enumerate(points):
   row=[]
   for f in [-.063,-.051,-.046,.046,.051,.063]:
    row.append((x+f,t*(y-.038*f),z-f))
   rows.append(row)
  overlay('Shoulder strap',[list(r) for r in zip(*rows)],['bark','suede','toffee','suede','bark'],'torso')
  if t==1:continue
  def buckle_point(a,b):return (.035+a+b,-.296-.086*a,2.177+a-b)
  rib('Harness buckle',[buckle_point(a,b) for a,b in [(-.05,-.072),(-.05,.072),(.057,.072),(.057,-.072),(-.05,-.072)]],.013,'rope','chest')
  rib('Tongue',[buckle_point(.054,0),buckle_point(-.024,0)],.012,'brass','chest')
  for i in range(4):ball('Stud',(-.201+.044*i,-.237-.013*i,1.935+.044*i),(.011,.011,.011),'bark','torso',N=6)

def warrior_belt(hunt):
 for z,r,w,c in [(1.755,.343,.152,'bark'),(1.709,.346,.027,'cognac' if hunt else 'darkash'),(1.804,.34,.024,'oak' if hunt else 'cinder')]:
  band('Waistband',z,r,.258,w,c,'waist')
 if hunt:
  for j in range(3):
   path=[(.354*sin(q),-.268*cos(q),1.707+.042*j+.017*cos(q*2+2*j)) for q in [i*pi/21 for i in range(43)]]
   rib('Twisted belt',path,.024,('cognac','toffee','suede')[j],'waist')
  for j,t in enumerate([1,-1]):
   tube('Rope knot',[(.13,-.279,1.803),(.127+.096*t,-.299,1.799),(.149+.059*t,-.301,1.67),(.121,-.304,1.745),(.142,-.314,1.815)],.029,'suede' if t==1 else 'toffee','waist')
   tube('Rope tail',[(.146,-.287,1.752),(.161+t*.018,-.307,1.637),(.196+t*.032,-.316,1.485),(.247+t*.057,-.353,1.139-.13*t)],[.049,.048,.043,.041],'cognac' if t>0 else 'toffee','sash',flat=.46,N=7)
 else:
  qs=[i*.316 for i in range(19)]
  rib('Crescent clasp',[(.141+.053*sin(q),-.249,.06*cos(q)+1.756) for q in qs],.014,'suede','waist')
  for x in [.054,.214]:ball('Stud',(x,-.244 if x>.2 else -.267,1.756),(.014,.016,.014),'brass','waist',N=7)
def half_glove(t,hunt):
 # Follow the five hand joints. Leather stops at the first knuckle and
 # leaves the thumb and fingertips exposed; the weapon socket is unchanged.
 tag=side[t]
 w=sym(wrist,t)
 base='oak' if hunt else 'cinder'
 edge='suede' if hunt else 'darkash'
 ball('Fingerless glove',w-Z*.045,(.077,.09,.106),base,'hand'+tag,N=12)
 tube('Wrist binding',[w+Z*.057,w+Z*.021,w-Z*.046],[.08,.081,.078],base,'hand'+tag,sub=0,N=14)
 v=w+V((-t*.025,-.058,-.036))
 tube('Thumb gusset',[v+Z*.024,v-Z*.021,v-Z*.052],[.034,.035,.032],base,'thumb0'+tag,sub=0,N=8)
 for i,n in enumerate(('index','middle','ring','little')):
  v=w+Y*((i-1.5)*.036)-Z*.112
  tube('Knuckle',[v+Z*.024,v-Z*.019,v-Z*.034],[.024,.024,.022],base,n+'0'+tag,sub=0,N=7)
 for z in [.018,.086]:
  tiered('Leather seam',[ring(w.z-z-j*.01,w.x,w.y,.074,.087,16) for j in [0,1]],[edge],'hand'+tag)
 ball('Glove stud',w+V((.069*t,-.021,-.059)),(.011,.014,.014),edge,'hand'+tag,N=7)

def shortwear(hunt):
 group('RobePine' if hunt else 'RobeNight')
 fitted_top(*(('moss','peat','flax','wheat') if hunt else ('dye','shadow','lead','storm')))
 warrior_belt(hunt)
 for t in (-1,1):
  ball('Shoulder',(t*.316,0,2.281),(.144,.171,.15),'moss' if hunt else 'indigo','mantle',N=14)
  sleeve_piece(t,[(2.337,.105) if hunt else (2.37,.119),(2.269,.132) if hunt else (2.269,.163),(2.17,.146) if hunt else (2.17,.154),(2.081,.14),(2.026,.124),(1.998,.14),(1.921,.129),(1.895,.124),(1.879,.096),(1.846,.089),(1.797,.076)],
    ['sage' if hunt else 'indigo']*3+(['wheat','oat','flax','wheat','flax','flax','wheat'] if hunt else ['indigo','storm','indigo','storm','indigo','shadow','shadow']))
  if hunt:
   sleeve_piece(t,[(2.331,.135),(2.236,.175),(2.145,.181),(2.091,.183),(2.043,.178),(2.031,.177),(2.014,.178),(2.001,.177),(2.001,.139)],['moss','sage','sage','sage','flax','moss','peat','peat'],'upper'+side[t])
  wrapped_arms(t,hunt)
  half_glove(t,hunt)
  soft_breeches(t,hunt)
 if hunt:
  flap('Deerhide lining',-pi,pi,lambda q:.796+.12*sin(q)+.071*cos(q*3),'rust','fox',-.022,'bark',True)
  flap('First linen',-pi,pi,lambda q:.939-.135*sin(q+.14)-.042*sin(q*2),'moss','bracken',.002,'dirt',True)
  flap('Flax strip',-2.29,-.12,lambda q:1.101+.101*sin(q+.263),'sage','flax',.03,'bracken',True)
  flap('Outer coat',.801,pi*2+.094,lambda q:1.22+.175*sin(q+.562)-.105*max(0,cos(q)),'moss','bracken',.053,'peat',True)
  hunter_strap()
  pelt()
 else:
  flap('Ash under-skirt',-pi,pi,lambda q:1.028+.163*sin(q)-.082*cos(2*q),'storm','lead',-.005,'shadow')
  flap('Night tunic',.615,pi*2+.431,lambda q:1.16+.102*sin(q)+.047*cos(3*q),'dye','lead',.017,'shadow')
  flap('Folded panel',-2.36,.087,lambda q:1.189+.13*sin(q-.191)+.085*cos(q),'bluefold','lead',.043,'shadow')
  dark_cape()

shortwear(False)
shortwear(True)

# D59 second fitting. Shared tailoring operations keep the rig and material
# contract stable. Open aprons, armour and split tails have their own panels.
pal.update(windblue='4b6482',cloudblue='6782a1',windshadow='292d41',denim='373947',sienna='a44832',
 willow='999b70',fern='686c4f',leaf='6e784a',seed='938652',pear='c9c389',husk='d7bea0',muslin='f1d8af',
 rain='aabcc9',rainink='30465f',slate='6b859c',dew='d8e2e2',fog='90a8b6',sour='a78860',
 wicker='d6a566',straw='e6bf79',field='687973',dust='766861',umber='95583d',nut='603929',linen='e7cca6',
 brick='843e2e',rouge='752e23',claret='52261f',forged='6f6260',cast='8c7c72',iron='50494b',oxide='4a3531',rivet='ddad6b',roseshade='b47d57')
def welt(name,seq,c,d,n,t):
 # Two-dimensional decoration is lifted just clear of its deformed surface.
 return rib(name,[d(*p) for p in seq],n,c,t)
def sewn_panel(name,proj,cols,rows,col,weight,changes=None):
 grid=[[V(proj(u,v)) for u in cols] for v in rows]
 ob=strip(name,grid,col,weight)
 if changes:
  multicolour(ob,lambda i:changes(i%(len(cols)-1),i//(len(cols)-1)))
 return ob

def patchwork(d,u,v,color,thread,wu=.23,wv=.105):
 def aft(a,b):
  x,y,z=d(a,b);return (x*1.025,y*1.049,z)
 ob=sewn_panel('Mended square',aft,[u-wu*.5,u,u+wu*.5],[v-wv*.5,v,v+wv*.5],color,'lower')
 for i in (-1,1):
  for j in range(4):
   x=(j-1.5)/4
   for p in [((u+wu*x,v+i*wv*.39),(u+wu*x,v+i*wv*.64)),((u+i*wu*.42,v+wv*x),(u+i*wu*.58,v+wv*x))]:
    welt('Whipstitch',p,thread,lambda a,b: V(aft(a,b))+V((.005,-.009,.005)),.005,'lower')

def beltwork(cloth,trim,wide=.154,tied=False):
 z=1.769
 tiered('Layers of cloth', [ring(z+wide*i,0,0,r,d,40) for i,r,d in [(-.5,.333,.242),(-.42,.349,.258),(-.153,.342,.253),(-.08,.347,.257),(.223,.338,.249),(.413,.34,.246),(.5,.334,.242)]],
 [trim,cloth,trim,cloth,cloth,trim],'waist')
 for dir in [-1,1]:
  path=[(.349*sin(q),-.259*cos(q),z+.043*dir*sin(q*2+.58)) for q in (2*pi*i/48 for i in range(49))]
  rib('Fold in cloth',path,.011,trim,'waist')
 if tied:
  ball('Knot',(0,.28,z),(.074,.047,.064),cloth,'waist',N=9)
  for t in (-1,1):
   tube('Back tie',[(0,.279,z),(.134*t,.314,z+.009),(.181*t,.304,z-.055),(.131*t,.319,z-.094),(0,.306,z-.014)],[.019,.043,.045,.038,.02],cloth,'waist',flat=.46,N=7)
   path=[(.045*t,.276,1.744),(.075*t,.334,1.605),(.122*t,.397,1.372),(.141*t,.416,1.222+.026*t)]
   tube('Bow tail',path,[.034,.047,.047,.047],cloth,'lower',flat=.32,sub=0)
   rib('Bow edging',[V(p)+V((-.033,.017,0)) for p in path],.007,trim,'lower')

def legcloth(t,col,low=.62,wide=1):
 z=low
 spec=[(z,.111,.129),(z+.035,.155,.143,.027),(z+.107,.169,.172,.032),(.751,.186,.182,.042),(.83,.182,.201,.036),(1.019,.181,.203,.018),(1.304,.165,.181),(1.487,.155,.168)]
 trouser=chausses(t,'Two-leg trousers',[(h,r*wide*(1-.111*clamp((h-.86)/.324)),d*(1-.351*clamp((h-.863)/.304)),*v) for h,r,d,*v in spec],[col]*7,'leg')
 for v in trouser.data.vertices:
  x,y,z=v.co
  # Both legs contain a little extra cloth at the inside seam. Keep the
  # seam centred above the knee, but let the legs separate when striding.
  if col in ('brick','denim'):
   v.co.x-=t*.059*clamp((z-.827)/.24)*clamp((.155-abs(x))/.127)
  elif col=='smoke' and z<.648:
   v.co.x=(x-.19*t)*.917+.19*t
   v.co.y*=.914
  elif col=='smoke' and y>0:
   # Round the back of the seat into each leg below the belt.
   v.co.y+=.075*clamp((z-.74)/.33)*clamp(y/.078)

def footcover(t,cloth,braid):
 p='foot'+side[t]
 ball('Toe cap',(.193*t,-.077,.122),(.145,.269,.119),cloth,p,N=16)
 tiered('Shoe binding',[ring(z,.193*t,-.083,.148,.271,24) for z in (-.00008,.055,.091,.112)],['bark',braid,cloth],p,True)
 tiered('Shoe rand',[ring(.112,x,-.083,r,d,24) for x,r,d in [(t*.193,.148,.271),(t*.193,.114,.201)]],[cloth],p)
 for j in (-1,1):
  rib('Vamp seam',[(.193*t+x*j,y,z) for x,y,z in [(.126,-.202,.134),(.086,-.239,.193),(.062,-.246,.209),(0,-.237,.225)]],.008,braid,p)

def shoulder_seam(t,col):
 ball('Upper sleeve',(t*.325,0,2.279),(.12,.144,.096) if col=='rain' else (.151,.173,.15),col,'mantle',N=13)
def shaded_hands(t,cloth):
 # Cast a soft shadow under the folded hand with small skin surfaces.
 # The original hand and sword attachment are unchanged.
 if t>0:
  q='hand_L';w=wrist.copy()
  ball('Palm under shade',w-Z*.06,(.071,.084,.092),'skin',q,N=15)
  for i,n in enumerate(('index','middle','ring','little')):
   v=w+Y*((i-1.5)*.036)-Z*.115
   for j,h in enumerate((.052,.04,.032)):
    h=h*[.93,1,.93,.77][i]
    tube('Finger shade',[v+Z*.012,v-Z*h*.46,v-Z*(h+.009)],[.021,.022,.019],'skin',n+str(j)+'_L',sub=0,N=8)
    v-=Z*h
   ball('Pad',v,(.019,.019,.022),'skin',n+'2_L',N=7)
  # Knotted medicinal cord and small seed on the left wrist.
  if cloth=='willow':
   bandpoints=[wrist+V((.064*sin(i*pi/12),-.065*cos(i*pi/12),.011+.007*cos(i*pi/6))) for i in range(25)]
   rib('Medicine twine',bandpoints,.007,'fern',q)
   ball('Seed pod',wrist+V((.044,-.052,.012)),(.021,.024,.026),'suede',q,N=7)
 else:
  w=sym(wrist,t)
  for i,n in enumerate(('index','middle','ring')):
   p=w+Y*((i-1.5)*.036)-Z*.115
   for j,h in enumerate((.052,.04,.032)):
    d=h*[.93,1,.93][i]
    v=p+Y*.018+X*.012
    rib('Finger crease',[v+Z*.001,v-Z*d*.58,v-Z*d],[.001,.0038,.002],'roseshade',n+str(j)+'_R')
    p-=Z*d
  rib('Thumb fold',[w+V((.063,-.018,-.052)),w+V((.06,-.045,-.074)),w+V((.053,-.055,-.103))],[.001,.003,.001],'roseshade','hand_R')
def rollup(t,col,lining):
 shaded_hands(t,col)
 shoulder_seam(t,col)
 sleeve_piece(t,[(2.339,.103,.131,-.006,.011),(2.296,.149),(2.236,.157),(2.147,.152),(2.099,.134),(2.064,.155),(2.026,.137),(1.997,.154),(1.966,.135),(1.892,.107),(1.877,.096)],
 [col]*10)
 sleeve_piece(t,[(2.007,.131),(1.997,.154),(1.969,.158),(1.938,.146),(1.915,.156),(1.886,.156),(1.863,.141),(1.854,.095)],['dirt',lining,lining,'husk',lining,lining,'dirt'])
 # Roll up to the elbow. A continuous tapered inner arm prevents open cuffs.
 sleeve_piece(t,[(1.917,.084),(1.855,.084),(1.794,.079),(1.668,.064),(1.569,.058),(1.523,.062)],['skin']*5,'fore'+side[t])
 sleeve_piece(t,[(1.642,.069),(1.633,.073),(1.617,.072),(1.606,.071),(1.59,.07),(1.587,.065)],['fern','willow','seed','willow','fern'] if col=='willow' else ['nut','toffee','dirt','toffee','nut'],'fore'+side[t])

def breech_lining(color):
 # Closed underlayer covers the hips behind split apron and tasset seams.
 if color=='smoke':
  # A curved transition from the belt into the two legs. Removing the
  # flat lower ring eliminates a hard horizontal step from side views.
  lathe('Waist lining',[(1.117,.205,.092,0),(1.164,.281,.157,0),(1.286,.31,.211,0),(1.412,.31,.212,0),(1.542,.296,.206,0),(1.644,.281,.194,0),(1.747,.264,.18,0)],color,'torso',1,N=24)
  return
 lathe('Waist lining',[(1.203,.293,.205,0),(1.298,.306,.214,0),(1.412,.31,.212,0),(1.542,.296,.206,0),(1.644,.281,.194,0),(1.747,.264,.18,0)],color,'torso',0,N=24)

def split_skirt(name,top,bottom,ru,rd,du,dd,margin,cloth,trim,bindtag='lower',under=False):
 # Four free arcs leave an opening in front and at the centre of the back.
 for t in (-1,1):
  for forward in (-1,1):
   def d(u,v):
    angle=margin*(1-.93*v)+u*(pi*.5+.034-margin*(1-.93*v))
    flared=.62 if name in ('Split apron','Crimson backing') else 1
    r=ru*v+rd*(1-v)+.023*flared*sin(v*pi)
    depth=du*v+dd*(1-v)+.043*flared*sin(v*pi)
    drape=1+.012*cos(11*angle)
    z=bottom+(top-bottom)*v+.031*sin(angle)**3
    return V((t*r*sin(angle)*drape,forward*depth*cos(angle)*drape,z))
   cols=[0,.021,.044]+[i/24 for i in range(2,25)]
   rows=[0,.022,.046,.063,.146,.243,.36,.51,.67,.863,1]
   sewn_panel(name,d,cols,rows,cloth,bindtag,lambda i,j:trim if i==0 or j==0 else None)
   if not under:continue
   def leafspot(u,v):
    a=d(u,v);return V((a.x*1.024,a.y*1.031,a.z))
   for k in range(15):
    f=.081+.055*k
    for p in [((f,.046),(f+.029,.046)),((.048,f),(.048,f+.029))]:welt('Running stitch',p,'bracken',leafspot,.004,'lower')
   if forward>0:continue
   p=lambda x,z,level:leafspot(x,z)+V((.006*t,-.005*level,0))
   b,end=brushwork('Healing herbs',p,'lower')
   b([(.312,.149),(.289,.218),(.3,.297),(.334,.384)],[.005,.009,.007,.001],'fern',2)
   for i in range(6):
    u=.298+.008*(i-2);v=.179+i*.031
    for a in (-1,1):
     l=(1-.095*i)*a
     b([(u,v),(u+.042*l,v+.018),(u+.077*l,v+.029),(u+.092*l,v+.048)],[.002,.012,.018,.001],'leaf' if a<0 else 'willow',2)
   end()
   if t==1:patchwork(d,.591,.136,'willow','dirt',.202,.102)

def healer():
 group('RobeHerb')
 breech_lining('fern')
 fitted_top('willow','fern','flax','silk')
 beltwork('muslin','husk',.133,True)
 # Horizontal toggle closures above the binding.
 for z in [1.954,2.125]:
  depth=.266 if z>2 else .249
  for x in (-.092,.092):
   ball('Braided loop',(x,-depth,z),(.03,.021,.03),'fern','torso',N=6)
   ball('Horn button',(x,-depth-.018,z),(.019,.013,.02),'wicker','torso',N=6)
  rib('Frog cord',[(-.09,-depth-.019,z),(.009,-depth-.055,z),(.09,-depth-.017,z)],.013,'dirt','torso')
  rib('Frog knot',[(-.034,-depth-.058,z),(.038,-depth-.058,z)],.012,'wicker','torso')
 for t in (-1,1):
  rollup(t,'willow','linen')
  legcloth(t,'fern',.201,1.018)
  footcover(t,'fern','linen')
 split_skirt('Split apron',1.736,.469,.293,.524,.193,.391,.091,'muslin','flax',under=True)
 split_skirt('Padded short robe',1.732,1.133,.331,.492,.266,.39,.245,'willow','fern')

def sandals(t):
 tag=side[t]
 chausses(t,'Bare ankle',[(.119,.112,.123),(.234,.105,.102),(.321,.103,.105),(.473,.112,.116),(.617,.131,.132)],['skin']*4,'shin')
 x=.193*t;part='foot'+tag
 ball('Instep',(x,-.076,.135),(.143,.262,.116),'skin',part,N=17)
 tiered('Woven sole',[ring(z,x,-.09,r,b,28) for z,r,b in [(-.00008,.143,.278),(.044,.149,.278),(.082,.149,.282),(.096,.149,.282),(.124,.146,.279),(.129,.108,.203)]],['bark','wicker','bracken','wicker','straw'],part,True)
 for i in range(5):
  ball('Toe',(x+t*(-.083+.043*i),-.316+.007*i,.112),(.032-.002*i,.046,.038),'skin',part,N=8)
 for i in range(30):
  a=i*pi/15
  rib('Straw',[V((x+.151*sin(q),-.09-.285*cos(q),z)) for q,z in [(a,.046),(a+.069,.08),(a+.13,.044)]],.009,'straw',part)
 # A pair of straw ties hug the heel in foot space. Crossing them behind the
 # heel makes the thong and bare skin distinct from a distant rear view.
 for sign in (-1,1):
  path=[(x+sign*.137,.016,.103),(x+sign*.121,.082,.119),(x+sign*.087,.142,.138),(x+sign*.037,.181,.158),(x-sign*.036,.18,.187),(x-sign*.083,.135,.208),(x-sign*.111,.058,.211),(x-sign*.115,.009,.207)]
  tube('Heel tie',path,.016,'bracken',part,sub=1,N=7)
  tube('Binding highlight',[(a,b+.011,c+.007) for a,b,c in path],.005,'wicker',part,sub=1,N=6)
 ball('Heel knot',(x,.19,.175),(.026,.023,.024),'bracken',part,N=7)
 for k in (-1,1):
  rib('Sandal thong',[(x-k*.14,-.227,.088),(x-k*.086,-.21,.204),(x,-.187,.254),(x+k*.121,-.106,.221),(x+k*.143,.048,.121)],.019,'wicker',part)
  rib('Twist',[(x-k*.14,-.247,.088),(x-k*.086,-.23,.204),(x,-.207,.251),(x+k*.121,-.126,.221),(x+k*.143,.028,.121)],.009,'flax',part)

def boatman():
 group('RobeFerry')
 breech_lining('smoke')
 fitted_top('field','fern','linen','husk')
 beltwork('umber','nut',.141,True)
 for t in (-1,1):
  rollup(t,'field','linen')
  legcloth(t,'smoke',.55,1.096)
  chausses(t,'Turned trouser',[(.505,.136,.135),(.526,.163,.159),(.56,.173,.177),(.59,.168,.177),(.608,.186,.19),(.639,.189,.193),(.662,.187,.191)],['dirt','wind','husk','wind','wind','dirt'],'shin')
  sandals(t)
 flap('Work shirt',.665,2*pi-.665,lambda q:1.356+.016*cos(6*q),'field','husk',.023,'fern',True)
 for rev in (-1,1):
  def panel(u,v):
   x=(.361-.128*v+.014*sin(pi*v))*u
   # Bow the apron away from the advancing thigh below the waistband.
   y=(.423-.184*v**1.64+.034*sin(v*pi))*(1-.205*u*u)
   z=1.051+.712*v+.04*u*u-.067*v*u*u
   # Pin the back flap flatter on the side crossed by the scabbard.
   if rev>0:y*=1-.268*clamp((1.708-z)/.35)*(.876+.124*clamp(x*6))-.038*clamp((1.25-z)/.16)
   return V((x,rev*y,z))
  cols=[-1,-.964,-.867]+[i*.1 for i in range(-8,9)]+[.867,.964,1]
  rows=[0,.02,.08]+[i*.1 for i in range(1,11)]
  sewn_panel('Apron',panel,cols,rows,'umber','lower',lambda i,j:'nut' if i in (0,len(cols)-2) or j==0 else 'wicker' if i in (1,len(cols)-3) or j==1 else None)
  for i in range(19):
   u=-.94+i*.098
   welt('Herringbone',[(u,.026),(u+.052,.071),(u+.098,.026)],'bracken',lambda x,y:panel(x,y)+V((0,.009*rev,0)),.005,'lower')
  for k in [-1,1]:
   for i in range(13):
    v=.066+.068*i
    welt('Herringbone',[(k*.954,v),(k*.87,v+.034),(k*.954,v+.068)],'bracken',lambda x,y:panel(x,y)+V((0,.008*rev,0)),.006,'lower')
  if rev<0:
   patchwork(panel,.521,.293,'flax','wheat',.421,.194)
   for obj in G.objects:
    if bind[obj]=='lower' and obj.name.startswith(('Apron','Mended','Herringbone','Whipstitch')):bind[obj]='apron'
def rain():
 group('RobeRain')
 breech_lining('rainink')
 fitted_top('rain','inkstone','rainink','silk')
 band('Straight sash',1.79,.34,.253,.154,'rainink','waist')
 for z in [1.715,1.852]:band('Woven border',z,.344,.255,.011,'windshadow','waist')
 for t in (-1,1):
  shoulder_seam(t,'rain')
  sleeve_piece(t,[(2.242,.124),(2.08,.126),(1.972,.121),(1.919,.111),(1.865,.11),(1.722,.109),(1.618,.101),(1.596,.084)],['rain']*7,'arm'+side[t])
  sleeve_piece(t,[(2.315,.075,.108,-.021,.037),(2.274,.108,.144,-.012,.009),(2.223,.143),(2.101,.14),(1.98,.135),(1.851,.13),(1.786,.132),(1.685,.141),(1.661,.144),(1.639,.146),(1.613,.146),(1.596,.146),(1.574,.146),(1.573,.068)],['rain']*7+['rainink','dew','rainink','rain','slate','rainink'],'scholar'+side[t])

  footcover(t,'rainink','slate')
  # A short lining ends below the side vent and leaves the knee volume free.
  chausses(t,'Inner stocking',[(.135,.109,.118),(.239,.112,.116),(.394,.115,.118),(.586,.117,.13),(.656,.11,.114)],['rainink']*4,'shin')
 for rev in [-1,1]:
  def d(u,v):
   span=pi*.5-.148*clamp(1-v/.365)
   a=u*span
   z=.228+v*1.492
   w=.445-.062*v-.067*(v**4)
   b=.351-.081*v-.036*(v**2)
   m=1+.014*cos(a*13)
   return V((sin(a)*w*m,rev*cos(a)*b*m,z))
  cols=[-1,-.981]+[i/33 for i in range(-32,33)]+[.981,1]
  rows=[0,.01,.032,.047,.064,.078,.108,.157,.221,.298,.372,.48,.59,.69,.82,.927,1]
  sewn_panel('Scholarly robe',d,cols,rows,'rain','lower',
   lambda i,j:'rainink' if j in (2,4) or (i in (0,len(cols)-2) and j<10) else 'slate' if not j else None)
  def p(u,v,layer):
   a=d(u,v)
   a.x*=1.018+.004*layer;a.y*=1.022+.004*layer
   return a
  b,done=brushwork('Bamboo in rain',p,'lower')
  for i in range(15):
   x=-.84+(i*.291)%1.56
   z=.13+.385*(.5+.48*cos(4*i))
   b([(x,z),(x+.067,z+.147),(x+.098,z+.218)],(.001,.0058,.0004),'dew',0)
  for j in [0,1]:
   base=rev*(.716-j*.34)
   h=.501-.195*j
   b([(base,.097),(base-rev*.066,.178),(base-rev*.218,h*.8),(base-rev*.349,h)],(.008,.013,.009,.002),'slate' if not j else 'fog',1)
   for i in range(3):
    x=base-rev*(.341-.102*i)
    z=h*(1-i*.164)
    for q in [-2,-1,1,2,3]:
     u=.053*q
     v=.039*q-.077 if q>0 else -.041*q-.081
     b([(x,z),(x+u*.48,z+v*.19),(x+u*.76,z+v*.57),(x+u,z+v-.025)],[.001,.013,.009,.0006],'slate' if not j else 'fog',2)
  done()

def armyboot(t,armor):
 tag=side[t]
 p='shin'+tag
 chausses(t,'Leather jackboot',[(.119,.115,.119),(.209,.128,.127),(.249,.121,.128),(.311,.121,.129),(.337,.117,.125),(.502,.135,.137),(.592,.144,.141),(.609,.15,.148),(.65,.148,.148),(.664,.146,.14)],['bark','toffee','oak','bark','oak','oak','bark','toffee','bark'],'shin')
 footcover(t,'bark' if armor else 'oak','toffee')
 if armor:
  def greave(u,v):
   q=(u-.5)*(1.36+.356*v)
   z=.235+.359*v
   return V((t*.19+sin(q)*(.143+.022*v),-.112*(z-.166)-cos(q)*(.144+.019*v),z))
  sewn_panel('Shin plate',greave,[0,.084,.157,.33,.5,.668,.85,.928,1],[0,.066,.16,.81,.949,1],'forged',p,lambda i,j:'oxide' if i in (0,7) or j in (0,4) else 'cast' if i in (1,6) else None)
  for i in (.162,.828):
   for j in (.153,.844):ball('Brass boss',greave(i,j),(.017,.015,.017),'rivet',p,N=5)
 else:
  for z in [.383,.518]:
   r=.143+.018*(z-.38)
   chausses(t,'Boot strap',[(z-.026,r,r),(z+.026,r,r)],['bark'],'shin')
   ball('Buckle',(.284*t,-.15,z),(.043,.017,.027),'suede',p,N=6)
   ball('Latch',(.284*t,-.17,z),(.026,.009,.015),'cognac',p,N=6)
def wind():
 group('RobeWind')
 fitted_top('windblue','bark','toffee','paper')
 beltwork('sienna','rouge',.202)
 for t in (-1,1):
  shoulder_seam(t,'windblue')
  sleeve_piece(t,[(2.349,.148),(2.287,.154),(2.221,.164),(2.096,.17),(2.056,.167),(2.044,.169),(2.022,.163),(2.014,.131),(1.941,.112),(1.896,.124),(1.877,.104),(1.8,.084)],['windblue']*4+['toffee','oak','bark','denim','denim','windshadow','denim'])
  wrapped_arms(t,True)
  if t>0:half_glove(t,True)
  legcloth(t,'denim',.615)
  armyboot(t,False)
  def collar(x,u):
   q=(u-.5)*pi
   z=2.532-.077*x-.065*x*x-.151*(1-cos(q))+.012*(1-cos(q*2))
   return V(((.111+.353*x-.044*(1-cos(q)))*t,-.212*sin(q),z))
  sewn_panel('Leather shoulder',collar,[0,.055,.2,.43,.65,.87,1],[0,.061,.213,.44,.68,.926,1],'oak','mantle',lambda i,j:'toffee' if i in (0,5) or j in (0,5) else None)
  rib('Leather stitch',[collar(u,.876)+V((0,-.008,.004)) for u in [.052,.15,.371,.514,.766,.891]],.009,'suede','mantle')
  # Separate tapered tails start beneath the jacket. Their weighted lower
  # ends ride the trailing cloth controls and leave the crotch clear.
  def d(u,v):
   x=.042+.252*u+(.222-.034*u)*(1-v)+.023*sin(pi*v)
   y=.197+.195*(1-v)-(.069+.116*v*v)*u*u+.012*sin(pi*u)
   z=.498+v*1.094+.166*u*(1-v)**1.5
   return V((x*t,y,z))
  cols=[0,.024,.095,.256,.42,.59,.751,.892,.978,1]
  rows=[0,.015,.056,.138,.27,.409,.55,.705,.832,1]
  sewn_panel('Streamer',d,cols,rows,'windblue','lower',lambda i,j:'claret' if i in (0,len(cols)-2) or j==0 else 'sienna' if i in (1,len(cols)-3) or j==1 else None)
  for r in [-1,1]:
   def f(u,v):
    q=.217-.14*v+u*(1.375+.147*v)
    return V((t*(.428-.109*v)*sin(q),r*(.327-.089*v)*cos(q),1.302+.39*v+.04*u))
   sewn_panel('Split jacket',f,[0,.045,.148,.19,.34,.5,.65,.75,.85,.93,1],[0,.054,.151,.184,.292,.501,.7,.922,1],'windblue','lower',lambda i,j:'bark' if not i or not j else 'toffee' if i==1 or j==1 else 'suede' if i==2 or j==2 else None)
 lathe('Trouser seat',[(1.19,.329,.163,0),(1.329,.344,.197,0),(1.609,.292,.208,0),(1.743,.277,.214,0)],'denim','hips',1)

def plates(n,fn,count,rows,part):
 # Brass rivets are shallow embossed facets. Build a complete joined strip
 # of scales per row; a plate is never a separate object or rigid bone.
 for j in range(rows):
  points=[];faces=[];swatches=[]
  def at(u,v,h=0):
   pos=fn(u,(j+v)/rows)
   return pos+ax((pos.x,pos.y,0))*(h+.012*(1-v))
  def facet(v,c):
   a=len(points);points.extend(v);faces.append(tuple(range(a,a+len(v))));swatches.append(c)
  for i in range(count):
   def p(u,v,h=0):return at((i+u)/count,v,h)
   def block(u1,v1,u2,v2,c,h=0):
    facet([p(u1,v1,h),p(u2,v1,h),p(u2,v2,h),p(u1,v2,h)],c)
   block(0,0,1,.072,'oxide')
   block(0,.972,1,1,'oxide')
   block(0,.072,.071,.972,'oxide')
   block(.932,.072,1,.972,'oxide')
   block(.071,.072,.932,.972,'forged' if (i+j)%3 else 'iron')
   block(.094,.108,.881,.189,'cast',.007)
   block(.105,.111,.161,.91,'cast',.007)
   for k in [.264,.756]:
    q=p(.496,k,.012)
    horiz=ax(p(.56,k)-p(.44,k))
    facet([q+horiz*(.011*cos(i*pi/3))+Z*(.012*sin(i*pi/3)) for i in range(6)],'rivet')
  o=mesh(n,points,faces,'oxide',part,False)
  multicolour(o,lambda i:swatches[i])
def sentinel():
 group('RobeGuard')
 breech_lining('claret')
 fitted_top('brick','claret','rust','silk')
 beltwork('oak','bark',.144)
 split_skirt('Crimson backing',1.704,.891,.301,.492,.208,.369,.056,'brick','toffee','tasset')
 # Separate plates are read against straps of darker leather at the edges.
 for t in (-1,1):
  for rev in (-1,1):
   def skirt(u,v):
    q=.178-.13*v+(1.45+.104*v)*u
    return V((t*(.537-.194*v)*sin(q),rev*(.437-.17*v)*cos(q),1.053+.647*v+.008*u))
   plates('Lamellar skirt',skirt,7,4,'tasset')
   for z in [0,1]:rib('Cuirass edge',[skirt(i/16,z) for i in range(17)],.017,'toffee','tasset')
   for u in (0,1):rib('Thick leather',[skirt(u,i/9) for i in range(10)],.018,'bark','tasset')
  # Shoulder lining is cut close to the armhole, beneath both moving lames.
  ball('Under plate',(t*.315,0,2.238),(.119,.139,.101),'brick','mantle',N=13)
  sleeve_piece(t,[(2.305,.093),(2.247,.121),(2.166,.147),(2.076,.151),(2.02,.152),(1.957,.166),(1.889,.135),(1.846,.104),(1.768,.094)],['brick','brick','brick','brick','brick','rouge','claret','claret'],'gambeson'+side[t])
  # Hem the otherwise open shoulder end with a recessed red cloth lining.
  # Its rim is coincident with the sleeve, sharing the same skinning. The
  # separate inner faces leave outer normals and both metal lames intact.
  rim=arm_loop(t,2.305,.093)
  depth=sym(ax(elbow-shoulder),t)*.018
  m=len(rim)
  mesh('Armhole lining',rim+[sum(rim,V())/m+depth],[(m,(j+1)%m,j) for j in range(m)],'claret','gambeson'+side[t])
  half_glove(t,True)
  w=sym(wrist,t);tag='hand'+side[t]
  ball('Steel glove plate',w+V((-t*.064,-.006,-.052)),(.025,.073,.064),'cast',tag,N=12)
  for i in (-1,1):ball('Glove rivet',w+V((-t*.085,.032*i,-.05)),(.008,.013,.011),'rivet',tag,N=5)
  legcloth(t,'brick',.628)
  armyboot(t,True)
  sleeve_piece(t,[(1.889,.119),(1.87,.114),(1.832,.122),(1.816,.118),(1.654,.107),(1.623,.099),(1.6,.105),(1.582,.096),(1.568,.089)],['bark','toffee','bark','oak','bark','toffee','bark','oxide'],'fore'+side[t])
  def guard(u,v):
   q=(u-.5)*1.49
   z=1.594+.228*v
   p=arm_loop(t,z,.117+.019*v,N=36)
   h=36*q/(pi*2);k=M.floor(h)
   return V(p[k%36]).lerp(V(p[(k+1)%36]),h-k)
  sewn_panel('Bracer',guard,[0,.072,.133,.35,.62,.84,.943,1],[0,.07,.33,.622,.93,1],'forged','fore'+side[t],lambda i,j:'toffee' if i in (0,6) or j in (0,4) else None)
  for k in [.144,.853]:ball('Stud',guard(.43,k),(.017,.017,.017),'rivet','fore'+side[t],N=5)
  for layer in (0,1):
   def paul(u,v):
    q=(v-.5)*3.33
    x=.148+u*.359+(.062+.042*u)*layer
    y=(.239+.009*layer)*sin(q)
    z=2.554-.164*u**1.24-(.101+.019*u)*layer-.155*(1-cos(q))+.03*sin(u*pi)
    return V((t*x,y,z))
   cols=[0,.028,.075,.19,.35,.5,.66,.769,.891,.94,.98,1]
   rows=[0,.039,.092]+[i/14 for i in range(2,13)]+[.91,.961,1]
   sewn_panel('Shoulder plate',paul,cols,rows,'forged','pauldron',lambda i,j:'oxide' if i in (0,len(cols)-2) or j in (0,len(rows)-2) else 'toffee' if i in (1,len(cols)-3) or j in (1,len(rows)-3) else None)
   for j in range(1,5):
    for v in (.138,.818):ball('Boss',paul(j/5,v),(.018,.017,.018),'rivet','pauldron',N=5)
 for r in (-1,1):
  def plate(u,v):
   q=(u-.5)*3.11
   radius=.356+.041*sin(pi*v)-.026*v
   return V((radius*sin(q),r*(.261+.043*sin(v*pi))*cos(q),1.834+.503*v))
  plates('Breastplate',plate,12,3,'torso')
  for z in (0,1):
   rib('Cuirass edging',[plate(i/24,z) for i in range(25)],.016,'bark','torso')
 rib('Belt plate',[(x,-.277,z) for x,z in [(-.087,1.818),(.068,1.818),(.068,1.712),(-.087,1.712),(-.087,1.818)]],.019,'rivet','waist')
 for t in [-1,1]:
  tube('Red cord',[(.137,-.272,1.821),(.156+.062*t,-.307,1.751),(.181+t*.031,-.329,1.677),(.192+t*.04,-.368,1.47),(.209+.046*t,-.448,1.164+.085*t)],[.032,.049,.038,.038,.036],'sienna' if t>0 else 'rouge','tasset',flat=.537)

wind()
healer()
rain()
sentinel()
boatman()

# Five independently removable items. Headwear uses head space so scaling
# the torso cannot stretch face coverings or alter the pitch of the brim.
pal.update(veil='252538',fold='39384d',edgeblue='555571',pool='464059',
 reed='c68f4e',sunlit='e9bd74',oiled='9d6638',caned='b07a41',shadowreed='82502f',
 tip='d6c7ae',fletch='9a4737',feather='e0d2b9',bowcase='754335',
 strap='47302a',rawhide='ad6843',satchel='8c5734',patch='b68452',
 lacquer='934033',flask='8dbfac',mallow='d9e2ac',tint='436e55')

def veil():
 group('Mask')
 # Framed under the eyes. A ridge lifts the top hem clear of the nose.
 def point(q,j):
  top=2.910-.072*abs(sin(q))**.57+.025*sin(q)**2
  edge=2.526+.147*abs(sin(q))
  u=[0,.039,.084,.245,.302,.46,.628,.75,.84,.94,1][j]
  fold=[.006,.011,0,.014,.011,.027,.01,.022,0,.005,0][j]
  wave=sin(q)*sin(pi*u)
  z=top*(1-u)+edge*u+.036*wave
  a=.407-.127*u**1.76+fold
  b=.377+.026*(1-u)+fold+.041*M.exp(-18*q*q)-.137*u*u
  return V((a*sin(q),-.02-.049*u-b*cos(q),z))
 qs=[-1.49+i*2.98/36 for i in range(37)]
 overlay('Veil',[[point(q,j) for q in qs] for j in range(11)],['edgeblue','fold','veil','fold','veil','veil','fold','veil','fold','veil'],'head')
 for t in (-1,1):
  for j in (0,5):
   rib('Temple cord',[point(1.27*t,j),(.401*t,-.103,2.855-.017*j),(.417*t,.035,2.921-.013*j),(.362*t,.14,2.965-.011*j)],.019,'veil','head')
  # Twin seams follow the tucked edge below the ear.
  rib('Side seam',[point(t*1.35,j) for j in range(11)],.008,'edgeblue','head')
 rib('Nose binding',[point(q,0) for q in qs],.006,'fold','head')

def hat():
 group('Hat')
 # Conical woven rain hat. The front is lifted to preserve the eyes at
 # the game's oblique viewing angle. The lower shell also reads from behind.
 spec=[(.914,3.246),(.91,3.273),(.884,3.291),(.851,3.304),(.833,3.307),(.769,3.332),(.708,3.368),(.664,3.402),(.642,3.42),(.62,3.439),(.543,3.509),(.424,3.61),(.375,3.652),(.356,3.669),(.337,3.682),(.213,3.782),(.169,3.812),(.118,3.836),(.061,3.853),(.008,3.858)]
 stripes=['shadowreed','reed','oiled','sunlit','reed','reed','caned','oiled','sunlit','reed','reed','caned','oiled','sunlit','reed','reed','oiled','caned','reed']
 def row(a,r,z):
  cr=cos(a);sr=sin(a)
  return V((r*sr,-r*cr+.024,z+.234*r*cr+.019*r*sr+.009*r*cos(7*a)))
 def circle(r,z):return [row(i*pi/36,r,z) for i in range(72)]
 tiered('Plaited bamboo',[circle(r,z) for r,z in spec],stripes,'head',False)
 tiered('Lining',[circle(r,z) for r,z in [(.047,3.817),(.58,3.43),(.699,3.321),(.88,3.249),(.914,3.246)]],['shadowreed','oiled','shadowreed','oiled'],'head')
 for i in range(24):
  a=i*pi/12
  path=[row(a,r,z)+Z*.005 for r,z in spec[2:-2:2]]
  rib('Splint',path,.007 if i%2 else .009,'caned' if i%2 else 'sunlit','head')
 for i in range(48):
  a=i*pi/24
  path=[row(a,.891,3.293),row(a+.026,.916,3.28),row(a+.063,.92,3.243),row(a+.078,.891,3.242)]
  rib('Rim lashing',path,.009,'sunlit' if i%4 else 'shadowreed','head')
 ball('Crown',(.0,.023,3.858),(.082,.082,.034),'oiled','head',N=12)
 rib('Cap loop',[(-.05,.024,3.86),(-.047,.024,3.903),(0,.024,3.917),(.047,.024,3.903),(.05,.024,3.86)],.014,'shadowreed','head')
 for t in (-1,1):
  tube('Hat string',[(.531*t,-.043,3.469),(.464*t,-.068,2.959),(.351*t,-.174,2.662),(.19*t,-.249,2.531),(0,-.286,2.496)],.012,'shadowreed','head',N=6)
 ball('Cord stopper',(0,-.287,2.49),(.033,.026,.043),'red','head',N=8)

def quiver():
 group('Quiver')
 # Rigid case carried above the right shoulder, opposite the fur mantle.
 p=V((.15,.349,1.434));d=ax(V((-.89909,.072,.81369)));u=ax(d.cross(Y));v=d.cross(u)
 def loc(h,r=0,a=0):return p+h*d+r*(u*cos(a)+v*sin(a))
 def hoop(h,r):return [loc(h,r,i*pi/16) for i in range(32)]
 rows=[(-.024,.087),(-.011,.117),(.028,.128),(.071,.129),(.089,.122),(.128,.122),(.156,.122),(.782,.155),(.8,.168),(.844,.168),(.861,.161),(.986,.164),(1.015,.174),(1.043,.175),(1.048,.144),(1,.144),(.925,.132)]
 tiered('Arrow case',[hoop(*e) for e in rows],['strap','rawhide','strap','oak','bowcase','rawhide','bowcase','strap','rawhide','strap','bowcase','oak','rawhide','strap','strap','strap'],'chest',True)
 for a in [0,pi/2,pi,1.5*pi]:
  rib('Case seam',[loc(h,r+.002,a) for h,r in rows[5:8]],.007,'rawhide','chest')
 for i in range(12):
  a=i*pi/6
  ball('Eyelet',loc(.824,.168,a),(.012,.012,.012),'gold','chest',N=6)
 for i in range(5):
  a=pi*i*.4
  base=loc(.914,.083,a);end=loc(1.494+.083*sin(4.4*i),.155,a)
  unit=ax(end-base);left=ax(unit.cross(Y));front=unit.cross(left)
  tube('Shaft',[base,end],.016,'reed','chest',N=7,sub=0)
  tube('Nock',[end-unit*.038,end+unit*.032],.019,'strap','chest',N=6,sub=0)
  for j in range(3):
   angle=j*pi*2/3+i
   n=left*sin(angle)+front*cos(angle)
   def f(q,r):return end-q*unit+r*n
   overlay('Fletching',[[f(q,.008),f(q,r)] for q,r in [(.028,.019),(.054,.059),(.092,.058),(.191,.019)]],['tip','fletch','feather'],'chest')
 for k in [-1,1]:
  tube('Shoulder loop',[loc(.715,.143,k*.52+pi/2),(-.257,.19,2.042),(-.208,.141,2.034)],.033,'strap','chest',flat=.65,N=7)
  tube('Belt loop',[loc(.123,.123,pi*.5+k*.36),(.106,.217,1.617),(.193,.137,1.646)],.021,'rawhide','chest',N=7)

def bag():
 group('Bag')
 # Leather herb case belted on the right hip. Small celadon flask at its
 # edge, clasp and two leaves remain visible at normal playing distance.
 o=V((-.26,-.37,1.202));r=V((.874,-.486,0));n=V((-.486,-.874,0))
 def p(x,y,z):return o+(r*x+n*y+Z*z)*.805
 def edge(z,h,w):
  return [p(sin(a)*w*(1+.52*cos(a)**2),cos(a)*h*(1+.41*sin(a)**2),z) for a in [pi*k/12 for k in range(24)]]
 for t in [-1,1]:
  tube('Belt tie',[(-.205+.031*t,-.178-.037*t,1.799),(-.187+.039*t,-.282-.036*t,1.681),(-.214+.063*t,-.342-.037*t,1.524),p(.123*t,-.038,.184),p(.123*t,.02,.035)],.029,'strap','apothecary',flat=.43,N=7)
 spec=[(-.183,.061,.154),(-.17,.088,.197),(-.145,.106,.21),(-.123,.112,.21),(.048,.108,.214),(.113,.088,.205),(.138,.073,.192),(.145,.058,.186)]
 tiered('Apothecary bag',[edge(*v) for v in spec],['strap','patch','rawhide','satchel','satchel','strap','patch'],'apothecary',True)
 def flap(q,t):
  return p(.221*q,.113+.021*sin(pi*t)-.024*q*q-.221*max(0,t-.58)**1.6,-.094+.026*q*q+.259*t)
 rows=[0,.041,.103,.37,.68,.89,1]
 qs=[-1,-.955,-.88]+[i/10 for i in range(-8,9)]+[.88,.955,1]
 overlay('Padded flap',[[flap(q,t) for q in qs] for t in rows],['strap','mallow','tint','tint','tint','fern'],'apothecary')
 for t in (-1,1):
  rib('Linen piping',[flap(.965*t,f) for f in rows],.007,'mallow','apothecary')
  for k in [0,1]:
   leaf=[flap(t*q,z)+n*.008 for q,z in [(.19,.21),(.33+.074*k,.383+.142*k),(.61+.12*k,.704-.325*k)]]
   tube('Herb',leaf,[.004,.024,.001],'mallow','apothecary',flat=.29,sub=0,N=6)
 rib('Catch',[p(0,.125,-.14),p(0,.142,.09)],.022,'strap','apothecary')
 ball('Clasp',p(0,.146,.002),(.04,.037,.04),'brass','apothecary',N=8)
 for t in [-1,1]:
  ball('Eyelet',p(.157*t,.129,.119),(.014,.014,.014),'patch','apothecary',N=7)
 x=p(.229,.00,.00)
 tiered('Medicine bottle',[ring(z*.81+x.z,x.x,x.y,r*.82,r*.82,12) for z,r in [(-.115,.042),(-.09,.061),(.028,.061),(.055,.033),(.082,.033),(.084,.04),(.1,.041),(.101,.033),(.144,.035)]],['tint','flask','flask','tint','flask','mallow','strap','lacquer'],'apothecary',True)
 tiered('Bottle strap',[ring(z*.81+x.z,x.x,x.y,.054,.054,12) for z in [-.077,-.06,-.022,-.013]],['strap','satchel','patch'],'apothecary')

def cowl():
 group('Hood')
 # Deep U of the turned-down hood, with a separate scalloped edge.
 def hood(q,f):
  x=.419*sin(q)*(1-.18*f)
  y=.141+.224*cos(q)+.055*f+.038*sin(2*pi*f)
  return V((x,y,2.489-.103*abs(sin(q))-.351*f*(.24+.76*cos(q)**2)))
 overlay('Hood',[[hood(-pi*.5+pi*i/29,f) for i in range(30)] for f in (0,.081,.20,.43,.79,.928,1)],['lead','storm','indigo','dye','storm','lead'],'chest')
 for t in [-1,1]:
  tube('Hood facing',[hood(i*t*pi/32,1) for i in range(17)],.017,'lead','chest',N=7)
  rib('Turned seam',[hood(t*pi/2,f) for f in [0,.2,.43,.79,1]],.014,'shadow','chest')
  overlay('Nape',[[hood(q,0),V((.286*sin(q),.011+.231*cos(q),2.372))] for q in [i*t*pi/30 for i in range(16)]],['shadow']*15,'chest')
  rib('Toggle',[(t*.263,-.008,2.388),(t*.301,.113,2.398),hood(t*pi/2,0)],.025,'indigo','chest')
cowl()
veil()
hat()
quiver()
bag()

group('Pendant')
tube('Braided cord',[(-.052,-.317,1.7),(-.064,-.384,1.543)],.017,'wine','pendant',sub=0)
ball('Gilt bead',(-.068,-.388,1.557),(.033,.025,.036),'gold','pendant',N=12)
ball('Jade rim',(-.07,-.392,1.418),(.091,.042,.139),'lagoon','pendant')
ball('Jade body',(-.07,-.42,1.42),(.077,.037,.128),'glaze','pendant')
tube('Jade curve',[(-.117,-.445,1.396),(-.12,-.443,1.462),(-.094,-.444,1.515),(-.075,-.444,1.518)],[.003,.01,.013,.002],'mint','pendant',N=6)
ball('Jade shine',(-.087,-.46,1.487),(.014,.009,.019),'ice','pendant',N=8)
for t in [-1,1]:
 tube('Jade filigree',[(-.07,-.446,1.328),(-.07+t*.04,-.46,1.37),(-.07+t*.035,-.458,1.414),(-.07+t*.01,-.459,1.409)],[.004,.01,.007,.002],'mint','pendant',N=6)
ball('Knot',(-.07,-.413,1.273),(.035,.031,.043),'gold','pendant',N=10)
for i in range(-2,3):
 tube('Fringe',[(-.07,-.413,1.274),(-.066+i*.019,-.43,1.064),(-.061+i*.017,-.46,.967+.02*abs(i))],[.008,.014,.003],'jade' if i%2 else 'mint','fray',flat=.68)
group('Sachet')
for t in [-1,1]:
 tube('Twin cord',[(-.05,-.317,1.698),(-.069+.074*t,-.356,1.649),(-.07+t*.042,-.389,1.511)],[.015,.012,.017],'gold','pendant')
def pouch(zz,col):
 skin('Brocade bag',[ring(z,-.07,y,r,d,20,.033) for z,y,r,d in zz],col,'pendant',1,False)
pouch([(1.286,-.442,.014,.012),(1.319,-.435,.107,.059),(1.372,-.428,.137,.069),(1.46,-.401,.114,.064),(1.518,-.392,.052,.034)],'russet')
pouch([(1.49,-.393,.082,.046),(1.525,-.391,.052,.037),(1.582,-.385,.102,.068)],'mulberry')
pouch([(1.489,-.394,.083,.053),(1.514,-.391,.076,.048)],'gold')
pouch([(1.303,-.44,.084,.05),(1.325,-.435,.122,.062)],'gold')
for j in range(6):
 h=j*pi/3
 ball('Flower',(-.07+.042*sin(h),-.493,1.394+.042*cos(h)),(.019,.013,.037),'pearl','pendant',h,N=8)
ball('Flower bead',(-.07,-.508,1.394),(.024,.013,.024),'gold','pendant',N=10)
for i in [-1,1]:
 tube('Cord',[(-.07,-.44,1.315),(-.07+i*.064,-.46,1.212),(-.07+i*.074,-.459,1.14+i*.026)],.012,'gold','fray')
 ball('Bell',(-.07+i*.074,-.462,1.135+i*.026),(.041,.034,.044),'gold','fray',N=10)
 for k in [-1,0,1]:
  tube('Sachet fringe',[(-.07+i*.072,-.462,1.115+i*.026),(-.07+i*.073+k*.025,-.47,1.043+i*.026),(-.07+i*.079+k*.027,-.472,.949+i*.026)],[.015,.017,.005],'wine' if k else 'rim','fray',N=6)
group('Sword')
# Independent right hand socket. The local blade is parallel to -Z.
grip=sym(wrist,-1)+V((.045,-.035,-.083))
def bladepoint(h,x=0,y=0):return grip+V((x,y,-h))
def rod(n,h1,h2,w,c):tube(n,[bladepoint(h1),bladepoint(h2)],w,c,'Sword_R',sub=0,N=12)
rod('Grip',-.166,.183,.031,'wine')
for i in range(7):rod('Wrap',-.143+i*.05,-.128+i*.05,.032,'bronze')
ball('Pommel',bladepoint(-.162),(.063,.062,.08),'gold','Sword_R')
tube('Guard',[bladepoint(.232,0,-.212),bladepoint(.163,0,-.11),bladepoint(.155),bladepoint(.163,0,.11),bladepoint(.232,0,.212)],[.022,.044,.062,.044,.022],'gold','Sword_R')
ball('Guard jade',bladepoint(.171,.0),(.068,.058,.057),'jade','Sword_R')
for k in [-1,1]:
 for j in [-1,1]:
  pts=[]
  for h,r in [(.205,.075),(.32,.088),(1.76,.052),(2.038,.001)]:
   pts.extend([bladepoint(h,k*.37*r,0),bladepoint(h,0,r*j)])
  mesh('Jian edge',pts,[(0,1,3,2),(2,3,5,4),(4,5,7,6)],'edge' if j>0 else 'silver','Sword_R',False)
rod('Fuller',.199,1.57,.012,'shade')
group('Scabbard')
# The effective blade is longer than either arm. A rigid open-backed channel
# permits a short axial pull followed by lateral clearance on the sword side.
dock=V((-.629,.303,2.511))
draw_axis=ax((.994,0,-1.533))
escape=ax((-1.533,0,-.994))
def channel(name,h0,h1,extra,c):
 r=.096+extra
 section=[(-.073-extra,-r-.014),(.032,-r-.014),(.04,-r),(-.038,-r),
          (-.046,-r+.014),(-.046,r-.014),(-.038,r),(.04,r),(.032,r+.014),(-.073-extra,r+.014)]
 rows=[[dock+draw_axis*h+escape*a+Y*b for a,b in section] for h in (h0,h1)]
 return skin(name,rows,c,'sheath',0,True)
channel('Sword channel',.242,2.048,0,'blue')
for h in [.242,.327,1.939,2.004]:channel('Side guard',h,h+.04,.008,'gold')
for t in (-1,1):
 tube('Rim',[dock+draw_axis*h+escape*.036+Y*t*.102 for h in (.244,2.038)],.009,'steelblue','sheath',sub=0,N=6)

# A hinged side cover conceals the blade when it is seated.
lid_top=dock+draw_axis*.248+escape*.05+Y*.116
lid_bottom=lid_top+draw_axis*1.797
def lid_ring(h):
 return [lid_top+draw_axis*h+Y*u+escape*v for u,v in [(0,-.012),(-.234,-.012),(-.234,.009),(-.21,.018),(-.029,.018),(0,.009)]]
skin('Sheath lid',[lid_ring(0),lid_ring(1.797)],'blue','sheathCover',0)
for h in [0,.085,1.691,1.753]:
 skin('Lid strap',[[v+escape*.004 for v in lid_ring(i)] for i in [h,h+.04]],'gold','sheathCover',0)
tube('Lid ridge',[lid_top+draw_axis*h-Y*.117+escape*.017 for h in (0,1.797)],.009,'steelblue','sheathCover',sub=0,N=6)
tube('Hinge',[lid_top,lid_bottom],.014,'steelblue','sheath',sub=0,N=8)

group('Rig')
data=B.data.armatures.new('Human')
rig=B.data.objects.new('Human',data);G.objects.link(rig)
B.context.view_layer.objects.active=rig;rig.select_set(True)
B.ops.object.mode_set(mode='EDIT')
bones={}
def bone(n,begin,end,parent=None):
 b=data.edit_bones.new(n);b.head=begin;b.tail=end
 if parent:b.parent=data.edit_bones[parent]
 bones[n]=(V(begin),V(end),parent)
bone('root',(0,0,0),(0,-.38,0))
bone('hips',hip,(0,0,1.74),'root')
bone('spine',(0,0,1.74),(0,0,2.04),'hips')
bone('chest',(0,0,2.04),(0,0,2.42),'spine')
bone('neck',(0,0,2.42),(0,0,2.64),'chest')
bone('head',(0,0,2.64),(0,0,3.52),'neck')
bone('hair',(0,.33,3.03),(0,.33,1.91),'head')
bone('belt',(.194,-.21,1.77),(.48,-.33,.92),'spine')

bone('beltTip',(.415,-.34,1.09),(.585,-.34,.68),'belt')
bone('pendant',(-.055,-.279,1.737),(-.07,-.398,1.272),'spine')
bone('tassel',(-.07,-.398,1.272),(-.061,-.451,.911),'pendant')
for x,q in [(-.21,'_R'),(0,'_C'),(.21,'_L')]:
 bone('hair'+q,(x,.412,2.968),(x,.423,2.432),'hair')
 bone('hairTip'+q,(x,.423,2.432),(x,.432,1.81),'hair'+q)
for t in (-1,1):
 tag=side[t]
 sh,el,wr,ph,kn,an=[sym(v,t) for v in (shoulder,elbow,wrist,pelvis,knee,ankle)]
 bone('clavicle'+tag,(0,0,2.332),sh,'chest')
 bone('upper'+tag,sh,el,'clavicle'+tag)
 bone('fore'+tag,el,wr,'upper'+tag)
 bone('hand'+tag,wr,wr-Z*.115,'fore'+tag)
 bone('sleeve'+tag,el,wr,'fore'+tag)
 for i,n in enumerate(('index','middle','ring','little','thumb')):
  v=wr+Y*((i-1.5)*.036)-Z*.115 if i!=4 else wr+V((-t*.025,-.058,-.036))
  p='hand'+tag
  for j,h in enumerate((.059,.053) if i==4 else (.052,.04,.032)):
   h*=[.93,1,.93,.77,1][i]
   q=n+str(j)+tag;bone(q,v,v-Z*h,p);v-=Z*h;p=q
 bone('thigh'+tag,ph,kn,'hips');bone('shin'+tag,kn,an,'thigh'+tag)
 bone('foot'+tag,an,an+F*.219-Z*.10,'shin'+tag)
 bone('toe'+tag,an+F*.219-Z*.10,an+F*.298-Z*.123,'foot'+tag)
 for region,y in [('front',-.27),('back',.27)]:
  bone(region+tag,(t*.23,y,1.605),(t*.345,y,.84),'hips')
  bone(region+'Hem'+tag,(t*.345,y,.84),(t*.409,y,.305),region+tag)
bone('Sword_R',grip,bladepoint(1.94),'hand_R')
bone('sheath',(-.533,.302,2.364),(.495,.297,.818),'chest')
bone('sheathCover',lid_top,lid_bottom,'sheath')
B.ops.object.mode_set(mode='OBJECT')
rig.select_set(False);data.display_type='OCTAHEDRAL';rig.show_in_front=False
for cname,prefixes in [('Tailoring',('front','back','belt','hair','pendant','tassel','sleeve')),('Digits',('thumb','index','middle','little','ring')),('Weapon',('Sword','sheath'))]:
 col=data.collections.new(cname)
 for b in data.bones:
  if b.name.startswith(prefixes):col.assign(b)

def blend(x,name1,name2):
 x=clamp(x);return {name1:1-x,name2:x}
def body(z):
 if z<1.94:return blend((z-1.535)/.39,'hips','spine')
 if z<2.415:return blend((z-1.94)/.27,'spine','chest')
 return blend((z-2.415)/.16,'chest','neck')
def weights(ob,p,part):
 x,y,z=p.co;t=1 if x>=0 else -1;tag=side[t]
 if part in bones:return {part:1}
 if part.startswith('scholar'):
  suffix=part[-2:]
  g=clamp((abs(x)-.169)/.223)*clamp((2.484-z)/.189)
  f=clamp((2.032-z)/.204)
  lift=.94*clamp((1.901-z)/.215)
  return {'chest':1-g,'upper'+suffix:g*(1-f),'fore'+suffix:g*f*(1-lift),'sleeve'+suffix:g*f*lift}
 if part=='pauldron':
  # The front lip travels with the shoulder on the high side of a cut.
  g=clamp((abs(x)-.241)/.215)
  g+=.218*(1-g)*clamp((-.12-y)/.095)
  return {'chest':1-g,'upper'+tag:g}
 if part.startswith('gambeson'):
  # Match the plate at the top of the sleeve, release toward the biceps.
  m=clamp((z-2.032)/.162)
  g=clamp((abs(x)-.241)/.215)*m+clamp((abs(x)-.169)/.223)*(1-m)
  f=clamp((2.032-z)/.204)
  return {'chest':1-g,'upper'+part[-2:]:g*(1-f),'fore'+part[-2:]:g*f}
 if part.startswith('fitted'):
  suffix=part[-2:]
  g=clamp((abs(x)-.169)/.223)*clamp((2.484-z)/.189)
  f=clamp((2.032-z)/.204)
  return {'chest':1-g,'upper'+suffix:g*(1-f),'fore'+suffix:g*f}
 if part=='mantle':return blend((abs(x)-.241)/.215,'chest','upper'+tag)
 if part=='waist':return {'spine':1}

 if part=='sash':
  return blend((1.737-z)/.34,'spine','belt') if z>1.31 else blend((1.31-z)/.42,'belt','beltTip')
 if part.startswith('fall'):
  q=part[-2:]
  if z>2.9:return blend((3.24-z)/.34,'head','hair')
  if z>2.54:return blend((2.90-z)/.36,'hair','hair'+q)
  return blend((2.54-z)/.42,'hair'+q,'hairTip'+q)
 if part=='fray':return blend((1.27-z)/.12,'pendant','tassel')
 if part.startswith('cuff'):return {'sleeve'+part[-2:]:1}
 if part=='torso':return body(z)
 if part=='tasset':
  # Plate, rivets, braid, backing and hanging cords all use this same
  # linear coordinate field. A rigid apron top follows the waist binding.
  suffix='_L' if x>=0 else '_R'
  front=clamp(.5-y*3.19)
  f=clamp((1.712-z)/.64)
  return {'spine':1-f,'front'+suffix:f*front,'back'+suffix:f*(1-front)}
 if part=='apothecary':
  # A firm belt loop gives way to a leather case following the front panel.
  f=.923*clamp((1.747-z)/.368)
  return {'spine':1-f,'front_R':f}
 if part=='apron':
  # A modest thigh contribution lifts the apron edge on the advancing knee.
  # Keep the centre smooth, held in by a waist ring. No width compensation.
  f=clamp((1.696-z)/.535)
  u=clamp(.5+1.685*x)
  # Fade from side to centre, keeping the middle seam flexible with four influences.
  v=.143*clamp((1.625-z)/.505)*clamp(abs(x)/.29)
  return {'spine':1-f,'front_L':f*(1-v)*u,'front_R':f*(1-v)*(1-u),'thigh'+tag:f*v}
 if part=='lower':
  f=clamp((1.65-z)/.59);h=clamp((.89-z)/.52);u=clamp(.5+x*2.08);v=clamp(.5-y*3.1)
  w={'hips':(1-f)*clamp((1.64-z)*5),'spine':(1-f)*(1-clamp((1.64-z)*5))}
  for suffix,q in [('_L',u),('_R',1-u)]:
   for region,r in [('front',v),('back',1-v)]:
    w[region+suffix]=f*(1-h)*q*r;w[region+'Hem'+suffix]=f*h*q*r
  return w
 if part.startswith('leg'):return blend((.95-z)/.24,'thigh'+tag,'shin'+tag)
 if part=='coat' and p.index<ob['body_end']:
  f=clamp((abs(x)-.242)/.176)*clamp((z-1.85)/.33)
  w=body(z)
  return {**{n:v*(1-f) for n,v in w.items()},'upper'+tag:f}
 if part=='coat' or part.startswith('arm'):
  f=clamp((2.036-z)/.225);g=clamp((abs(x)-.28)/.166)

  h=0
  if part=='coat':
   # Blend by loop rather than world height. This keeps each cuff cross-section closed.
   row=((p.index-ob['body_end'])%112)//14
   h=(0,0,0,.008,.11,.53,.865,1)[row]
  return {'upper'+tag:g*(1-f),'fore'+tag:f*g*(1-h),'sleeve'+tag:f*g*h,'chest':1-g}
 raise ValueError((part,ob.name))
# Assign the same named deform groups on both interchangeable meshes.
for ob,part in bind.items():
 groupsByWeight={}
 for p in ob.data.vertices:
  for n,w in weights(ob,p,part).items():
   if w>.00001:groupsByWeight.setdefault((n,round(w,5)),[]).append(p.index)
 for (n,w),ids in groupsByWeight.items():
  vg=ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
  vg.add(ids,w,'REPLACE')
 ob.parent=rig
# Apply the subdivision to the mesh and merge only within editable parts, keeping all skin weights.
def consolidate(groupname):
 coll=groups[groupname]
 objs=list(coll.objects);ctx=B.context
 B.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 ctx.view_layer.objects.active=objs[0]
 B.ops.object.convert(target='MESH')
 B.ops.object.join()
 ob=ctx.view_layer.objects.active;ob.name=groupname

 ob.data.name=groupname
 # Keep at most four normalized weights in the editable mesh as well as in the GLB.
 B.ops.object.vertex_group_limit_total(limit=4,group_select_mode='ALL')
 B.ops.object.vertex_group_normalize_all(lock_active=False,group_select_mode='ALL')
 for v in ob.data.vertices:
  for q in v.groups:
   if q.weight>1:q.weight=1
 assert not ob.data.validate(verbose=True),groupname
 mod=ob.modifiers.new('Shared human rig','ARMATURE');mod.object=rig
 return ob
parts={k:consolidate(k) for k in groups if k!='Rig'}
B.ops.object.select_all(action='DESELECT')
rig.select_set(True);B.context.view_layer.objects.active=rig
print('GEOMETRY',[(n,len(o.data.vertices),len(o.vertex_groups)) for n,o in parts.items()],len(bones),flush=True)

# Motion guide D43. Units are local to the approved guide, sampled at 60 Hz.
moves={"cut":[[0,0,86,4,24,0,0,6,-10,-30,16,3,0,0],
[6,-4,83,3,8,0,0,2,-10,-30,24,-3,-12,5],
[13,-10,82,-4,-34,2,5,15,-19,-20,85,-8,-29,19],
[19,-8,87,-7,-48,10,9,16,-19,19,135,-13,-38,22],
[22,-3,85,-3,-41,17,7,18,-16,21,139,-12,-34,20],
[25,7,79,7,-13,23,0,26,-12,14,116,-10,-19,14],
[28,17,78,15,24,23,0,31,-7,1,61,-6,8,4],
[30,22,76,19,44,23,0,31,-4,-7,9,1,18,2],
[33,25,74,21,60,23,0,28,0,-15,-32,14,26,5],
[37,25,74,21,66,23,0,25,4,-19,-43,24,27,5],
[42,24,75,19,64,23,0,24,3,-20,-40,24,25,4],
[50,16,79,12,47,21,4,16,-8,-27,-25,11,14,0],
[60,2,86,4,22,3,3,4,-10,-30,13,1,-2,0],
[65,0,86.7,3,21,0,0,7,-10,-30,19,2,-2,1],
[72,0,86,4,24,0,0,6,-10,-30,16,3,0,0]],"rise":[[0,0,86,4,24,0,0,6,-10,-30,16,3,0,0],
[7,-3,83,7,11,0,0,0,-11,-30,6,-12,-10,8],
[14,-9,75,13,-20,1,3,-10,-13,-28,-14,-47,-26,18],
[19,-7,70,15,-41,8,7,-14,-14,-25,-24,-78,-30,25],
[22,-1,70,13,-35,14,3,-8,-14,-28,-26,-73,-26,21],
[25,9,74,9,-4,19,0,3,-13,-29,-31,-47,-9,12],
[28,16,78,3,27,19,0,23,-10,-20,-21,-19,11,4],
[30,20,82,-1,43,19,0,31,-6,-4,6,-6,18,1],
[33,21,85,-4,55,19,0,31,5,6,55,4,23,1],
[37,19,83,-6,62,19,0,28,10,11,76,11,26,4],
[42,17,82,-5,59,19,0,29,9,9,75,13,25,4],
[51,11,83,0,38,15,6,26,-4,-17,51,4,13,1],
[61,0,85,5,23,0,0,4,-11,-30,13,1,-1,-1],
[69,0,86,4,24,0,0,6,-10,-30,16,3,0,0]],"thrust":[[0,0,86,4,24,0,0,6,-10,-30,16,3,0,0],
[6,-3,84,5,14,0,0,0,-13,-29,14,4,-10,4],
[14,-12,78,4,-25,0,1,-14,-18,-22,6,4,-25,15],
[17,-11,78,4,-26,5,6,-14,-19,-22,5,4,-26,15],
[20,-2,80,9,-5,21,6,4,-20,-25,3,3,-16,9],
[23,15,76,16,32,32,0,26,-12,-14,2,2,5,5],
[25,26,72,19,52,32,0,31,-5,-4,1,1,21,1],
[28,29,69,20,59,32,0,32,-2,0,1,1,28,1],
[32,28,70,19,58,32,0,32,-3,-1,1,1,27,1],
[38,22,74,13,34,32,0,15,-17,-22,4,3,7,5],
[46,6,82,7,10,15,8,-6,-17,-27,9,4,-9,6],
[53,-1,86,3,21,0,0,6,-10,-30,18,4,0,1],
[60,0,86,4,24,0,0,6,-10,-30,16,3,0,0]],"sweep":[[0,0,86,4,24,0,0,6,-10,-30,16,3,0,0],
[7,-4,82,5,1,0,0,0,-12,-30,17,-12,-15,11],
[15,-9,79,6,-48,2,3,-6,-22,-23,13,-85,-34,18],
[21,-9,81,4,-69,9,6,9,-29,-9,7,-139,-39,19],
[25,-1,80,7,-47,16,0,18,-26,-6,4,-126,-30,16],
[29,10,80,10,0,16,0,29,-12,-6,2,-79,-12,10],
[32,16,78,12,38,16,0,31,2,-8,1,-16,11,3],
[34,19,77,12,59,16,0,30,9,-8,0,23,21,1],
[37,21,77,11,82,16,0,25,18,-8,-1,72,26,1],
[41,20,77,10,89,16,0,21,22,-9,-4,104,24,0],
[46,19,78,9,87,16,0,23,20,-8,-6,101,23,0],
[55,12,80,8,57,15,4,25,-4,-20,-7,54,12,1],
[65,1,85,4,24,2,2,5,-11,-30,11,5,0,0],
[70,0,86,3,22,0,0,7,-10,-30,19,3,-1,0],
[76,0,86,4,24,0,0,6,-10,-30,16,3,0,0]]}
def sample(k,t):
 if t<=0:return k[0][1:]
 if t>=k[-1][0]:return k[-1][1:]
 i=next(j for j in range(1,len(k)) if t<=k[j][0])
 a,b=k[i-1],k[i];dt=b[0]-a[0];u=(t-a[0])/dt
 def tangent(x,y):return 0 if x*y<=0 else 2*x*y/(x+y)
 values=[]
 for j in range(1,len(a)):
  q=(b[j]-a[j])/dt
  m=tangent((a[j]-k[i-2][j])/(a[0]-k[i-2][0]),q) if i>1 else 0
  n=tangent(q,(k[i+1][j]-b[j])/(k[i+1][0]-b[0])) if i+1<len(k) else 0
  values.append(a[j]+(b[j]-a[j])*u*u*(3-2*u)+dt*u*(1-u)*(m*(1-u)-n*u))
 return values
def joint(a,b,l,h,pole):
 d=b-a;u=d.normalized();e=d.length
 v=ax(pole-pole.dot(u)*u);x=(l*l-h*h+e*e)/(2*e)
 return a+u*x+v*sqrt(max(0,l*l-x*x))
def orient(src,dst):
 return src.rotation_difference(dst).to_matrix().to_4x4()
def spin(p,q,r):
 return T(q)@r@T(-p)
def segment(n,p,q):
 a,b,_=bones[n]
 return spin(a,p,orient(b-a,q-p))
def around(p,r):return spin(p,p,r)
def ease(u):
 u=clamp(u);return u*u*(3-2*u)
def direction(yaw,pitch):
 return rot('Z',yaw)@rot('X',-pitch)@F
# A 36-frame in-place run. One full cycle advances 3.06 units = 57.375 world px.
# The contact patch is the authored boot mesh, not a point at its ankle.
run_cycle=36
run_stride=3.06
foot_group=parts['Body'].vertex_groups['foot_R'].index
sole=[(v.co.y-ankle.y,v.co.z-ankle.z) for v in parts['Body'].data.vertices
      if any(g.group==foot_group for g in v.groups)]
def ground_height(pitch):
 a=radians(pitch);u=sin(a);v=cos(a)
 return -min(y*u+z*v for y,z in sole)
def roll_length(pitch):
 # The instantaneous rolling speed at the axle equals radius * angular speed.
 count=max(1,round(abs(pitch)*2))
 return radians(pitch)*sum(ground_height((i+.5)*pitch/count) for i in range(count))/count
def arc(sample_time,knots):
 for a,b in zip(knots,knots[1:]):
  if a[0]<=sample_time<=b[0]:
   d=b[0]-a[0];u=(sample_time-a[0])/d
   return a[1]+(b[1]-a[1])*ease(u)+u*(u-1)*d*(a[2]*(u-1)+b[2]*u)
 raise ValueError(sample_time)
def run_foot(frame):
 p=frame%run_cycle
 rate=run_stride/run_cycle
 strike=.453
 pitch=arc(p,[(0,-8,0),(2,0,0),(7,0,0),(10,11,6.7),(13,46,10),(17,75,2),(20,74,-3),(24,51,-9),(29,5,-6),(32,-9,-1),(36,-8,0)])
 support=ground_height(pitch)
 if p<=13:
  forward=strike-rate*p+roll_length(pitch)
  clearance=0
 else:
  push=strike-13*rate+roll_length(46)
  forward=arc(p,[(13,push,-rate+radians(10)*ground_height(46)),(17,-.664,0),(22,-.292,.147),(26,.246,.105),(31.2,.671,0),(36,strike+roll_length(-8),-rate)])
  clearance=arc(p,[(13,0,0),(16,.135,.054),(20,.329,0),(25,.218,-.022),(31,.114,-.031),(36,0,0)])
 return forward,support+clearance,pitch,clearance
run_steps=[run_foot(p) for p in range(run_cycle)]
assert all((run_steps[p][3]==0)==(p<=13) for p in range(run_cycle))
assert [p for p in range(run_cycle) if min(run_steps[p][3],run_steps[(p+18)%run_cycle][3])>0]==[14,15,16,17,32,33,34,35]
def pose(name,frame):
 walk=name in ('walk','advance');battle=name in moves
 run=name=='run'
 phase=frame/(run_cycle if run else 52);theta=phase*2*pi
 drift=F*(phase*1.70) if name=='advance' else V()
 mat={'root':T(drift)}
 lift=step=dx=0
 if battle:
  dx,h,lean,yaw,step,lift,ex,ey,ez,pitch,turn,left,up=sample(moves[name],frame)
  center=hip+F*(dx*.0156)+Z*((h-86)*.0156-.078)
  hyaw=yaw*.29
  swing=0
 elif run:
  swing=cos(theta+.521)
  lean=16.2+2.45*sin(2*theta-.56)
  yaw=-14.25*swing;hyaw=8.68*cos(theta+.695)
  center=hip+X*(-.039*sin(theta+.241))-Z*(.144+.098*cos(2*theta-1.977))
 elif walk:
  swing=cos(theta);lean=4.0;yaw=-8.4*swing;hyaw=6.3*swing
  center=hip+drift+X*(-.047*sin(theta))-Z*(.048+.029*cos(2*theta-.24))
 else:
  swing=0;lean=1.1*sin(theta);yaw=1.6*sin(theta);hyaw=0
  center=hip-Z*(.013*(1-cos(theta)))
 foot={}
 for t in (-1,1):
  if battle:
   off=.407+step*.0145 if t<0 else -.346
   foot[t]=V((.197*t,-off,ankle.z+(lift*.016 if t<0 else 0)))
  elif run:
   off,z,_,_=run_steps[(frame+(18 if t>0 else 0))%run_cycle]
   foot[t]=V((t*(.138), -off,z))
  elif walk:
   u=(phase+(.5 if t>0 else 0))%1;v=(u-.5)*2
   f=.425-1.7*u if u<.5 else -.425+.85*ease(v)-.135*sin(2*pi*v)
   foot[t]=V((t*.154,-f,ankle.z+.151*sin(pi*v)**2*(u>.5)))+drift
  else:foot[t]=sym(ankle,t)
 # Lock feet to the floor. Lower the pelvis before the rear knee reaches full extension.
 yaw0=rot('Z',hyaw)
 for t in (-1,1):
  ph=center+yaw0@(sym(pelvis,t)-hip)
  d=foot[t]-ph
  center.z=min(center.z,foot[t].z+sqrt(max(.2,1.33**2-d.x*d.x-d.y*d.y)))
 mat['hips']=spin(hip,center,yaw0)
 mid=center+Z*.241
 mat['spine']=spin(hip+Z*.241,mid,rot('Z',hyaw*.62+yaw*.38)@rot('X',lean*.49))
 pivot=hip+Z*.35
 mat['chest']=spin(pivot,mat['spine']@pivot,rot('X',lean)@rot('Z',yaw))
 mat['sheath']=mat['chest']@around(bones['sheath'][0],rot('X',10.84+2.2*cos(theta-.54) if run else 9.5))
 mat['sheathCover']=mat['sheath']
 neck=V((0,0,2.473))
 mat['neck']=spin(neck,mat['chest']@neck,rot('Z',yaw*.61)@rot('X',lean*.65))
 chin=V((0,0,2.598))
 mat['head']=spin(chin,mat['neck']@chin,rot('Z',yaw*.16)@rot('X',lean*.31))
 delay=(sample(moves[name],frame-4)[3]-yaw)*ease((moves[name][-1][0]-frame)/6) if battle else 0
 mat['hair']=mat['head']@around(V((0,.28,3.15)),rot('Z',yaw*.52+delay*.41)@rot('X',2+abs(lean)*.24-1.6*swing)@rot('Y',4*swing+delay*.22))
 mat['belt']=mat['spine']@around(V((.19,-.21,1.77)),rot('Z',delay*.72)@rot('X',-13+7*swing-abs(lean)*.71)@rot('Y',-7*swing-delay*.24))
 for t in (-1,1):
  tag=side[t]
  ph=mat['hips']@sym(pelvis,t)
  kn=joint(ph,foot[t],(pelvis-knee).length,(knee-ankle).length,F+X*t*(.12 if battle else .065))
  mat['thigh'+tag]=segment('thigh'+tag,ph,kn)
  mat['shin'+tag]=segment('shin'+tag,kn,foot[t])
  v=((phase+(.5 if t>0 else 0))%1-.5)*2
  ft=-14*sin(2*pi*v)*sin(pi*v) if walk and v>0 else (-4*lift/9 if battle and t<0 else 0)
  if run:ft=run_steps[(frame+(18 if t>0 else 0))%run_cycle][2]
  mat['foot'+tag]=spin(sym(ankle,t),foot[t],rot('Z',t*(17 if battle else 0 if run else 5))@rot('X',ft))
  mat['toe'+tag]=mat['foot'+tag]
  # Two rows of cloth controls. Leading edge rides the knee, trailing edge follows the calf.
  for region,sign in [('front',1),('back',-1)]:
   for end,legpos in [('',kn),('Hem',foot[t])]:
    n=region+end+tag
    d=sign*(center.y-legpos.y)
    offset=sign*(max(0,d-.044)*(1.11 if end else 1.19)+.05)
    rise=(hip.z-center.z)*(.86 if end else .24)
    if end:rise+=max(0,legpos.z-ankle.z)*.56+.065*abs(offset)
    if end and sign==1:rise+=.03+.089*clamp((d+.09)*2)
    if run:
     # Two leg panels share the same wind and alternate their knee lift.
     # Keep the aft hem above the recovering heel, letting the shoe swing free.
     lead=.5+.5*t*sin(theta-.784)
     kick=.5+.5*t*cos(theta-.214)
     high=.5-.5*cos(2*theta+.373)
     if sign<0:
      recovery=(.5+.5*t*cos(theta-.235))**4
      offset=-.279-.19*kick-.029*cos(theta*2-1) if end else -.067-.368*recovery
      rise=(hip.z-center.z)+.171+.257*kick-.048*high if end else .056+.048*recovery
     else:
      offset=.145+.217*lead+.066*cos(2*theta+.544) if end else .291+.185*lead+.082*high
      rise=(hip.z-center.z)+.143+.165*lead+.04*high if end else .115
    target=center+F*offset+Z*rise
    mat[n]=spin(hip,target,rot('Z',hyaw*.22))
  sh=mat['chest']@sym(shoulder,t)
  mat['clavicle'+tag]=mat['chest']
  l=(shoulder-elbow).length;h=(elbow-wrist).length
  if battle and t<0:
   el=sh+l*ax((ey-19*clamp((pitch-56)/63),-ex,ez))
   if name=='cut':pitch+=9*ease(min((frame-30)/7,(53-frame)/11))
   if name=='thrust':
    f=ease(min((frame-6)/8,(46-frame)/8))
    pitch+=f*(M.degrees(M.asin(clamp((1.912-el.z)/(h+2.038),-.95,.95)))-pitch)
   axis=direction(turn,pitch);wr=el+h*axis
  elif battle:
   goal=V(((16+left*.17)*.013,-(16-left*1.95)*.013,(-31+up*1.63)*.013))
   wr=sh+goal.normalized()*min(.824,goal.length)
   el=joint(sh,wr,l,h,ax((1.4,.68,-.28)))
  else:
   a=swing*t
   if run:
    # Right leg leads with the left arm. The elbow bends during recovery.
    up= radians(-15+43*a)
    low=radians(88+36*a+5*t*sin(theta+.52))
    el=sh+l*ax((t*.327,-sin(up),-cos(up)))
    wr=el+h*ax((-t*(.074+.127*a),-sin(low),-cos(low)))
   elif walk:
    el=sh+l*ax((t*.385,-.04-.37*a,-1))
    wr=el+h*ax((t*.197,-.358-.64*a,-1))
   else:
    # Hands nestled at the sash. Small asymmetry keeps the two cuffs apart.
    wr=mat['chest']@V((t*.17,-.411+t*.044,2.105+t*.012))
    el=joint(sh,wr,l,h,ax((t*.87,.08,-1.0)))
  mat['upper'+tag]=segment('upper'+tag,sh,el)
  mat['fore'+tag]=segment('fore'+tag,el,wr)
  if battle and t<0:
   # Local -Y of the grip maps onto the line from elbow to wrist.
   R=rot('Z',turn)@rot('X',-pitch)
   # Keep a stable roll reference when the blade passes vertically over the shoulder.
   if name=='cut' and pitch>36:
    zero=sym(wrist,t)-sym(elbow,t)
    q=orient(zero,axis).to_quaternion()
    over=(R@orient(zero,F)).to_quaternion()
    roll=q.slerp(over,ease((pitch-36)/36))
    mat['fore_R']=spin(sym(elbow,t),el,roll.to_matrix().to_4x4())
   mat['hand_R']=spin(sym(wrist,t),wr+axis*.076,R)
  else:
   if run:
    mat['hand'+tag]=spin(sym(wrist,t),wr,orient(-Z,ax(wr-el-Z*.084))@rot('Z',t*31))
   elif not (walk or battle):
    mat['hand'+tag]=spin(sym(wrist,t),wr,orient(-Z,ax((-t,-.096,-.058-t*.232)))@rot('Z',t*31))
   else:
    mat['hand'+tag]=spin(sym(wrist,t),wr,orient(-Z,ax(wr-el-Z*.32))@rot('Z',t*(47 if not battle else 24)))
  for i,n in enumerate(('index','middle','ring','little','thumb')):
   p='hand'+tag
   for j in range(2 if i==4 else 3):
    key=n+str(j)+tag
    if i==4:
     R=rot('Y',t*(58 if j==0 else -46))@rot('X',(-15 if j==0 else 12)) if battle and t<0 else rot('Y',t*(18 if j==0 else 12))@rot('X',-16 if j==0 else 17)
    else:
     a=(84,72,72)[j] if battle and t<0 else ((39,44,29) if run else (15,30,18) if (walk or battle) else (8,9,7))[j]*(.78+i*.14)
     R=rot('Y',t*a)
    mat[key]=mat[p]@around(bones[key][0],R);p=key
 if battle:
  mat['Sword_R']=mat['hand_R']@around(grip,rot('X',-90))
 else:
  pivot=V((-.629,.303,2.511))
  mat['Sword_R']=mat['sheath']@spin(grip,pivot,orient(-Z,ax((.994,0,-1.533))))

 # Delay stays continuous around each cyclic clip endpoint.
 def wave(lag):
  return (sample(moves[name],frame-lag)[3]-yaw)*ease((moves[name][-1][0]-frame)/7) if battle else sin(theta-lag*.114)*(5.8 if walk else 1.25)
 def trail(n,rx,ry,rz=0):
  parent=bones[n][2]
  mat[n]=mat[parent]@around(bones[n][0],rot('X',rx)@rot('Y',ry)@rot('Z',rz))
 if run:
  # Secondary tracks follow the previous push, lagging further along the silhouette.
  mat['hair']=mat['head']@around(bones['hair'][0],rot('X',21.4+3.1*sin(theta*2-.57))@rot('Y',4.1*cos(theta-.52)))
  for i,q in enumerate(['_R','_C','_L']):
   a=theta-.172*i
   trail('hair'+q,8.25+6.12*sin(2*a-1.31),4.27*sin(a-.64),4.15*cos(a-.525))
   trail('hairTip'+q,-6.4+11.6*sin(2*a-2.54),6.9*sin(a-1.22),3.65*cos(a-1.44))
  # Lead the ribbon past the hip first, then let its free end stream backwards.
  trail('belt',-23+4.5*sin(2*theta-.48),-23.5-5.6*cos(theta-.5),-11+5.28*sin(theta))
  trail('beltTip',63+13.2*sin(2*theta-1.37),-5.51*cos(theta-.94),-13+8.1*cos(theta-.27))
  trail('pendant',-35.6-3.5*sin(2*theta-1.19),-6.4*cos(theta-.85))
  trail('tassel',-6.46*sin(2*theta-1.81),-8.1*cos(theta-1.67))
  for t,tag in side.items():
   trail('sleeve'+tag,t*3.39*sin(theta-.17),t*2.27*cos(theta-.591))
  return mat
 for i,q in enumerate(['_R','_C','_L']):
  a=wave(i+3)
  trail('hair'+q,4+.07*abs(a),.23*a,.24*a)
  a=wave(i+6)
  trail('hairTip'+q,1+.11*abs(a)+(0 if battle else 2.51*sin(theta*2-.493*i)),.31*a,.21*a)
 trail('beltTip',-.14*abs(wave(6)),-.42*wave(6))
 trail('pendant',-4.0-abs(lean)*.6-(8 if walk else 12 if battle else 0),-.38*wave(3))
 trail('tassel',-4-abs(wave(5))*.11,-.28*wave(6))
 for t,tag in side.items():trail('sleeve'+tag,t*.091*wave(3),.041*wave(3))
 if not (walk or battle):
  # Cover the inner wrist with the opened cuff, leave the top hand visible.
  for t,tag in side.items():
   end=mat['fore'+tag]@sym(wrist,t)
   start=mat['fore'+tag]@sym(elbow,t)
   fold=orient(end-start,ax((-t,-.105,-.361)))
   mat['sleeve'+tag]=T(ax((-t,-.16,.28))*(.161 if t<0 else .149))@around(end,fold)@mat['sleeve'+tag]
 return mat


# Bake armature-relative motion into editable Blender actions. No Python callback at playback.
# Draw and Return interpolate from the closed rest to the common ready stance.
# Lateral clearance is in the chest-local XZ plane until the blade is outside.
neutral=pose('idle',0)
ready=pose('cut',0)
def mix_rot(a,b,w):
 return a.to_quaternion().slerp(b.to_quaternion(),clamp(w)).to_matrix().to_4x4()
def mix_frame(a,b,o,w):
 return spin(o,(a@o).lerp(b@o,w),mix_rot(a,b,w))
def chest_local(collection,n):
 return collection['chest'].inverted()@collection[n]
def dir_only(m):
 return m.to_3x3().to_4x4()
def from_track(keys,t):
 return V(sample(keys,t))
def transfer(name,frame):
 # The return has a longer alignment phase, and a relaxed release.
 if name=='draw':
  u=frame
 else:
  u=arc(frame,[(0,21,0),(6,17,-.9),(12,11.44,-.78),(16,8.59,-.61),(19,7,-.48),(24,3.9,-.78),(30,0,0)])
 if u<=0:return neutral
 if u>=21:return ready
 f=ease((u-.75)/19.75)
 mat={n:mix_frame(neutral[n],ready[n],bones[n][0],f) for n in bones}
 # Keep the torso swept clear of the raised right elbow. Step back before advancing.
 for t in (-1,1):
  tag=side[t]
  p=ease((u-(1.4 if t>0 else 10.1))/9.2)
  sole_target=mix_frame(neutral['foot'+tag],ready['foot'+tag],sym(ankle,t),p)
  sole_target=T(Z*.082*sin(pi*p))@sole_target
  mat['foot'+tag]=sole_target;mat['toe'+tag]=sole_target
  ph=mat['hips']@sym(pelvis,t)
  an=sole_target@sym(ankle,t)
  kn=joint(ph,an,(pelvis-knee).length,(knee-ankle).length,F+X*t*(.065+.055*f))
  mat['thigh'+tag]=segment('thigh'+tag,ph,kn)
  mat['shin'+tag]=segment('shin'+tag,kn,an)
 # Brief clearance on the back locks only. The front fringe stays with the head.
 brush=ease((u-2.3)/4.9)*(1-ease((u-11.8)/8.7))
 for i,q in enumerate(['_R','_C','_L']):
  for n in ['hair'+q,'hairTip'+q]:
   angle=brush*(1-i*.21)
   mat[n]=mat[n]@around(bones['hair'][0],rot('X',9*angle)@rot('Y',-12*angle))
 # Place the sword, then solve the arm backwards from the same grip point.
 start=chest_local(neutral,'Sword_R')
 finish=chest_local(ready,'Sword_R')
 p0=start@grip;p1=finish@grip
 a0=start.to_3x3()@(-Z);a1=finish.to_3x3()@(-Z)
 h0=dir_only(start)@rot('X',90)
 h1=dir_only(finish)@rot('X',90)
 if u<=7:
  P=p0;A=a0;H=h0
 elif u<=9:
  P=p0-a0*(.212*ease((u-7)/2));A=a0;H=h0
 else:
  positions=[[9,*(p0-a0*.212)],[10,-.839,.266,2.665],[11,-.906,.26,2.593],
             [12,-.998,.209,2.486],[13,-1.027,.058,2.349],[14,-1.005,-.152,2.193],
             [16,-.814,-.459,1.992],[18.4,-.681,-.525,1.954],[20.4,*p1],[21,*p1]]
  axes=[[9,*a0],[10,.409,.149,-.905],[11,.109,.101,-.992],[12,-.176,-.109,-.98],
        [13,-.414,-.324,-.849],[14,-.6,-.548,-.589],[16,-.687,-.713,-.139],
        [18,-.537,-.821,.192],[20.4,*a1],[21,*a1]]
  P=from_track(positions,u);A=ax(from_track(axes,u))
  r=mix_rot(h0,h1,ease((u-11)/9.4))
  H=orient(r@F,A)@r
 # The hand grips rigidly during extraction. The elbow solves on an outside pole.
 sh=sym(shoulder,-1);wr0=sym(wrist,-1);el0=sym(elbow,-1)
 C=mat['chest']
 mat['sheath']=C@chest_local(neutral,'sheath')
 open_angle=112*ease((u-6.2)/2.65)*(1-ease((u-12)/3.74))
 mat['sheathCover']=mat['sheath']@around(lid_top,rot(draw_axis,open_angle))
 mat['clavicle_R']=C
 socket=P-H@(grip-wr0)
 grasp=ease((u-.31)/6.69)
 if u<7:
  wave=4*grasp*(1-grasp)
  base=chest_local(neutral,'hand_R')
  socket=(base@wr0).lerp(socket,grasp)+V((-.421,-.119,.079))*wave
  H=mix_rot(base,h0,grasp)
 slide=.076*ease((u-14)/6.4)
 target=socket-A*slide
 endpole=(chest_local(ready,'fore_R')@el0)-sh
 pole=V((-.87,.08,-1.0))
 pole=pole.lerp(V((-.36,-1.3,-.29)),ease((u-1)/5))
 pole=pole.lerp(endpole,ease((u-9.5)/4.1))
 assert (sh-target).length <= (shoulder-elbow).length+(elbow-wrist).length+.00001,(name,frame)
 jointpos=joint(sh,target,(shoulder-elbow).length,(elbow-wrist).length,ax(pole))
 mat['upper_R']=segment('upper_R',C@sh,C@jointpos)
 mat['fore_R']=segment('fore_R',C@jointpos,C@target)
 mat['hand_R']=C@spin(wr0,socket,H)
 mat['Sword_R']=C@start if u<7 else mat['hand_R']@around(grip,rot('X',-90))
 mat['sleeve_R']=mat['fore_R']@mix_frame(neutral['fore_R'].inverted()@neutral['sleeve_R'],ready['fore_R'].inverted()@ready['sleeve_R'],el0,ease(u/5))
 # Raise the cuff on the forearm as the palm wraps the hilt.
 tuck=ease((u-2)/3)*(1-ease((u-13)/7.4))
 mat['sleeve_R']=T(ax(C@(jointpos-target)-C@V())*.162*tuck)@mat['sleeve_R']
 # Close fingers just as the palm meets the grip, not during the preceding reach.
 curl=ease((u-4.75)/2.25)
 for i,digit in enumerate(('index','middle','ring','little','thumb')):
  parent='hand_R'
  for j in range(2 if i==4 else 3):
   n=digit+str(j)+'_R'
   a=neutral[parent].inverted()@neutral[n]
   b=ready[parent].inverted()@ready[n]
   mat[n]=mat[parent]@mix_frame(a,b,bones[n][0],curl)
   parent=n
 return mat

rest={b.name:b.matrix_local.copy() for b in data.bones}
# Fitting pose for orthographic tailoring checks. Does not drive gameplay.
# The active Idle and all nine R9 gameplay actions keep their original transforms.
def fit_pose():
 mat={n:Matrix.Identity(4) for n in bones}
 for t,tag in side.items():
  w=sym(wrist,t)
  mat['hand'+tag]=around(w,rot('Z',t*33)@rot('Y',-t*9))
  for i,n in enumerate(('index','middle','ring','little','thumb')):
   parent='hand'+tag
   for j in range(2 if i==4 else 3):
    q=n+str(j)+tag
    bend=((28,18)[j] if i==4 else (16+4*i,19+4*i,4+4*i)[j])
    spread=(-13 if i==4 else (i-1.55)*3.6) if j==0 else 0
    mat[q]=mat[parent]@around(bones[q][0],rot('Y',t*bend)@rot('X',spread))
    parent=q
 for n in ('sheath','sheathCover','Sword_R'):mat[n]=neutral[n].copy()
 return mat
def local_keys(name,t):
 mat=fit_pose() if name=='fit' else transfer(name,t) if name in ('draw','return') else pose(name,t);out={}
 for n,(_,_,parent) in bones.items():
  rel=mat[parent].inverted()@mat[n] if parent else mat[n]
  x=rest[n].inverted()@rel@rest[n]
  out[n]=(x.translation,x.to_quaternion())
 return out
def bake(label,samples,cut_at=None):
 act=B.data.actions.new(label);act.use_fake_user=True
 slot=act.slots.new('OBJECT','Human')
 strip=act.layers.new('Motion').strips.new(type='KEYFRAME')
 bag=strip.channelbag(slot,ensure=True)
 for n in bones:
  prev=None;values=[]
  for sample in samples:
   v,q=sample[n];q=q.copy()
   if prev and q.dot(prev)<0:q.negate()
   values.append((*v,*q));prev=q
  for c,channel in enumerate(zip(*values)):
   prop,j=('location',c) if c<3 else ('rotation_quaternion',c-3)
   fc=bag.fcurves.new(rig.pose.bones[n].path_from_id(prop),index=j,group_name=n)
   points=list(enumerate(channel))
   fc.keyframe_points.add(len(points))
   fc.keyframe_points.foreach_set('co',[v for pair in points for v in pair])
   for pt in fc.keyframe_points:pt.interpolation='CONSTANT' if pt.co.x==cut_at else 'LINEAR'
   fc.update()
 return act
s.render.fps=60;s.render.fps_base=1;s.frame_start=0
clips={}
for i,k in enumerate(['idle','walk',*moves,'run','draw','return'],1):
 length=moves[k][-1][0] if k in moves else run_cycle if k=='run' else {'draw':21,'return':30}.get(k,52)
 clips[k]=[local_keys(k,t) for t in range(length+1)]

 if k=='run':
  for n in bones:
   begin=clips[k][0][n];end=clips[k][-1][n]
   assert (begin[0]-end[0]).length<1e-5 and abs(begin[1].dot(end[1]))>.99999,n
 bake(k.capitalize(),clips[k])
# The entry and exit of each sword action share the two connector poses.
def same_pose(a,b):
 for key in bones:
  av,aq=a[key];bv,bq=b[key]
  assert (av-bv).length<.00001 and abs(aq.dot(bq))>.99999,key
same_pose(clips['draw'][0],clips['idle'][0])
same_pose(clips['return'][-1],clips['idle'][0])
for k in moves:
 same_pose(clips['draw'][-1],clips[k][0])
 same_pose(clips['return'][0],clips[k][-1])
for action,limit in [('draw',7),('return',19)]:
 for t in range(len(clips[action])):
  m=transfer(action,t)
  seated=t<=limit if action=='draw' else t>=limit
  held=t>=limit if action=='draw' else t<=limit
  for state,parent,reference in [(seated,'sheath',neutral),(held,'hand_R',ready)]:
   if state:
    a=m[parent].inverted()@m['Sword_R']
    b=reference[parent].inverted()@reference['Sword_R']
    assert max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4))<1e-5,(action,t,parent)
bake('Fit',[local_keys('fit',0)])
s.frame_end=51
anim=rig.animation_data_create();anim.action=B.data.actions['Idle'];anim.action_slot=anim.action.slots[0]
s.frame_set(0)

# Catalog in Blender. Simple expressions work even when auto-execution is disabled.
variants={'Face':('FaceF','FaceM'),'Hair':('HairLong','HairPony'),'Costume':tuple(k if k in parts else None for k in wardrobe),'Trinket':(None,'Pendant','Sachet')}
for prop,pair in variants.items():
 rig[prop]=1 if prop=='Trinket' else 0
 rig.id_properties_ui(prop).update(min=0,max=len(pair)-1,description=' / '.join(str(i)+' = '+(v or 'None') for i,v in enumerate(pair)))
 for i,k in enumerate(pair):
  if not k:continue
  for field in ['hide_render','hide_viewport']:
   driver=parts[k].driver_add(field).driver;driver.type='SCRIPTED'
   v=driver.variables.new();v.name='choice';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]'
   driver.expression='choice!='+str(i)
for field in ['hide_render','hide_viewport']:
 driver=parts['MaleBinding'].driver_add(field).driver
 for n,prop in [('sex','Face'),('cut','Costume')]:
  v=driver.variables.new();v.name=n;v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]'
 driver.expression='sex!=1 or cut>2'
for k in ['Sword','Scabbard']:
 rig[k]=True
 for field in ['hide_render','hide_viewport']:
  driver=parts[k].driver_add(field).driver
  v=driver.variables.new();v.name='show';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+k+'"]'
  driver.expression='not show'
for k,label in [('Mask','面巾'),('Hood','背部兜帽'),('Quiver','箭袋（佩剑与剑鞘优先）'),('Bag','药袋'),('Hat','斗笠（收发）')]:
 rig[k]=False
 rig.id_properties_ui(k).update(description=label)
 if k in ('Mask','Hat'):parts[k]['D59']='Headwear'
 for field in ['hide_render','hide_viewport']:
  driver=parts[k].driver_add(field).driver
  for var,name in ([('enable',k),('blade','Sword'),('case','Scabbard')] if k=='Quiver' else [('enable',k)]):
   v=driver.variables.new();v.name=var;v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+name+'"]'
  driver.expression='(not enable) or blade or case' if k=='Quiver' else 'not enable'
def tilt_hat(item):
 # Tip the brim as the upright blade passes the right temple. Read the
 # evaluated wrist in armature space. No extra keys on the combat clips.
 piv=V((0,0,2.88))
 item.shape_key_add(name='Basis',from_mix=False)
 k=item.shape_key_add(name='挑檐避剑',from_mix=False)
 for v in k.data:
  p=v.co.copy()
  width=max(0,min(1,(.51-p.x)/.99))
  angle=.669+.139*width
  raised=piv+Matrix.Rotation(angle,3,'Y')@(p-piv)
  if p.x*p.x+p.y*p.y<.34 and p.z<3.474:
   v.co=p.lerp(raised,max(0,min(1,(p.z-2.77)/.57)))
  else:v.co=raised
 d=k.driver_add('value').driver
 d.type='SCRIPTED'
 for var,path in [('h','pose.bones["hand_R"].head[2]'),('y','pose.bones["hand_R"].head[1]'),('b','pose.bones["Sword_R"].tail[2]'),('on','["Sword"]')]:
  v=d.variables.new();v.name=var;v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path=path
 d.expression='max(0,min(1,(h-1.987)*2.26,(y+1.83)*1.6,(b-h-.15)*2.9)) if on else 0'

tilt_hat(parts['Hat'])
for area in B.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  space.region_3d.view_distance=5.97;space.region_3d.view_location=V((0,0,1.97))
  space.region_3d.view_rotation=(rot('Z',14)@rot('X',71)).to_quaternion()
  space.region_3d.view_perspective='ORTHO'
  space.shading.type='SOLID';space.shading.color_type='VERTEX'
  space.overlay.show_overlays=False
 if area.type=='PROPERTIES':area.spaces.active.context='OBJECT'
# Paint broad material gradients sampled on the final subdivided surface.
# Each mesh has one color per corner. The same palette is used for preview and export.
def paint(group,key,p,n,c):
 x,y,z=p;nx,ny,nz=n
 if key=='skin':
  if group in ('FaceF','FaceM'):
   if group=='FaceM':c=(c[0]*.948,c[1]*.881,c[2]*.794)
   blush=M.exp(-((abs(x)-.214)/.088)**2-((z-2.865)/.078)**2)*clamp(-y*5)
   shade=clamp((z-3.043)*3.8)+.58*clamp((2.787-z)*5)+.3*clamp((abs(x)-.225)*6)
   return (c[0]*(1-.15*shade),c[1]*(1-(.29 if group=='FaceF' else .16)*blush-.27*shade),c[2]*(1-(.19 if group=='FaceF' else .13)*blush-.24*shade))
  if group in ('RobeHerb','RobeFerry') and x>0 and z<1.544 and z>1.245 and x>.492:
   # Warm fingers recede under the opposite hand, light line on the knuckle.
   k=.48*clamp((1.551-z)/.076)
   c=(c[0]*(1-.29*k),c[1]*(1-.507*k),c[2]*(1-.63*k))
  w=.74 if z>2.33 else .86+.106*clamp(nz)-.129*clamp(-ny)
  return (c[0]*(w+.094),c[1]*w,c[2]*w*.916)
 if key in ('pelage','softfur','lightfur','russetfur','tipfur','creamfur','umberfur'):
  # Broken warm glints along the grain, darker below the shoulder.
  shade=.85+.193*clamp((z-2.09)/.41)+.117*max(0,nz)-.06*nx
  shade+=.08*sin(74*x-39*y+42*z)+.08*cos(x*78+z*19)
  return tuple(u*shade for u in c)
 if group=='RobeNight' and key in ('dye','indigo','storm','nightfog','bluefold','ashfold'):
  satin=.94+.105*max(0,nz)+.098*cos(18*x+11*y+9*z)
  if z<1.68:satin-=.18*max(0,cos(12*M.atan2(x,-y)))
  return tuple(u*satin for u in c)
 if key in ('hair','coal','dark','braid','chestnut'):
  # The warm, broken light band spans the fringe and small side locks.
  angle=M.atan2(x,-y)
  lights=.79+.28*nz-.13*nx+.1*ny
  if z>3.1:
   band=M.exp(-((z-3.445+.044*cos(4*angle))/.104)**2)
   if z>3.62:band=M.exp(-((z-3.853+.05*x)/.064)**2)
   lights+=band*(1.07+.57*cos(21*angle+.45*sin(z*18)))+.23*max(0,sin(angle*17+z*4))
  else:
   lights+=.27*cos(23*x+z*2)+.41*max(0,ny)
  return tuple(u*max(.45,lights) for u in c)
 if key in ('silk','aqua','cream','seagreen','night','plum','dusk','indigo','dye','storm','moss','sage','oak','rust','cinder','windblue','willow','muslin','husk','field','umber','brick','denim','rain'):
  a=M.atan2(x/.55,-y/.41)
  k=1
  if z<1.67 and group.startswith('Robe'):
   # Gentle warm occlusion between pleats and under the waist.
   groove=(1-cos(a*12))*.5
   k=.983-.316*groove-.245*clamp((z-1.34)*4)
   k+=.069*cos(5*a+3.53*z)-.033*cos(17*a-1.9*z)
   if key=='aqua':k+=.21*cos(4*a+z)-.14*cos(a*12+2)
   if key=='plum':k+=.24*cos(5*a+z)-.13*cos(a*8+2)
   if key=='silk':
    k-=.145*max(0,cos(a*6.1+3.11))*clamp((.89-z)/.5)
  elif abs(x)>.32:
   k=.963-.31*max(0,-nx*(1 if x>0 else -1))-.164*cos(21*z+4*abs(x))-.154*max(0,cos(17*x+6*z))
   k-=.12*max(0,sin(13*y+29*z-5*x))**2
  else:k=.92+.07*nz-.22*clamp((z-2.29)*4)-.105*(cos(x*25+z*13)**4)
  if key in ('plum','night','dusk'):k*=1.12
  if key in ('silk','cream'):
   return c[0]*(.155+.845*k),c[1]*k,c[2]*(.095+.905*k)
  return tuple(u*max(.39,k) for u in c)
 if key in ('gold','bronze','boot','jade','red','wine','deep','blue','mint'):
  w=.85+.32*nz-.19*nx+.22*max(0,-ny)
  if key=='boot':w+=.24*max(0,-ny)
  if key in ('red','wine'):w*=.895+.129*cos(11*z+24*x)
  return tuple(u*w for u in c)
 return c
for ob in parts.values():
 me=ob.data
 # Material-space weave. glTF maps (x,y,z) to (x,z,-y) and inverts V.
 if ob.name.startswith(('Robe','Hair')):
  uv=me.uv_layers.new(name='Weave')
  for corner in me.loops:
   x,y,z=me.vertices[corner.vertex_index].co
   uv.data[corner.index].uv=(x-.75*y,1-z-.15*x+.2*y)
 colors=me.color_attributes.new(name='Palette',type='BYTE_COLOR',domain='CORNER')
 me.color_attributes.active_color=colors
 cache={}
 for face in me.polygons:
  m=me.materials[face.material_index];base=m.diffuse_color[:3]
  for i in face.loop_indices:
   vid=me.loops[i].vertex_index
   key=(vid,face.material_index)
   if key not in cache:
    v=me.vertices[vid];cache[key]=(*paint(ob.name,m.name,v.co,v.normal,base),1)
   colors.data[i].color=cache[key]
for m in mats.values():
 nt=m.node_tree
 n=nt.nodes.new('ShaderNodeVertexColor');n.layer_name='Palette';n.location=(-460,-311)
 mix=nt.nodes.new('ShaderNodeVectorMath');mix.operation='MULTIPLY';mix.location=(-76,-211)
 old=next(i for i in nt.nodes if i.type=='EMISSION')
 fac=next(i for i in nt.nodes if i.type=='VALTORGB')
 for e in fac.color_ramp.elements:e.color=(.64+.43*e.position,)*3+(1,)
 nt.links.new(fac.outputs[0],mix.inputs[0]);nt.links.new(n.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],old.inputs[0])
# Keep the basic wardrobe build inspectable without loading optional portrait code.
# This hook runs at authoring time, never when opening the saved .blend.
if (D/'appearance.py').exists() and 'costume-only' not in sys.argv:
 sys.dont_write_bytecode=True
 sys.path.insert(0,str(D))
 import appearance
 appearance.build_appearance(globals())
 # Match the mask to the same adjustable cheek and mandible curves used
 # for Portrait. Loose cloth below the chin keeps a little ease at all sizes.
 from appearance import portrait,geometry
 import numpy as np
 # With a sword on the same side, lower the hanging case just below the
 # passing guard. Only the two flexible ties stretch. The cap and the bottle
 # move together. No pose channels, bone lengths or fitted clothing change.
 pouch=parts['Bag']
 pouch_base=geometry.points(pouch)
 clearance=np.clip((1.682-pouch_base[:,2])/.274,0,1)
 pouch_base[:,1]+=.009*clearance
 pouch_base[:,2]-=.132*clearance
 geometry.key(pouch,'佩剑 · 放长药袋系带',pouch_base,rig,'s',dict(s='Sword'))
 covering=parts['Mask']
 base=geometry.points(covering)
 def drape(points):
  delta=points-base
  scale=np.clip((base[:,2]-2.596)/.137,0,1)
  delta[:,0]*=.58+.42*scale
  return base+delta
 geometry.key(covering,'长颌',drape(portrait.morph(base,7)),rig,'sx if ft>0 else 0',dict(sx='Face',ft='FaceType'))
 for i,name in enumerate(portrait.FACES,1):
  if i>1:geometry.key(covering,name,drape(portrait.morph(base,i)),rig,'ft=='+str(i),dict(ft='FaceType'))
 for i in (4,5):
  geometry.key(covering,'男修 · '+portrait.FACES[i-1],drape(base+portrait.male_delta(base,i)),rig,f's==1 and f=={i}',dict(s='Face',f='FaceType'))
 for prop,desc in list(portrait.FACIAL.items())[:9]:
  geometry.key(covering,desc,drape(portrait.adjust(base,prop)),rig,'v if ft>0 else 0',dict(v=prop,ft='FaceType'),True)
B.context.view_layer.update()
B.ops.wm.save_as_mainfile(filepath=str(D/'Human.blend'),compress=True)



