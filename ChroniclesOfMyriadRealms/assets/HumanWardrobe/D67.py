"""D67 crowd master, rebuilt in Blender 5.3 from the project's D65 and D59 styling tools.
No auto-execution is required. Launch with --background --factory-startup --disable-autoexec.
"""
from pathlib import Path
from math import sin,cos,pi,exp
from tempfile import TemporaryDirectory
import sys,hashlib
import bpy as b
import numpy as np

D=Path(__file__).resolve().parent
SOURCE=D/'Human-D65.blend'
OUTPUT=D/'Human-D67.blend'
sys.dont_write_bytecode=True
sys.path.insert(0,str(D))
from appearance.hair import Hair,STYLES,satin,curve,clip,blend,sweep_aside,clearance
from appearance.geometry import driver
PAL=dict(hair='473538',coal='392932',dark='2d232c',glow='916957',shine='c3976c',
         chestnut='5b4142',braid='785349',jade='388e76',cream='fff9ed',mint='abd7bf',
         wine='8e2324',red='d84331',gold='e2ae51',light='ffdf8c',aqua='338584',deep='245262')
def rgb(x):return tuple((int(x[i:i+2],16)/255)**2.2 for i in (0,2,4))
def ease(t):
    t=clip(t)
    return t*t*(3-2*t)

