"""D53. Run this script with Blender 5.3 --background --factory-startup. Native geometry only."""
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
def clamp(a,lo=0,hi=1):return max(lo,min(hi,a))
def T(v):return Matrix.Translation(V(v))
def rot(c,d):return Matrix.Rotation(radians(d),4,c)
def ax(v):return V(v).normalized()
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y
side={-1:'.R',1:'.L'}
hip=V((0,0,1.49));shoulder=V((.34,0,2.30))
def sym(v,t):return V((v[0]*t,v[1],v[2]))
elbow=V((.535,-.046,1.921));wrist=V((.615,-.206,1.551))
knee=V((.185,-.067,.83));ankle=V((.193,0,.166))
pelvis=V((.167,0,1.49))
group('00 · Body')
lathe('Inner tunic',[(1.324,.241,.147,0),(1.5,.258,.16,0),(1.76,.229,.147,0),(2.04,.279,.174,0),(2.32,.304,.151,0),(2.43,.214,.127,0),(2.495,.125,.104,0),(2.73,.113,.105,0)],'skin','torso')
for t in (-1,1):
 tag=side[t]
 tube('Leg',[(t*.167,0,1.56),(t*.173,-.02,1.393),(t*.18,-.065,.87),(t*.185,-.067,.83),(t*.187,-.052,.663),(t*.193,-.01,.37),(t*.193,0,.127)],[.10,.099,.091,.086,.1,.085,.082],'pants','leg'+tag)
 tube('Arm',[sym(p,t) for p in ((.266,0,2.328),shoulder,(.45,-.026,2.09),elbow,(.57,-.115,1.78),wrist,(.615,-.206,1.52))],[.06,.101,.084,.08,.082,.062,.061],'skin','arm'+tag)
 ball('Cloth shoe',(t*.193,-.067,.109),(.134,.246,.109),'boot','foot'+tag)
 ball('Sole',(t*.193,-.068,.045),(.136,.244,.044),'dark','foot'+tag)
 tube('Vamp',[(t*.193-.117,-.187,.134),(t*.193,-.215,.228),(t*.193+.117,-.187,.134)],.017,'gold','foot'+tag)
 # Five separately articulated digits. Grip is authored in hand space.
 w=sym(wrist,t)
 tube('Wrist',[w-Z*.057,w+Z*.015,w+Z*.069],[.062,.065,.053],'skin','hand'+tag,sub=0)
 ball('Palm',w-Z*.063,(.073,.087,.099),'skin','hand'+tag)
 for i,n in enumerate(('index','middle','ring','little')):
  v=w+Y*((i-1.5)*.036)-Z*.115
  lengths=(.052,.04,.032)
  for j,h in enumerate(lengths):
   h=h*[.93,1,.93,.77][i]
   tube(n+str(j),[v+Z*.012,v-Z*h*.46,v-Z*(h+.009)],[.022,.023,.019],'skin',n+str(j)+tag,sub=0,N=8)
   v-=Z*h
  ball('Pad',v,(.017,.017,.02),'skin',n+'2'+tag,N=8)
 v=w+V((-t*.025,-.058,-.036))
 for j,h in enumerate((.059,.053)):
  tube('Thumb',[v+Z*.012,v-Z*h*.5,v-Z*(h+.013)],[.031,.033,.026],'skin','thumb'+str(j)+tag,sub=0)
  v-=Z*h
group('10 · Face')
lathe('Face',[(2.606,.066,.085,-.13),(2.635,.155,.136,-.114),(2.706,.287,.254,-.073),(2.811,.387,.34,-.027),(2.964,.399,.382,0),(3.16,.407,.398,0),(3.392,.377,.355,.014),(3.51,.245,.248,.013),(3.57,.05,.05,.01)],'skin',sub=2,N=44)
for t in (-1,1):
 ball('Ear',(t*.372,-.06,2.917),(.062,.048,.086),'skin')
 ball('Drop',(t*.435,-.14,2.817),(.026,.023,.064),'jade')
 ball('Bead',(t*.435,-.14,2.884),(.028,.022,.028),'gold')
 x=.156*t
 ball('Ink',(x,-.351,2.961),(.043,.027,.057),'lash')
 ball('Iris',(x,-.374,2.945),(.024,.011,.022),'iris')
 ball('Glint',(x-.013,-.38,2.981),(.011,.006,.011),'cream',N=8)
 tube('Eyelid',[(.10*t,-.378,2.985),(.13*t,-.377,3.02),(.18*t,-.353,3.02),(.233*t,-.32,3.009)],[.006,.016,.021,.004],'lash')
 tube('Brow',[(.067*t,-.397,3.07),(.13*t,-.386,3.106),(.204*t,-.349,3.107),(.265*t,-.305,3.078)],[.006,.018,.018,.002],'brow')