class Locks(Hair):
    def mark(self,kind,begin):
        if len(self.p)>begin:self.sections.append((kind,begin,len(self.p)))
    def lift(self,level):
        for i,(x,y,z) in enumerate(self.p[:self.cap_end]):
            h=level*ease((-y-.108)/.218)*clip((3.58-z)/.268)
            self.p[i]=(x,y+h*.19,z+h)

    def cut(self,kind,one=False):
        spans=[(a,b) for name,a,b in self.sections if name==kind]
        if one:spans=spans[-1:]
        keep=[not any(a<=i<b for a,b in spans) for i in range(len(self.p))]
        remap={i:n for n,i in enumerate(i for i,on in enumerate(keep) if on)}
        self.faces=[tuple(remap[i] for i in f) for f in self.faces if keep[f[0]]]
        for field in ('p','colors','bones'):
            setattr(self,field,[x for x,y in zip(getattr(self,field),keep) if y])
        self.sections=[]

    def wisp(self,side,z=3.08,front=.02,flat=.62):
        self.strand([(.028,-.338,3.516),(.114,-.448-front,3.393),(.144,-.447-front,3.267),
                     (.211,-.399,z+.075),(.295,-.347,z)],
                    [.042,.077,.062,.034,.002],t=side,flat=flat,mark=True)
        self.strand([(.079,-.484-front,3.458),(.115,-.502-front,3.386),
                     (.144,-.491-front,3.318)],[.001,.010,.001],'glow',side)
    def curl(self,t):
        self.strand([(.25,-.284,3.46),(.268,-.385,3.322),(.302,-.361,3.161),
                     (.256,-.363,3.046),(.275,-.332,2.974)],
                    [.021,.034,.026,.015,.001],'chestnut',t,flat=.68,mark=True)

    def gem(self,x,y,z,w=.041,col='jade'):
        self.ball((x,y,z),(w,w*.76,w*1.19),'gold',n=11)
        self.ball((x,y-w*.42,z),(w*.78,w*.54,w*.94),col,n=12)
        self.ball((x-w*.27,y-w*.91,z+w*.27),(w*.19,w*.11,w*.18),'cream',n=8)

    def forehead(self):
        n=self.style
        if n==2:
            self.cut('Fringe',one=True)
            self.lift(.058)
            for t in (-1,1):
                self.strand([(.014,-.345,3.546),(.092,-.424,3.469),(.206,-.426,3.366),
                        (.286,-.367,3.209),(.333,-.304,3.026)],
                        [.029,.079,.065,.037,.001],t=t,mark=True)
        if n==4:
            self.cut('Fringe',one=True)
            self.lift(.038)
            self.wisp(1,3.145)
            self.curl(-1)
        if n in (5,12,19):
            self.cut('Fringe',one=True)
            self.lift(.036 if n!=19 else .062)
            if n==5:
                self.wisp(-1,3.025)
                self.curl(-1)
                self.strand([(-.074,-.354,3.513),(-.111,-.472,3.35),
                    (-.073,-.453,3.242),(-.103,-.447,3.106)],
                    [.015,.039,.028,.001],mark=True)
            if n==12:
                self.curl(1)
                self.wisp(-1,3.134)
                self.gem(0,-.483,3.352,.036)
            if n==19:
                self.strand([(-.21,-.247,3.541),(-.196,-.433,3.438),(-.124,-.486,3.326),
                    (.035,-.473,3.206),(.164,-.424,3.140)],
                    [.061,.091,.103,.061,.002],flat=.68,mark=True)
                self.curl(1)
        if n in (8,13,16):
            self.cut('Fringe')
            self.lift(.047 if n==13 else .092)
            if n==8:
                for t in [-1,1]:
                    self.strand([(.10,-.34,3.53),(.228,-.353,3.42),(.324,-.317,3.27),
                                 (.368,-.248,3.105)],[.011,.047,.044,.002],t=t,mark=True)
            if n==16:
                self.wisp(1,3.097)
                self.curl(-1)
        if n in (9,10,15):
            self.cut('Fringe',one=True)
            self.lift(.040)
            if n==15:
                for t in (-1,1):self.curl(t)
            else:
                for j in range(-2,3):
                    x=j*.094
                    end=(3.138 if n==10 else 3.116)+.039*cos(2.52*j+1)
                    self.strand([(x*.48,-.307,3.536),(x*.74,-.440+.51*x*x,3.396),
                                 (x,-.456+.68*x*x,3.254),(x+.026*sin(j+2),-.438+.79*x*x,end)],
                                 [.022,.071,.050,.002],flat=.61,mark=j%2==0)
        if n==14:
            self.cut('Fringe')
            self.lift(.066)
            self.strand([(.263,-.201,3.548),(.187,-.377,3.488),(.011,-.456,3.377),
                         (-.157,-.426,3.286),(-.273,-.362,3.137),(-.316,-.321,3.071)],
                         [.033,.097,.112,.088,.024,.002],flat=.70,mark=True)
            self.curl(1)
        if n in (11,20):
            # Raise the inner locks, with a different parting than the long rear falls.
            self.cut('Fringe',one=True)
            self.lift(.024)
            for t in (-1,1):
                if n==20:self.wisp(t,3.124-.029*t)
                else:self.curl(t)
            if n==11:
                self.strand([(.02,-.367,3.454),(.017,-.469,3.334),(-.008,-.473,3.247),
                     (.065,-.429,3.172)],[.033,.066,.040,.002],mark=True)
    def twin(self):
        for t in (-1,1):
            self.band(t*.387,.133,3.43,.112,.067)
            for j in (-1,0,1):
                x=.564+.085*j
                q=2.374+.134*j+.040*t
                self.strand([(.363,.119,3.428),(.514+.04*j,.121+.04*j,3.473+.041*j),
                  (x,.186,3.313),(x+.057,.163+.05*j,3.071),
                  (x+.069,.203,2.81),(x+.035+.029*j,.27,q+.149),(x+.009+.041*j,.321,q)],
                  [.057,.075,.090,.075,.063,.036,.002],t=t,mark=True,follow=True)
            self.strand([(.472,.061,3.488),(.543,.078,3.468),(.615,.084,3.337)],
                      [.003,.016,.002],'glow',t)
            self.gem(.395*t,.015,3.448,.038)
            self.strand([(.398,.116,3.429),(.449,.073,3.329),(.477,.021,3.22),
                         (.449,.02,3.069)],[.028,.034,.023,.002],"wine",t,flat=.35)
    def plume_up(self):
        self.band(0,.145,3.680,.103,.067)
        self.blossom(.009,.033,3.688,.055)
        for j in (-2,-1,0,1,2):
            x=j*.052
            self.strand([(x*.30,.148,3.638),(x*.62,.134,3.794),
                         (x*1.27+.016,.184,3.947-.031*abs(j)),
                         (x*1.80+.084,.27,4.098-.041*abs(j)),
                         (x*2.26+.148,.418,4.077-.062*j-.042*abs(j))],
                         [.027,.049,.051,.031,.002],mark=True)
            self.strand([(x*.86,.087,3.845),(x*1.16+.015,.132,3.936-.03*abs(j)),
                         (x*1.50+.037,.169,3.982-.034*abs(j))],[.001,.009,.001],'glow')
    def ornaments(self):
        n=self.style
        if n==4:
            self.blossom(.147,-.036,3.729,.092)
            self.gem(-.212,-.016,3.675,.037)
            self.tube([(.210,-.051,3.733),(.303,-.084,3.719),(.315,-.092,3.583)],.007,'gold',n=6)
            self.ball((.315,-.092,3.572),(.019,.019,.047),'jade',n=10)
        if n==5:
            self.pin(.038,.477,2.881,.204)
            self.blossom(-.341,-.424,3.238,.065)
        if n==8:
            p=[(.48*sin(k*pi/36),.023-.476*cos(k*pi/36),3.387-.085*sin(k*pi/36)**2)
               for k in range(-36,37)]
            self.tube(p,.035,'deep',flat=.61)
            self.tube([(x,y,z+.028) for x,y,z in p],.008,'aqua')
            self.gem(0,-.466,3.393,.038)
        if n==11:
            for t in [-1,1]:self.blossom(.384*t,.193,2.835,.060)
        if n==13:
            self.cut('Hairpin')
        if n==14:
            self.gem(.332,-.357,3.309,.045)
            self.blossom(.295,-.395,3.352,.048)
        if n==15:
            for t in [-1,1]:
                self.ball((.512*t,-.063,3.331),(.044,.033,.050),'jade',n=10)
                self.tube([(.52*t,-.088,3.323),(.526*t,-.096,3.211)],.005,'gold',n=6)
                self.ball((.526*t,-.096,3.20),(.015,.014,.035),'cream',n=8)
        if n==16:
            self.gem(-.157,-.024,3.70,.049)
            self.tube([(-.157,-.032,3.70),(-.279,-.049,3.709),(-.278,-.065,3.530)],.006,'gold')
            self.ball((-.278,-.065,3.51),(.022,.018,.047),'jade',n=8)
        if n==18:
            for i in range(self.style_start,len(self.p)):
                x,y,z=self.p[i]
                u=ease((z-3.62)/.35)
                self.p[i]=(x+.047*u,y,z+.124*u)
            self.blossom(-.163,-.081,3.697,.046)
            self.blossom(-.097,-.089,3.735,.033)
        if n==19:
            for k in [-1,0,1]:
                p=[(-.391+.068*u,-.354-.117*u,3.35+.037*k-.115*u)
                    for u in (0,.25,.5,.75,1.)]
                self.tube(p,.014 if not k else .008,'wine' if not k else 'gold')
            self.gem(-.367,-.425,3.297,.042)
        if n==20:
            for t in (-1,1):
                self.gem(.409*t,-.055,2.888,.037,'wine')
    def follow_locks(self):
        n=self.style
        for i,(x,y,z) in enumerate(self.p):
            if i<self.cap_end:continue
            if i<self.style_start:
                if z<3.06 and abs(x)>.265:
                    w=.104*ease((3.06-z)/.34)
                    self.bones[i]={'head':1-w,'hair':w}
                continue
            if n==9:
                w=.21*ease((z-3.741)/.30)
                self.bones[i]={'head':1-w,'hair':w}
            elif n==17 and y<-.090 and z<2.96:
                d=ease((2.96-z)/.55)
                self.bones[i]={'head':1-.74*d,'neck':.64*d,'hair_L':.10*d}
            elif n in (2,3,5,8,12,19) and y>.095 and z<3.08:
                section='C' if n in (8,12,19) or abs(x)<.103 else ('L' if x>0 else 'R')
                if z>2.9:self.bones[i]=blend((3.18-z)/.28,'head','hair')
                elif z>2.54:self.bones[i]=blend((2.90-z)/.36,'hair','hair_'+section)
                else:self.bones[i]=blend((2.54-z)/.44,'hair_'+section,'hairTip_'+section)
    def build(self):
        self.base()
        self.forehead()
        self.style_start=len(self.p)
        if self.style==9:self.plume_up()
        elif self.style==10:self.twin()
        else:self.style_parts()
        self.ornaments()
        self.follow_locks()
        n=self.style
        for i,(x,y,z) in enumerate(self.p):
            if i<self.style_start or n in (9,10,13,14,15,16,17,18):continue
            if n in (6,20):
                # Lay the woven and swept sections just over the crossed collar.
                y-=(.068 if n==20 else .044)*ease((2.95-z)/.38)
            if y>.20 and z<2.83:
                # Give the fall dim narrow streaks between the main bundles.
                streaks=(1.14+.31*sin(52*x+4*z+1.8*sin(8*y))+.21*cos(24*y-5*z))
                if not isinstance(self.colors[i],str):
                    self.colors[i]=tuple(max(.012,c*streaks) for c in self.colors[i])
            self.p[i]=(x,y,z)
        return self