tube('Mouth',[(-.051,-.38,2.798),(0,-.383,2.788),(.05,-.38,2.811)],[.004,.013,.004],'mouth')
group('20 · Hair B')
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
if True:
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

for ob in G.objects:
 if ob.name.startswith('Long fall'):bind[ob]='fall'
 elif ob.name.startswith(('Temple','Hair cap','Side fringe','Bang','Tendril','Reflected','Silk glint','Sheen','Flyaway')):
  for v in ob.data.vertices:
   x,y,z=v.co;v.co=(x*.944,y*.908,3.05+(z-3.05)*.946)
 else:
  for v in ob.data.vertices:v.co.x*=.89;v.co.z-=.025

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
   C=V((t*x,y,z)); u=ax(sym(wrist-elbow,t));back=ax(Y-u*u.dot(Y));down=-t*u.cross(back)
   return [C+down*(cos(q)*h)+back*(sin(q)*w) for q in [(i-2)*2*pi/14 for i in range(14)]]

  for x,y,z,w,h in [(.406,0,2.259,.16,.162),(.476,-.022,2.091,.16,.164),(.52,-.04,1.975,.16,.17),(.542,-.052,1.898,.16,.175),(.562,-.099,1.807,.144 if a else .182,.148 if a else .19),(.584,-.142,1.702,.117 if a else .194,.127 if a else .217),(.595,-.168,1.647,.113 if a else .201,.118 if a else .221),(.604,-.183,1.606,.112 if a else .203,.116 if a else .224)]:
   r=sleeve(x,y,z,w,h);ids=list(range(len(pts),len(pts)+14));pts+=r
   for i in range(14):
    f=(loop[i],loop[(i+1)%14],ids[(i+1)%14],ids[i])
    faces.append(f if t<0 else f[::-1])
   loop=ids

  w,h=(.113,.117) if a else (.204,.225)
  d=ax(wrist-elbow)
  def cuff(offset,k=1):
   x,y,z=wrist+d*(offset-.041)
   return sleeve(x,y,z,k*w,k*h)
  for label,depth,c in [('Facing',[-.085,-.007],trim),('Braid',[-.103,-.088],'gold'),('Fine piping',[-.027,-.013],'gold')]:
   skin(label,[cuff(o,1.019) for o in depth],c,'fore'+side[t],0,False)
  skin('Lining',[cuff(-.007,1.01),cuff(-.006,.91),cuff(-.047,.44),cuff(-.055,.27)],trim,'fore'+side[t],1,False)
 keep=sorted(set(i for f in faces for i in f));remap={k:j for j,k in enumerate(keep)}
 ob=mesh('Continuous jacket',[pts[i] for i in keep],[tuple(remap[i] for i in f) for f in faces],cloth,'coat',sub=2)
 import bmesh
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()

 sleeves=list(ob.data.vertices)[-224:]
 # The 112 vertices per side are shared with the shoulder opening.
 ob['body_end']=len(ob.data.vertices)-224
for a in range(2):
 group('7'+str(a)+(' Jade' if a else ' Ivory'))
 cloth,trim,under=('aqua','deep','blue') if a else ('silk','bronze','cream')
 coat(a,cloth,trim)
 hem=.768 if a else .304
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
  tube('Cross lapel',path,.077,trim,'root',flat=.48)
  tube('Lapel facing',[(x,y-.025,z) for x,y,z in path],.059,'mint' if a else 'cream','root',flat=.4)
  tube('Collar stitch',[(x+t*.024,y-.05,z) for x,y,z in path],.009,'gold','root',flat=.56)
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

 if a:
  for t in [-1,1]:
   tag=side[t]
   tube('Gaiter',[(.19*t,-.046,.68),(.19*t,-.029,.589),(.193*t,0,.223),(.193*t,0,.132)],[.124,.13,.103,.099],'deep','shin'+tag)
   for z in [.24,.56,.6]:
    y=-.03 if z>.4 else -.004
    skin('Boot tie',[ring(z,t*.193,y,.134 if z>.4 else .113,.137 if z>.4 else .114),ring(z+.023,t*.193,y,.135 if z>.4 else .115,.138 if z>.4 else .115)],'gold' if z==.6 else 'aqua','shin'+tag,0)
   tube('Shoulder braid',[(t*.126,-.122,2.498),(t*.25,-.156,2.434),(t*.35,-.136,2.392),(t*.424,-.117,2.314)],.028,'deep','torso')
  for ob in G.objects:
   if ob.name.startswith(('Silk sash','Ribbon')):
    for p in ob.data.vertices:p.co.x=.194+(p.co.x-.194)*.34;p.co.z+=.19*max(0,1.76-p.co.z)
 else:
  for i in range(-2,3):
   tube('Fringe',[(-.07,-.373,1.271),(-.066+i*.016,-.403,1.05),(-.061+i*.014,-.427,.881)],[.008,.014,.003],'jade' if i%2 else 'mint','root',flat=.65)
  for t in [-1,1]:
   tube('Loop',[(t*.044,-.27,1.767),(t*.124,-.28,1.812),(t*.217,-.221,1.791),(t*.156,-.27,1.726),(t*.056,-.264,1.747)],.021,'wine','root')
 for ob in G.objects:
  if bind[ob]=='root':
   bind[ob]='torso' if 'collar' in ob.name.lower() or 'lapel' in ob.name.lower() else 'sash' if ob.name.startswith(('Silk sash','Ribbon')) else 'lower' if ob.name.startswith(('Overrobe','Underskirt','Skirt','Embroidered','Fold','Fringe','Pendant','Gilt')) else 'waist'
group('80 · Sword')
# Independent right hand socket. The local blade is parallel to -Z.
grip=sym(wrist,-1)+V((.045,-.035,-.083))
def bladepoint(h,x=0,y=0):return grip+V((x,y,-h))
def rod(n,h1,h2,w,c):tube(n,[bladepoint(h1),bladepoint(h2)],w,c,'Sword.R',sub=0,N=12)
rod('Grip',-.166,.183,.031,'wine')
for i in range(7):rod('Wrap',-.143+i*.05,-.128+i*.05,.032,'bronze')
ball('Pommel',bladepoint(-.162),(.063,.062,.08),'gold','Sword.R')
tube('Guard',[bladepoint(.232,0,-.212),bladepoint(.163,0,-.11),bladepoint(.155),bladepoint(.163,0,.11),bladepoint(.232,0,.212)],[.022,.044,.062,.044,.022],'gold','Sword.R')
ball('Guard jade',bladepoint(.171,.0),(.068,.058,.057),'jade','Sword.R')
for k in [-1,1]:
 for j in [-1,1]:
  pts=[]
  for h,r in [(.205,.075),(.32,.088),(1.76,.052),(2.038,.001)]:
   pts.extend([bladepoint(h,k*.37*r,0),bladepoint(h,0,r*j)])
  mesh('Jian edge',pts,[(0,1,3,2),(2,3,5,4),(4,5,7,6)],'edge' if j>0 else 'silver','Sword.R',False)
rod('Fuller',.199,1.57,.012,'shade')
group('81 · Scabbard')
tube('Scabbard',[(.532,.297,.768),(-.462,.302,2.301)],.085,'blue','chest',sub=0)
for x,z in [(.522,.784),(-.444,2.273),(-.38,2.175)]:
 tube('Gilt cap',[(x+.017,.301,z-.027),(x-.017,.301,z+.027)],.093,'gold','chest',sub=0)

group('90 · Rig')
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
for t in (-1,1):
 tag=side[t]
 sh,el,wr,ph,kn,an=[sym(v,t) for v in (shoulder,elbow,wrist,pelvis,knee,ankle)]
 bone('clavicle'+tag,(0,0,2.332),sh,'chest')
 bone('upper'+tag,sh,el,'clavicle'+tag)
 bone('fore'+tag,el,wr,'upper'+tag)
 bone('hand'+tag,wr,wr-Z*.115,'fore'+tag)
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
bone('Sword.R',grip,bladepoint(1.94),'hand.R')
B.ops.object.mode_set(mode='OBJECT')
rig.select_set(False);data.display_type='OCTAHEDRAL';rig.show_in_front=False
for cname,prefixes in [('Tailoring',('front','back','belt','hair')),('Digits',('thumb','index','middle','little','ring')),('Weapon',('Sword',))]:
 col=data.collections.new(cname)
 for b in data.bones:
  if b.name.startswith(prefixes):col.assign(b)