def project(mesh):
    uv=mesh.uv_layers.new(name='Fibre')
    for loop in mesh.loops:
        x,y,z=mesh.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=(x-.75*y,1.-(z+.15*x-.20*y))

def assemble():
    assert b.app.background
    digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    b.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
    rig=b.data.objects['Human']
    rig['D67Source']=digest
    for k,v in dict(Hair=1,Fringe=0,Hairpin=0,Face=0,D65Face=1,D61Look=1).items():rig[k]=v
    rig.update_tag()
    b.context.scene.frame_set(0)
    b.context.view_layer.update()
    entries={o.get('HairID'):o for o in b.data.objects if o.get('HairID')}
    ctx=dict(rig=rig,appearance_collection=entries[2].users_collection[0],appearance_material=entries[2].data.materials[0],
             rgb=rgb,pal=PAL,parts={})
    for n in range(2,21):
        if n==7:continue
        old=entries[n]
        name=old.name
        old.name='D59 archive '+name
        tint=old.modifiers.get('衣冠 · 色泽').node_group
        style=Locks(n).build()
        ob=style.finish(ctx,name,'Hair')
        ob['HairID']=n
        project(ob.data)
        sweep_aside(ob,n,rig)
        if n in (10,15,17):clearance(ctx,ob,n,style.style_start)
        if n in (11,19):clearance(ctx,ob,n,style.style_start,quiver=True)
        if n==10:clearance(ctx,ob,n,style.style_start,run=True)
        if n==19:
            clearance(ctx,ob,n,style.style_start,braid=True)
            clearance(ctx,ob,n,len(style.p))
        change=ob.modifiers.new('衣冠 · 色泽','NODES')
        change.node_group=tint
        for fld in ['show_render','show_viewport']:
            driver(change,fld,rig,'h!=0',dict(h='HairTint'))
        for fld in ['hide_render','hide_viewport']:
            driver(ob,fld,rig,f'(8 if h>0 and hat else h)!={n}',dict(h='Hair',hat='Hat'))
        b.data.objects.remove(old,do_unlink=True)
    # In the dedicated modular wardrobe, combs and pins form one weighted
    # silhouette per style. The separate optional D59 hair details stay in D65.
    for ob in list(b.data.objects):
        if ob.get('HairDetail'):b.data.objects.remove(ob,do_unlink=True)
    rig.update_tag()
    b.context.scene.frame_set(0)
    b.context.view_layer.update()
    assert len(rig.data.bones)==74
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==digest
    with TemporaryDirectory(prefix='.d67-',dir=D) as tmp:
        target=Path(tmp)/OUTPUT.name
        b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True,relative_remap=False)
        target.replace(OUTPUT)
    print('D67 master',hashlib.sha256(OUTPUT.read_bytes()).hexdigest())

if __name__=='__main__':assemble()