rig['Costume']=0
rig.id_properties_ui('Costume').update(min=0,max=1,description='0  Ivory robe  /  1  Jade travel coat')
def blend(x,name1,name2):
 x=clamp(x);return {name1:1-x,name2:x}
def body(z):
 if z<1.94:return blend((z-1.535)/.39,'hips','spine')
 if z<2.415:return blend((z-1.94)/.27,'spine','chest')
 return blend((z-2.415)/.16,'chest','neck')
def weights(ob,p,part):
 x,y,z=p.co;t=1 if x>=0 else -1;tag=side[t]
 if part in bones:return {part:1}
 if part=='waist':return {'spine':1}
 if part=='sash':return blend((1.723-z)/.54,'spine','belt')
 if part=='fall':return blend((3.07-z)/.69,'head','hair')
 if part=='torso':return body(z)
 if part=='lower':
  f=clamp((1.65-z)/.59);h=clamp((.89-z)/.52);u=clamp(.5+x*2.08);v=clamp(.5-y*3.1)
  w={'hips':(1-f)*clamp((1.64-z)*5),'spine':(1-f)*(1-clamp((1.64-z)*5))}
  for suffix,q in [('.L',u),('.R',1-u)]:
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
  return {'upper'+tag:g*(1-f),'fore'+tag:f*g,'chest':1-g}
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
 mod=ob.modifiers.new('Shared human rig','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 if groupname.startswith('00'):
  hidden=ob.vertex_groups.new(name='Covered by both garments')
  pants=next(i for i,slot in enumerate(ob.material_slots) if slot.material==mats['pants'])
  ids={v for f in ob.data.polygons if f.material_index==pants for v in f.vertices if ob.data.vertices[v].co.z>.98}
  hidden.add(list(ids),1,'REPLACE')
  mask=ob.modifiers.new('Hide under clothing','MASK');mask.vertex_group=hidden.name;mask.invert_vertex_group=True
  hidden=ob.vertex_groups.new(name='Covered by long robe')
  ids={v for f in ob.data.polygons if f.material_index==pants for v in f.vertices if ob.data.vertices[v].co.z>.58}
  hidden.add(list(ids),1,'REPLACE')
  mask=ob.modifiers.new('Hide under long robe','MASK');mask.vertex_group=hidden.name;mask.invert_vertex_group=True
  for prop in ['show_viewport','show_render']:
   driver=mask.driver_add(prop).driver;driver.type='SCRIPTED'
   v=driver.variables.new();v.name='suit';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["Costume"]'
   driver.expression='suit==0'
 if groupname.startswith(('70','71')):
  for prop in ['hide_render','hide_viewport']:
   driver=ob.driver_add(prop).driver;driver.type='SCRIPTED'
   v=driver.variables.new();v.name='suit';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["Costume"]'
   driver.expression='suit!='+groupname[1]
 return ob
parts={k[:2]:consolidate(k) for k in groups if k[:2]!='90'}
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
def pose(name,frame):
 walk=name in ('walk','advance');battle=name in moves
 phase=frame/52;theta=phase*2*pi
 drift=F*(phase*1.70) if name=='advance' else V()
 mat={'root':T(drift)}
 lift=step=dx=0
 if battle:
  dx,h,lean,yaw,step,lift,ex,ey,ez,pitch,turn,left,up=sample(moves[name],frame)
  center=hip+F*(dx*.0156)+Z*((h-86)*.0156-.078)
  hyaw=yaw*.29
  swing=0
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
 neck=V((0,0,2.473))
 mat['neck']=spin(neck,mat['chest']@neck,rot('Z',yaw*.61)@rot('X',lean*.65))
 chin=V((0,0,2.598))
 mat['head']=spin(chin,mat['neck']@chin,rot('Z',yaw*.16)@rot('X',lean*.31))
 delay=(sample(moves[name],frame-4)[3]-yaw)*ease((moves[name][-1][0]-frame)/6) if battle else 0
 mat['hair']=mat['head']@around(V((0,.28,3.15)),rot('Z',yaw*.52+delay*.41)@rot('X',-abs(lean)*.46-4-3*swing)@rot('Y',4*swing+delay*.22))
 mat['belt']=mat['spine']@around(V((.19,-.21,1.77)),rot('Z',delay*.72)@rot('X',-13+7*swing-abs(lean)*.71)@rot('Y',-7*swing-delay*.24))
 for t in (-1,1):
  tag=side[t]
  ph=mat['hips']@sym(pelvis,t)
  kn=joint(ph,foot[t],(pelvis-knee).length,(knee-ankle).length,F+X*t*(.12 if battle else .065))
  mat['thigh'+tag]=segment('thigh'+tag,ph,kn)
  mat['shin'+tag]=segment('shin'+tag,kn,foot[t])
  v=((phase+(.5 if t>0 else 0))%1-.5)*2
  ft=-14*sin(2*pi*v)*sin(pi*v) if walk and v>0 else (-4*lift/9 if battle and t<0 else 0)
  mat['foot'+tag]=spin(sym(ankle,t),foot[t],rot('Z',t*(17 if battle else 5))@rot('X',ft))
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
   el=sh+l*ax((t*.433,-.04-.37*a,-1))
   wr=el+h*ax((t*.213,-.358-.64*a,-1))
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
    mat['fore.R']=spin(sym(elbow,t),el,roll.to_matrix().to_4x4())
   mat['hand.R']=spin(sym(wrist,t),wr+axis*.076,R)
  else:
   mat['hand'+tag]=spin(sym(wrist,t),wr,orient(-Z,ax(wr-el-Z*.32))@rot('Z',t*(47 if not battle else 24)))
  for i,n in enumerate(('index','middle','ring','little','thumb')):
   p='hand'+tag
   for j in range(2 if i==4 else 3):
    key=n+str(j)+tag
    if i==4:
     R=rot('Y',t*(58 if j==0 else -46))@rot('X',(-15 if j==0 else 12)) if battle and t<0 else rot('Y',t*(18 if j==0 else 12))@rot('X',-16 if j==0 else 17)
    else:
     a=(84,72,72)[j] if battle and t<0 else (11,23,14)[j]*(.78+i*.14)
     R=rot('Y',t*a)
    mat[key]=mat[p]@around(bones[key][0],R);p=key
 if battle:
  mat['Sword.R']=mat['hand.R']@around(grip,rot('X',-90))
 else:
  pivot=V((-.563,.303,2.457))
  mat['Sword.R']=mat['chest']@spin(grip,pivot,orient(-Z,ax((.994,0,-1.533))))
 return mat


# Bake armature-relative motion into editable Blender actions. No Python callback at playback.
rest={b.name:b.matrix_local.copy() for b in data.bones}
def local_keys(name,t):
 mat=pose(name,t);out={}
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
   if max(channel)-min(channel)<.000001:points=[(1,channel[0]),(len(channel),channel[-1])]
   else:points=list(enumerate(channel,1))
   fc.keyframe_points.add(len(points))
   fc.keyframe_points.foreach_set('co',[v for pair in points for v in pair])
   for pt in fc.keyframe_points:pt.interpolation='CONSTANT' if pt.co.x==cut_at else 'LINEAR'
   fc.update()
 return act
s.render.fps=60;s.render.fps_base=1;s.frame_start=1
clips={}
for i,k in enumerate(['idle','walk','advance',*moves],1):
 length=moves[k][-1][0] if k in moves else 52
 clips[k]=[local_keys(k,t) for t in range(length+1)]
 bake('%02d %s'%(i,k.capitalize()),clips[k])
sequence=clips['walk'][:-1]*2
s.timeline_markers.new('Walk  /  原地行走',frame=1)
cut_at=len(sequence)
s.timeline_markers.new('Cut to guard  /  切至持剑',frame=cut_at+1)
sequence+=[clips['cut'][0]]*18
for k,cn in zip(moves,['挥砍','上挑','刺击','横劈']):
 s.timeline_markers.new(k.capitalize()+'  /  '+cn,frame=len(sequence)+1)
 sequence+=clips[k]+[clips[k][-1]]*22
review=bake('00 Review',sequence,cut_at)
anim=rig.animation_data_create();anim.action=review;anim.action_slot=review.slots[0]
s.frame_end=len(sequence);s.frame_set(1)
s.sync_mode='FRAME_DROP'
print('ACTIONS',list(B.data.actions.keys()),len(sequence),flush=True)

s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(*rgb('eee7d8'),1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=1
cam=B.data.cameras.new('Orthographic');camera=B.data.objects.new('Review camera',cam);s.collection.objects.link(camera);s.camera=camera;cam.type='ORTHO'
def view(yaw=0,tilt=20,wide=4.65,h=480,ratio=1):
 a=radians(yaw);t=radians(tilt);target=V((0,0,2))
 camera.location=target+V((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))*13
 camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=round(h*ratio);s.render.resolution_y=h
 cam.ortho_scale=wide*max(1,ratio)
def outline():
 layer=B.context.view_layer;layer.use_pass_z=True
 tree=B.data.node_groups.new("Ink | depth edge",'CompositorNodeTree')
 s.compositing_node_group=tree;tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 new=tree.nodes.new;link=tree.links.new
 source=new('CompositorNodeRLayers');source.location=(-730,0)
 def calc(op,src,c,x):
  node=new('ShaderNodeMath');node.operation=op;link(src,node.inputs[0]);node.inputs[1].default_value=c;node.location=(x,-90)
  return node.outputs[0]
 depth=calc('MINIMUM',source.outputs['Depth'],19,-540)
 edge=new('CompositorNodeFilter');edge.inputs['Type'].default_value='Sobel';edge.location=(-340,-90)
 link(depth,edge.inputs[0])
 mask=calc('SUBTRACT',edge.outputs[0],.34,-120)
 mask=calc('MULTIPLY',mask,1.2,60);mask.node.use_clamp=True
 mix=new('ShaderNodeMix');mix.data_type='RGBA';mix.location=(280,50)
 link(mask,mix.inputs[0]);link(source.outputs[0],mix.inputs[6]);mix.inputs[7].default_value=(*rgb('302029'),1)
 out=new('NodeGroupOutput');out.location=(510,50);link(mix.outputs[2],out.inputs[0])
outline()
def pic(n):
 s.render.filepath=str(cache/(n+'.png'))
 B.ops.render.render(write_still=True)

def stage():
 me=B.data.meshes.new('Review floor')
 me.from_pydata([(-25,-25,-.015),(25,-25,-.015),(25,25,-.015),(-25,25,-.015)],[],[(0,1,2,3)])
 floor=B.data.objects.new('Review | floor',me);s.collection.objects.link(floor)
 floor.hide_select=True
 c=floor.constraints.new('COPY_LOCATION');c.target=rig;c.subtarget='root';c.use_z=False
 m=B.data.materials.new('Wash');m.use_nodes=True;m.diffuse_color=(*rgb('eee7d8'),1)
 nt=m.node_tree;nt.nodes.clear();new=nt.nodes.new;link=nt.links.new
 co=new('ShaderNodeTexCoord');co.location=(-660,0)
 dist=new('ShaderNodeVectorMath');dist.operation='LENGTH';dist.location=(-445,0);link(co.outputs['Object'],dist.inputs[0])
 ramp=new('ShaderNodeValToRGB');ramp.location=(-250,0);r=ramp.color_ramp
 r.elements[0].color=(*rgb('ac9a83'),1);r.elements[1].color=(*rgb('eee7d8'),1)
 r.elements.new(.74).color=(*rgb('d4c8b4'),1);r.elements.new(.81).color=(*rgb('eee7d8'),1)
 link(dist.outputs['Value'],ramp.inputs[0])
 em=new('ShaderNodeEmission');out=new('ShaderNodeOutputMaterial');out.location=(220,0)
 link(ramp.outputs[0],em.inputs[0]);link(em.outputs[0],out.inputs[0]);me.materials.append(m)
stage()

view(-60,24,6.18,800,1.42)
s.render.filepath='//renders/frame-'
B.context.view_layer.objects.active=rig
for area in B.context.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.shading.type='SOLID';a.shading.color_type='MATERIAL';a.shading.light='FLAT'
  a.overlay.show_overlays=False
  a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=14
 if area.type=='PROPERTIES':area.spaces.active.context='OBJECT'
B.data.texts.new('START HERE').write("""大千录  /  白衣女修  /  人族模板 01
Space  播放总览。第 105 帧切换至持剑镜头，无拔剑过渡。
选中 Human，在物体属性的自定义属性下切换 Costume。0 白袍，1 青衣。
动作编辑器可选择 01 Idle、02 Walk、03 Advance 和 04–07 单手剑四式。
每段从 1 帧开始。循环时跳过与首帧重合的末帧。Advance 保留向 -Y 的根位移。
从视口右上角开启叠加层查看骨架。F12 渲染描线。
""")
B.ops.wm.save_as_mainfile(filepath=str(D/'Daqianlu-Human.blend'),compress=True)

