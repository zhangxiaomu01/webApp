"""R9 bases H01 and H07 plus 22 independent silhouettes. Geometry, not textures."""
from math import pi,sin,cos,exp,sqrt
from mathutils import Vector
import numpy as np
import bpy
from appearance.geometry import Surface,clip,catalog,driver,key,points

STYLES=("无发 玉簪披发 中分直披 侧分披肩 半束高髻 低束散发 云鬓侧披 高马尾 低马尾 短束冲天 "
        "双高束 双低束 节束长尾 道髻 低盘髻 双环髻 飞天髻 偏云髻 螺髻 单长辫 双垂辫 贴头编束 短碎发 齐颌短发 短卷蓬发").split()

ADAPTED=(4,9,13,14,15,16,18)
FRINGES=['原额发','露额','斜绺']
PINS=['原簪饰','无簪','换玉饰']

def blend(t,a,b):
    t=clip(t)
    return {a:1-t,b:t}
def curve(path,radii,n=3):
    """Interpolating spline through the control cage, including strand thickness."""
    q=[Vector((*v,r)) for v,r in zip(path,radii)]
    result=[]
    for i in range(len(q)-1):
        a,b,c,d=q[max(0,i-1)],q[i],q[i+1],q[min(len(q)-1,i+2)]
        for j in range(n):
            t=j/n
            result.append((2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)*.5)
    result.append(q[-1])
    return [tuple(v.xyz) for v in result],[max(.001,v.w) for v in result]

def satin(x,y,z):
    # Broken highlights keep curved strands legible when the head turns.
    a=sin(11*x+8*y+1.1*z)
    h=.78+.22*a+.23*cos(23*x-4*z)
    h+=1.08*exp(-((z-3.446+.034*a)/.093)**2)
    h+=.84*exp(-((z-3.86+.042*y)/.056)**2)
    return (.062*h,.034*h,.041*h)

class Hair(Surface):
    def __init__(self,style):
        super().__init__()
        self.style=style
        self.sections=[]
    def mark(self,key,first):
        if self.style in ADAPTED and len(self.p)>first:
            self.sections.append((key,first,len(self.p)))
    def strand(self,p,w,col=satin,t=1,flat=.70,steps=3,follow=False,mark=False):
        path,rr=curve([(t*x,y,z) for x,y,z in p],w,steps)
        start=len(self.p)
        self.tube(path,rr,col,flat=flat,n=10)
        if follow:
            tag='_' + ('L' if t>0 else 'R' if t<0 else 'C')
            for i in range(start,len(self.p)):
                x,y,z=self.p[i]
                if z>2.90:blend_map=blend((3.21-z)/.31,'head','hair')
                elif z>2.54:blend_map=blend((2.90-z)/.36,'hair','hair'+tag)
                else:blend_map=blend((2.54-z)/.44,'hair'+tag,'hairTip'+tag)
                self.bones[i]=blend_map
        if mark:
            self.strand([(x+.008,y+(.61*r if y>0 else -.62*r),z) for (x,y,z),r in zip(p,w)],
                        [max(.001,.084*r) for r in w],"braid",t,.61,steps,follow)
    def base(self):
        n=self.style
        high=n in (9,13,14,16,18,21)
        bob=n in (3,22,23,24)
        # Follow the head over the temples. Keep the brow and earlobes clear.
        def cap(a,u,lift=0):
            f=max(0,cos(a))
            stop=2.32-(1.21 if high else 1.055)*f**3
            if n==22:
                stop-=.765*exp(-((cos(a)-.179)/.332)**2)
            elif n not in (23,24):
                stop-=.622*exp(-((cos(a)-.116)/.242)**2)
            stop+=.027*sin(9*a)+.014*cos(13*a)
            v=stop*(1-u)+.003
            swirl=.13*sin(u*pi)*(1 if n%2 else -1)
            r=(.466 if high else .488 if bob else .48)+lift+.009*cos(11*a+2*u)
            return (r*sin(a+swirl)*sin(v),.023-(r+.015)*cos(a+swirl)*sin(v),3.115+(.537+lift)*cos(v))
        rows=[[cap(a*pi/48,j/17) for a in range(96)] for j in range(18)]
        # Tuck the lower cap rim behind the ear root. Leaving the cap as an
        # open shell makes the ear tip look like a fleck on profile views.
        rows.insert(0,[(x*.795,y*.795,z+.008) for x,y,z in rows[0]])
        self.grid(rows,satin,wrap=True)
        for k in range(21):
            a=k*2*pi/21
            self.tube([cap(a,.045+j*.082,.002) for j in range(12)],
                      [.001,.005,.010,.009,.012,.013,.012,.010,.013,.009,.005,.001],
                      ('coal','braid','chestnut','coal','hair')[k%5],flat=.75,n=6)
        self.cap_end=len(self.p)
        for t in [-1,1]:
            if n in (6,17) and t<0:continue
            deep=.10 if n in (2,4,6,17,23) else 0
            self.strand([(.236,-.247,3.57),(.377,-.22,3.36),(.391,-.204,3.103),
                         (.389,-.185,2.906),(.348,-.213,2.777-deep)],
                        [.062,.136,.086,.045,.002],t=t,flat=.62,mark=True)
            self.strand([(.323,-.30,3.32),(.376,-.311,3.157),(.357,-.286,2.911),
                         (.40,-.25,2.786-deep),(.433,-.271,2.73-deep)],
                        [.022,.019,.015,.009,.001],"chestnut",t)
            self.strand([(.319,-.29,3.366),(.363,-.33,3.314),(.38,-.327,3.26)],
                        [.001,.012,.001],"glow",t)
            if n in (3,6,17) and t<0:continue
            off=.09 if high else 0
            first=len(self.p)
            self.strand([(.00,-.28,3.569),(.140,-.391,3.47),(.252,-.399,3.345+off),
                        (.366,-.30,3.193+off),(.43,-.202,3.052+off)],
                        [.060,.129,.114,.066,.002],t=t,flat=.70,mark=True)
            self.strand([(.075,-.459,3.506),(.17,-.480,3.432),(.208,-.464,3.400)],
                        [.002,.018,.001],"glow",t)
            self.mark('Fringe',first)
        first=len(self.p)
        if n in (3,6,17):
            self.strand([(-.223,-.312,3.54),(-.19,-.434,3.422),(-.060,-.468,3.331),
                         (.20,-.431,3.23),(.36,-.34,3.103),(.417,-.274,3.041)],
                        [.071,.12,.131,.096,.058,.002],mark=True)
            self.strand([(-.14,-.517,3.465),(-.04,-.54,3.416),(.037,-.521,3.374)],
                        [.001,.013,.001],"glow")
        if n in (2,4,5,8,10,11,12,15,19,20):
            for t in (-1,1):
                side=.12 if n in (4,10,19,20) else .17
                if n in (4,10,19,20):
                    # Underlap the parted fringe beyond the outer brow. The
                    # filaments above it can separate with the elevated gaze.
                    self.strand([(.090,-.383,3.403),(.132,-.405,3.283),(.185,-.373,3.184),
                                 (.241,-.340,3.107),(.309,-.302,3.048)],
                                [.028,.092,.084,.052,.003],t=t,flat=.52)
                self.strand([(.009,-.363,3.49),(.046,-.456,3.364),(.104,-.45,3.227),
                             (side,-.415,3.142),(.238,-.362,3.061)],
                            [.044,.084,.066,.031,.001],t=t,mark=True)
        if n in (9,10,15,22,23,24):
            for i in range(-3,4):
                x=i*.075
                z=3.117+.038*cos(i*2.34)
                self.strand([(x*.56,-.348,3.533),(x*.83,-.444+.46*x*x,3.353),
                            (x,-.454+.54*x*x,3.204),(x+.065*sin(i+1.36),-.425+.63*x*x,z)],
                            [.021,.082,.047,.002],flat=.53,mark=i%2==0)

        self.mark('Fringe',first)

    def band(self,x,y,z,w=.097,h=.046,col="wine"):
        self.ball((x,y,z),(w,w*.99,h),col,n=20)
        for q in (-.59,.59):
            self.ball((x,y,z+q*h),(w*.91,w*.90,h*.30),'gold',n=20)
    def bun(self,x,y,z,w=.20):
        self.ball((x,y,z),(w,w*.92,w*.95),satin,n=24)
        for i in range(4):
            pts=[]
            for j in range(25):
                a=2*pi*j/24
                f=i*.525-.72
                pts.append((x+w*cos(f)*sin(a),y-w*.93*cos(f)*cos(a),z+w*.93*sin(f)+.041*sin(a)))
            self.tube(pts,w*.101,'coal' if i%2 else 'chestnut',flat=.62)
        self.band(x,y,z-w*.70,w*.91,w*.23)
    def pin(self,x,y,z,w=.255):
        self.tube([(x-w,y,z-.017),(x+w,y,z+.02)],.014,"gold")
        self.ball((x+w,y,z+.021),(.044,.038,.044),"jade")
        self.ball((x-w,y,z-.017),(.022,.022,.022),"gold")
    def blossom(self,x,y,z,r=.064):
        for i in range(5):
            a=2*pi*i/5
            self.ball((x+r*.56*sin(a),y,z+r*.56*cos(a)),(r*.345,r*.271,r*.52),'cream',turn=a,n=9)
        self.ball((x,y-.31*r,z),(r*.39,r*.37,r*.39),'gold',n=11)
        self.ball((x,y-.54*r,z),(r*.29,r*.27,r*.29),'jade',n=10)
    def silk_loop(self,t):
        # Three winding bundles with small wisps and a fine broken rim of light.
        high=self.style==16
        for i,color in enumerate([satin,'chestnut','hair']):
            pts=[];radii=[];glint=[]
            for j in range(41):
                a=j*pi/20;w=sin(a*.5)
                spine=.024+.037*sin(a) if high else .293+.225*w
                angle=2.1*a+2*pi*i/3
                x=t*(spine+.114*sin(a)*(1+.15*cos(a))+.026*cos(angle))
                y=.076+.195*w*w+.032*sin(a)+.029*sin(angle)
                z=(3.565 if high else 3.224)+(.559 if high else .474)*w*w+.010*cos(angle)
                width=.032+.022*w+.006*sin(a*2.8+i)
                pts.append((x,y,z));radii.append(width)
                glint.append((x,y-width*.84,z+.012))
            self.tube(pts,radii,color,flat=.92,n=9)
            self.tube(glint,[.002+.003*(1+sin(j*.56)) for j in range(41)],'braid',flat=.65,n=6)
            for side in [1,-1]:
                for start in [5,21]:
                    p=[(x,y+side*r,z+.01) for (x,y,z),r in zip(pts[start:start+8],radii[start:start+8])]
                    self.tube(p,[.001,.003,.005,.007,.006,.005,.003,.001],"glow",flat=.55,n=5)
        if high:
            self.band(0,.109,3.668,.133,.043)
            first=len(self.p)
            self.pin(0,.084,3.705,.307)
            self.blossom(.007,-.05,3.694,.075)
            self.mark('Hairpin',first)
        else:
            first=len(self.p)
            self.ball((t*.419,.014,3.382),(.113,.111,.096),'wine')
            self.blossom(t*.473,-.091,3.397,.086)
            self.tube([(t*.5,-.069,3.356),(t*.53,-.045,3.273),(t*.534,-.04,3.204)],.005,'gold')
            self.ball((t*.534,-.04,3.203),(.022,.019,.036),'jade',n=10)
            self.mark('Hairpin',first)
    def plume(self,x,y,z,end,w=.126,t=1):
        self.strand([(x,y,z),(x+.051,y+.13,z-.07),(x+.071,y+.174,z-.27),
                     (x+.076,y+.166,(z+end)*.50-.1),(x+.077,y+.219,end+.111),(x+.019,y+.268,end)],
                    [w*.51,w*.84,w*1.06,w,w*.51,.002],t=t,follow=True,mark=True)
    def fan(self,source,width,end,count,diverge=.11):
        x,y,z=source
        for i in range(count):
            f=i/(count-1)*2-1
            t=1 if f>=0 else -1
            a=abs(f);finish=end+.105*cos(i*2.25)
            xw=a*width
            self.strand([(x+xw*.54,y,z),(x+xw*.89,.419,3.049),(x+xw,.464,2.704),
                         (x+xw+diverge*a,.475+.048*cos(f*pi),2.401),
                         (x+xw+diverge*a,.464,finish+.097),
                         (x+xw+.026+diverge*a,.50,finish)],
                        [.072,.132,.129,.125,.084,.002],t=t,follow=True,mark=True)
    def braid(self,path,t=1,width=.105,count=8):
        curvepts,w=curve(path,[width]*len(path),count)
        pts=[Vector(p) for p in curvepts]
        for i in range(3):
            rope=[];rr=[]
            for j,p in enumerate(pts):
                u=j/(len(pts)-1)
                a=pi*count*u+2*pi*i/3
                w=width*(1-.45*u)
                rope.append((p.x+w*.598*sin(a),p.y+w*.367*cos(2*a),p.z))
                rr.append(w*.506)
            self.strand(rope,rr,[satin,'chestnut','coal'][i],t,.96,1,True)
        x,y,z=pts[-1]
        self.band(t*x,y,z,width*.67,width*.38)
        self.strand([(x,y,z),(x,y,z-.078),(x-.038,y-.017,z-.173)],[.017,.065,.003],t=t,follow=True)


    def style_parts(self):
        n=self.style
        base_length=len(self.p)
        self.style_start=base_length
        if n==2:
            for i in range(-3,4):
                a=i*.107; y=.530-.119*(i/3)**2
                self.strand([(a*.69,.29,3.43),(a,.356,3.113),(a,y-.055,2.75),
                        (a*1.05,y,2.23),(a*1.08,y-.021,1.84),(a*1.13,y-.01,1.72+.028*cos(i*2))],
                        [.089,.121,.123,.116,.102,.021],t=1,follow=True,mark=True)
        elif n==3:
            for i in range(-4,5):
                x=i*.105;y=.454-.299*(i/4)**2
                tip=2.25+.008*i+.064*sin(2.81*i+1.73)+.135*(i/4)**2
                side=.251*clip((-i+2)/6)
                self.strand([(x*.60,.28,3.50),(x,y-.068,3.157),(x*.99,y,2.82),
                    (x*1.04+side*.25,y+.119,2.692),(x*.95+side*.77,y+.213,tip+.144),
                    (x*.91+side+.034*sin(i*2.58),y+.211,tip)],
                    [.044,.098,.105,.097,.063,.003],follow=True,mark=True)
        elif n==4:
            self.bun(0,.16,3.692,.237)
            first=len(self.p)
            self.pin(0,.176,3.704,.34)
            self.mark('Hairpin',first)
            for t in (-1,1):
                for j in range(3):
                    x=.08+.105*j
                    self.strand([(x*.23,.34,3.64),(x*.86,.407,3.19),(x+.04,.43,2.874),
                        (x+.079,.47,2.45),(x+.175,.508,2.056),(x+.223,.523,1.846+.107*j)],
                        [.072,.136,.132,.123,.093,.002],t=t,follow=True,mark=True)
        elif n==5:
            self.band(0,.435,2.87,.158,.086)
            for j in range(-3,4):
                x=.11*j
                self.strand([(x*.18,.459,2.867),(x*.51,.50,2.64),(x*.78,.549,2.42),
                      (x,.522,1.942),(x*1.09,.551,1.703+.112*cos(j*1.57))],
                      [.043,.090,.11,.093,.006],follow=True,mark=True)
        elif n==6:
            self.bun(.321,.148,3.489,.178);self.pin(.321,.115,3.489,.186)
            for j in range(3):
                x=.043*j
                self.strand([(.343,.163,3.398),(.432+x,.128,3.072),(.432+x,-.113,2.812),
                         (.354+x,-.267,2.614),(.264+x,-.309,2.437),(.211+x,-.322,2.263+.073*j)],
                            [.041,.102,.097,.086,.073,.002],t=1,mark=True)
        elif n==8:
            self.band(0,.44,2.932,.117,.077)
            self.plume(.00,.412,2.918,1.38,.147)
        elif n==9:
            self.band(0,.143,3.674,.118,.061)
            for i in range(-2,3):
                self.strand([(i*.014,.155,3.627),(i*.029,.175,3.771),
                             (i*.038+.04,.265,3.886),(i*.052+.067,.37,3.978-.012*i*i),
                             (i*.058+.13,.495,4.024-.064*i-.016*i*i)],
                             [.043,.061,.081,.047,.002],mark=True)
            first=len(self.p)
            self.blossom(-.016,.009,3.682,.063)
            self.mark('Hairpin',first)
            self.strand([(-.02,.105,3.726),(-.09,.16,3.812),(-.13,.287,3.874),
                        (-.205,.39,3.81)],[.016,.033,.027,.002],"coal")
        elif n==10:
            for t in (-1,1):
                self.band(.364*t,.134,3.481,.113,.055)
                self.strand([(.334,.143,3.434),(.535,.170,3.535),(.636,.199,3.311),
                (.696,.234,2.989),(.681,.293,2.745),(.589,.454,2.68)],
                    [.075,.125,.142,.112,.06,.002],t=t,follow=True,mark=True)
        elif n==11:
            for t in (-1,1):
                self.band(.349*t,.296,2.819,.102,.069)
                self.plume(.339,.257,2.82,1.738,.109,t)
        elif n==12:
            self.bun(0,.265,3.622,.174)
            for i in range(3):
                z=3.499-.545*i
                y=.544+.047*i
                self.strand([(0,.31 if i==0 else y-.035,z+.052),(.018,y,z-.096),
                         (.034,y+.041,z-.278),(.021,y+.031,z-.464),(0,y+.031,z-.568)],
                         [.054,.130,.161-.016*i,.085,.036],follow=True,mark=True)
                self.band(0,y+.028,z-.530,.072,.048)
            self.strand([(0,.653,1.905),(.006,.697,1.760),(-.066,.745,1.601)],
                        [.023,.099,.004],follow=True)
        elif n==13:
            self.bun(0,.085,3.751,.223)
            first=len(self.p)
            self.pin(0,.049,3.751,.322)
            self.ball((0,-.137,3.736),(.047,.019,.060),'jade')
            self.mark('Hairpin',first)
        elif n==14:
            self.bun(0,.406,2.968,.252)
            first=len(self.p)
            self.pin(0,.466,2.982,.324)
            for i in range(4):
                self.ball((.092*cos(i*pi/2),.652,2.966+.092*sin(i*pi/2)),(.066,.047,.066),'cream')
            self.ball((0,.699,2.972),(.042,.017,.042),"gold")
            self.mark('Hairpin',first)
        elif n in (15,16):
            for t in ([-1,1] if n==15 else [1]):self.silk_loop(t)
        elif n==17:
            self.bun(-.347,.16,3.319,.23)
            self.pin(-.363,.063,3.316,.239)
            self.strand([(.373,-.123,3.172),(.414,-.206,2.916),(.425,-.227,2.596),(.35,-.266,2.406)],
                       [.061,.081,.046,.003],mark=True)
        elif n==18:
            self.ball((0,.126,3.726),(.173,.16,.209),satin,n=22)
            self.band(0,.128,3.632,.19,.043)
            for f in [0,1]:
                p=[];rr=[]
                for i in range(85):
                    u=i/84;a=5.8*pi*u+.66*f
                    r=.176*(1-u**1.48)
                    p.append((r*sin(a)+.069*u,.109-r*cos(a),3.586+.391*u+.027*f))
                    rr.append((.091 if not f else .036)*(1-.42*u))
                self.tube(p,rr,satin if not f else "chestnut",flat=.92,n=11)
                for j in [13,36,66]:
                    self.tube([(x,y-r,z+.012) for (x,y,z),r in zip(p[j:j+6],rr[j:j+6])],
                              [.001,.004,.009,.009,.005,.001],"glow")
            first=len(self.p)
            self.pin(.012,.068,3.706,.281)
            self.blossom(-.108,-.104,3.713,.062)
            self.mark('Hairpin',first)
        elif n==19:
            for i in (-1,0,1):
                self.strand([(.086*i,.384,3.303),(.075*i,.50,3.213),
                             (.079*i,.537,3.142),(.065*i,.525,3.062)],
                            [.041,.060,.073,.046],mark=True)
            self.band(0,.511,3.072,.166,.052)
            self.braid([(0,.501,3.067),(0,.501,2.728),(-.017,.519,2.292),
                        (.031,.541,1.864),(.039,.581,1.596)],width=.15,count=11)
        elif n==20:
            for t in (-1,1):
                self.band(.408*t,.048,2.884,.091,.043)
                self.braid([(.391,.103,2.935),(.419,-.164,2.764),(.327,-.293,2.601),
                           (.269,-.321,2.472),(.235,-.337,2.335)],t,.087,7)
        elif n==21:
            for t in (-1,1):
                self.braid([(.411,-.249,3.217),(.48,.02,3.158),(.343,.361,3.106),(.06,.49,3.003)],t,.068,9)
            self.band(0,.498,2.987,.111,.054)
            self.plume(.00,.423,2.979,2.392,.091)
        elif n==22:
            for i in range(21):
                a=(.31+i*.069)*pi
                trim=.204*exp(-((cos(a+.205)-.166)/.325)**2)
                self.strand([(.39*sin(a),-.36*cos(a),3.373),
                        (.454*sin(a),-.463*cos(a),3.127+.28*trim),
                        (.494*sin(a+.153),-.522*cos(a+.153),2.97+.64*trim),
                        (.486*sin(a+.246),-.525*cos(a+.246),2.872+.079*cos(i*2.4)+trim)],
                    [.035,.102,.053,.003],mark=i%2==0)
        elif n==23:
            # Wrapped bob. A continuous arc under the fine locks keeps an
            # even hem at the chin while preserving the turned-in ends.
            def bob(a,u,off=0):
                alpha=a+.105*sin(2*a+.45)*u+.041*sin(5*a)*u*u
                z=3.48- (.824+.076*cos(a)+.018*sin(6*a))*u
                r=.356+.198*(1-(1-u)**4)-.086*u**7
                r+=.012*cos(15*alpha+2.1*u)+.005*sin(39*alpha)-.016*sin(a)**2
                return ((r+off)*sin(alpha),.025-(r+off)*cos(alpha),z)
            arc=np.linspace(.327*pi,1.673*pi,96)
            rows=[]
            for u in np.linspace(0,1,23):
                rows.append([bob(arc[0],u,-.125)]+[bob(a,u) for a in arc]+[bob(arc[-1],u,-.125)])
            rows.append([bob(arc[0],1,-.125)]+[bob(a,1,-.12) for a in arc]+[bob(arc[-1],1,-.125)])
            self.grid(rows,satin,reverse=True)
            for i in range(13):
                a=arc[2+i*7]
                pts=[bob(a,u,.001) for u in np.linspace(.087,.97+.05*sin(i*1.82),15)]
                self.tube(pts,[.001+.011*sin(pi*j/14) for j in range(15)],'coal' if i%3 else 'braid',flat=.75)
                if i%3==0:
                    glint=[bob(a,u,.009) for u in np.linspace(.226+.041*sin(i),.36+.052*cos(i),6)]
                    self.tube(glint,[.001,.004,.005,.006,.003,.001],'braid',flat=.72)
        elif n==24:
            for i in range(20):
                a=(.294+i*.074)*pi
                f=1.81*i
                pts=[];ww=[];light=[]
                for j in range(32):
                    u=j/31
                    q=3.76*pi*u+.4*sin(f)
                    twist=.128*sin(q)*(.21+.79*u)
                    z=3.554-u*(.742+.065*sin(f))+.031*sin(q)*u
                    alpha=a+twist
                    r=.24+.251*(1-(1-u)**3)-.057*u**8+.033*cos(q+f)
                    if sin(a)<-.25:r-=.038*u
                    w=.008+.092*sin(u*pi)**.45
                    pts.append((r*sin(alpha),-r*cos(alpha)+.026,z))
                    light.append(((r+.86*w)*sin(alpha),-(r+.86*w)*cos(alpha)+.026,z))
                    ww.append(w)
                self.tube(pts,ww,satin,flat=.90,n=9)
                self.tube(light,[.001+.007*sin(pi*j/31) for j in range(32)],'chestnut' if i%3 else 'braid',n=5)
                if i%2:self.tube(light[7:13],[.001,.005,.009,.008,.005,.001],'glow',n=6)
        if n in (3,23,24):
            # Keep the tight sweep past the right temple clear. Pull only
            # the outermost layer back toward the cranium on the sword side.
            for i,(x,y,z) in enumerate(self.p):
                if x>-.145 or z<2.67:continue
                r=sqrt(x*x+(y-.025)**2+((z-3.115)*.78)**2)
                if r<.421:continue
                falloff=clip((-x-.145)/.186)*clip((z-2.67)/.26)
                k=1-.61*(1-.421/r)*falloff
                self.p[i]=(x*k,.025+(y-.025)*k,z)
        # Front sections hang over the collar rather than rotating with the
        # backward-pointing tail bones. Blend them towards the upper chest.
        if n in (6,20):
            for i in range(base_length,len(self.p)):
                x,y,z=self.p[i]
                if z>2.89:continue
                if z>2.61:self.bones[i]=blend((2.89-z)/.28,'head','neck')
                else:
                    v=clip((2.61-z)/.33)
                    self.bones[i]={'neck':1-v,'chest':v*.92,'hair_L' if x>0 else 'hair_R':v*.08}
        # Bind ornaments on the moving sections to the same chain as the hair.
        if n in (5,8,11,12,19,21):
            for i in range(base_length,len(self.p)):
                x,y,z=self.p[i]
                if z>=2.85 or self.bones[i]!='head' or y<.07:continue
                suffix=('_L' if x>0 else '_R') if n in (11,20) else '_L'
                if z>2.54:self.bones[i]=blend((2.90-z)/.36,'hair','hair'+suffix)
                else:self.bones[i]=blend((2.54-z)/.44,'hair'+suffix,'hairTip'+suffix)

def sweep_aside(ob,n,rig):
    """Stow hanging sections on the shoulder opposite an equipped quiver.
    Use bone weights to leave the cap, bangs, ear roots and pins untouched."""
    pushes={1:.50,2:.56,3:.49,4:.49,5:.50,7:.26,8:.33,10:0,11:.37,12:.27,19:.37}
    if 'Quiver' not in rig or n not in pushes:return
    p=points(ob)
    x,y,z=p.T
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    tail=np.array([sum(w.weight for w in v.groups if ob.vertex_groups[w.group].name.startswith('hair'))
                   for v in ob.data.vertices])
    amount=ease((3.20-z)/.77)*ease((y-.045)/.16)*ease(tail*1.5)
    if n==10:
        z+=.28*amount
        y+=.08*amount
    else:
        x+=amount*(pushes[n]-(.38 if n==11 else .37)*x)
        y+=amount*(.15 if n==11 else .09)
    key(ob,'背箭 · 拢发',p,rig,'q and not (s or c)',dict(q='Quiver',s='Sword',c='Scabbard'))

def install(ctx):
    rig=ctx['rig']
    catalog(rig,"Hair",STYLES,1,0)
    catalog(rig,"Fringe",FRINGES,0,0)
    catalog(rig,"Hairpin",PINS,0,0)
    for n,name in enumerate(STYLES):
        if not n:continue
        if n in (1,7):
            ob=ctx['parts']['HairLong' if n==1 else 'HairPony']
        else:
            style=Hair(n)
            style.base()
            style.style_parts()
            ob=style.finish(ctx,f'H{n:02} · {name}','Hair')
            if n in ADAPTED:fit_details(ctx,ob,style)
            if n in (10,15,17,21,22):clearance(ctx,ob,n,style.style_start)
            if n in (11,19):clearance(ctx,ob,n,style.style_start,quiver=True)
            if n==10:clearance(ctx,ob,n,style.style_start,run=True)
            if n==19:
                clearance(ctx,ob,n,style.style_start,braid=True)
                clearance(ctx,ob,n,len(style.p)) # No raised bun. Correct only the temple.
        ob['HairID']=n
        sweep_aside(ob,n,rig)
        sources={'h':'Hair'}
        expression=f'h!={n}'
        if 'Hat' in rig:
            sources.update(hat='Hat')
            expression=f'(8 if h>0 and hat else h)!={n}'
        for field in ('hide_render','hide_viewport'):
            driver(ob,field,rig,expression,sources)
    replacements(ctx)
    print('Hair: 24 silhouette variants and unequipped option',flush=True)


def fit_details(ctx,ob,style):
    """Tag closed, independent locks. The default modifier path is inactive."""
    rig=ctx['rig']
    # Retract only the cap rim, preserving the lock roots and ear clearance.
    # The high original hairline of H13 needs a lighter comb than the rest.
    p=points(ob)
    x,y,z=p[:style.cap_end].T
    f=np.clip((-y-.108)/.218,0,1)
    smooth=f*f*(3.-2.*f)
    lift=(.047 if style.style in (9,13,14,16,18) else .093)*smooth*np.clip((3.58-z)/.268,0,1)
    offsets=np.zeros_like(p)
    offsets[:style.cap_end,2]=lift
    offsets[:style.cap_end,1]=lift*.19
    ob.data.attributes.new('D59Comb','FLOAT_VECTOR','POINT').data.foreach_set('vector',offsets.ravel())
    for group in ('Fringe','Hairpin'):
        tag='D59'+group
        mask=np.zeros(len(ob.data.vertices),dtype=bool)
        for kind,begin,end in style.sections:
            if kind==group:mask[begin:end]=True
        assert np.any(mask) and not np.all(mask)
        assert all(all(mask[p.vertices[0]]==mask[v] for v in p.vertices) for p in ob.data.polygons)
        ob.data.attributes.new(tag,'BOOLEAN','POINT').data.foreach_set('value',mask)
        trees=ctx.setdefault("trim_layers",{})
        if group not in trees:
            tree=bpy.data.node_groups.new('衣冠 · '+group,'GeometryNodeTree')
            tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
            tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
            inp=tree.nodes.new('NodeGroupInput');inp.location=(-315,110)
            attr=tree.nodes.new('GeometryNodeInputNamedAttribute')
            attr.data_type='BOOLEAN';attr.inputs['Name'].default_value=tag
            attr.location=(-315,-75)
            remove=tree.nodes.new('GeometryNodeDeleteGeometry')
            remove.domain='POINT';remove.mode='ALL';remove.location=(0,110)
            out=tree.nodes.new('NodeGroupOutput');out.location=(290,110)
            tree.links.new(inp.outputs[0],remove.inputs['Geometry'])
            tree.links.new(attr.outputs['Attribute'],remove.inputs['Selection'])
            geo=remove.outputs[0]
            if group=='Fringe':
                shift=tree.nodes.new('GeometryNodeInputNamedAttribute')
                shift.data_type='FLOAT_VECTOR';shift.inputs['Name'].default_value='D59Comb'
                shift.location=(0,-140)
                comb=tree.nodes.new('GeometryNodeSetPosition')
                comb.location=(215,110);out.location=(435,110)
                tree.links.new(geo,comb.inputs['Geometry'])
                tree.links.new(shift.outputs['Attribute'],comb.inputs['Offset'])
                geo=comb.outputs[0]
            tree.links.new(geo,out.inputs[0])
            trees[group]=tree
        mod=ob.modifiers.new('换额发' if group=='Fringe' else '换发饰','NODES')
        mod.node_group=trees[group]
        # Apply trim in rest space, before the armature.
        ob.modifiers.move(len(ob.modifiers)-1,0)
        for k in ('show_viewport','show_render'):
            driver(mod,k,rig,'v!=0',dict(v=group))

def replacements(ctx):
    """Only partial replacement meshes are added. They carry the same head weights."""
    rig=ctx['rig']
    def part(s,name,group,ids):
        ob=s.finish(ctx,'HairDetail · '+name,'Hair')
        ob['HairDetail']=group
        if ids==[15]:clearance(ctx,ob,15,0)
        who=' or '.join('h=='+str(i) for i in ids)
        vars=dict(v=group,h='Hair')
        hat=''
        if 'Hat' in rig:
            vars['hat']='Hat'
            hat='hat or '
        for k in ('hide_render','hide_viewport'):
            driver(ob,k,rig,hat+'v!=2 or not ('+who+')',vars)
    bang=Hair(0)
    bang.strand([(-.192,-.174,3.544),(-.211,-.351,3.414),(-.116,-.437,3.291),
                 (.025,-.460,3.203),(.138,-.453,3.152),(.181,-.415,3.089)],
                [.040,.087,.095,.068,.035,.001],flat=.63,mark=True)
    bang.strand([(-.215,-.260,3.509),(-.106,-.367,3.471),(.098,-.439,3.382),
                 (.266,-.395,3.264),(.329,-.313,3.112)],
                [.033,.076,.095,.081,.004],flat=.65,mark=True)
    bang.strand([(-.201,-.273,3.446),(-.285,-.357,3.330),(-.302,-.374,3.181),
                 (-.345,-.306,3.054)],[.037,.074,.048,.002],flat=.68,mark=True)
    bang.strand([(-.162,-.440,3.381),(-.102,-.497,3.329),(-.036,-.509,3.284)],
                [.001,.010,.001],'glow')
    bang.strand([(-.151,-.399,3.338),(-.080,-.458,3.202),(.007,-.456,3.133),
                 (.036,-.445,3.096)],[.020,.021,.011,.001],'chestnut')
    part(bang,'斜绺','Fringe',ADAPTED)
    # Match pin sockets, rather than duplicate the pendant for every style.
    for ids,x,y,z,length,reach in [
            ([4],.21,-.025,3.748,.168,.195),
            ([9,16],.12,-.031,3.713,.112,.264),
            ([13,18],.18,-.086,3.747,.14,.139),
            ([14],.121,.614,3.021,.157,.143),
            ([15],.512,-.119,3.364,.159,.112)]:
        s=Hair(0)
        side=-1 if 14 in ids else 1
        for t in ((-1,1) if 15 in ids else (1,)):
            p=Vector((x*t,y,z))
            s.tube([(-.048*t,y+.158*side,z-.039),p],.016,'gold')
            s.ball(p,(.075,.039,.069),'gold',n=14)
            s.ball((x*t,y-.027*side,z+.002),(.057,.022,.053),'jade',n=14)
            s.ball((x*t-.017,y-.047*side,z+.018),(.012,.008,.012),'cream',n=9)
            end=Vector(((x+reach)*t,y-.061*side,z-.011))
            s.tube([p,end],.012,'gold')
            for shift,d in ((0,length),(-.048,length*.63)):
                a=end+Vector((shift*t,0,0))
                b=a+Vector((0,0,-d))
                s.tube([a,b],.004,'gold',n=7)
                s.ball(a,(.022,.021,.022),'cream',n=9)
                s.ball(b,(.022,.023,.047),'jade',n=10)
                s.ball(b+Vector((0,0,.044)),(.016,.016,.014),'gold',n=8)
        part(s,f'H{ids[0]:02} 玉坠','Hairpin',ids)

def clearance(ctx,ob,n,start,braid=False,run=False,quiver=False):
    """Correct in rest space with a continuous pose driver, never an action name."""
    rig=ctx['rig']
    p=points(ob)
    delta=np.zeros_like(p)
    x,y,z=p.T
    def ease(q):
        t=np.clip(q,0.,1.)
        return t*t*(3.-2.*t)
    if quiver:
        # Allow the lower lock to pass over the quiver as the shoulder
        # rotates. The shoulder socket stays below .34 in idle, walk and run.
        reach=ease((2.82-z)/(.53 if n==11 else .80))*(np.arange(len(p))>=start)
        if n==11:reach*=x<0
        delta[:,0]=(.136 if n==11 else .078)*reach
        delta[:,1]=(.21 if n==11 else .145)*reach
        expr='max(0,min(1,(r-.34)*4.35)) if q and not (s or c) else 0'
        vars={'r':'pose.bones["sheath"].head[1]','q':'["Quiver"]','s':'["Sword"]','c':'["Scabbard"]'}
    elif run:
        # A trailing ponytail can brush the hilt when the torso leans forward.
        trail=ease((3.32-z)/.58)*(np.arange(len(p))>=start)*(x<0)
        delta[:,1]=.182*trail
        delta[:,2]=.159*trail
        # Even with the extra town gaze, walking reaches .449 while
        # the first running pose is beyond .545 in both views.
        expr='max(0,min(1,(r-.462)/.078,(1.35-b)/.25)) if w else 0'
        vars={'r':'pose.bones["hair"].tail[1]','b':'pose.bones["Sword_R"].tail[2]','w':'["Sword"]'}
    elif braid:
        # Move the lower braid back as the scabbard approaches it.
        u=ease((2.94-z)/.71)*np.where(np.arange(len(p))>=start,1,0)
        delta[:,0]=.115*u
        delta[:,1]=.30*u
        expr=("max(0,min(1,(s-.33+min(.235,max(0,(2.336-q)*2.3)))*2.6,(s-r+.245)*4.1),"
              "min(.58,(1.79-h)*3.25,(s-.21)*6.4),min(.06,(-s-.67)*.36)) if c else 0")
        vars={'s':'pose.bones["sheath"].head[1]','r':'pose.bones["hair"].tail[1]','c':'["Scabbard"]',
              'h':'pose.bones["hand_R"].head[2]','q':'pose.bones["sheath"].head[2]'}
    else:
        # Bring only the bun on the sword side in and up with the blade.
        # The parent armature subsequently turns these offsets with the head.
        outer=np.maximum(0.,-x-.381)
        delta[:,0]=outer-.026*np.tanh(outer/.026)
        if n==10:
            # Swing the sword-side tail over the back of the shoulder.
            # The root stays under its band while the outer tuft folds back.
            active=(np.arange(len(x))>=start)&(x<0)
            cx,cy=-.364,.134
            a=1.25
            shift=ease((np.abs(x-cx)+.52*np.abs(y-cy)+.23*(3.5-z))/.259)
            tx=cx+cos(a)*(x-cx)+sin(a)*(y-cy)+.079+.051*shift
            ty=cy-sin(a)*(x-cx)+cos(a)*(y-cy)+.165*shift
            delta[active,0]=(tx-x)[active]
            delta[active,1]=(ty-y)[active]
            delta[active,2]=(.035+.045*shift)[active]
        if n in (15,17):
            active=(np.arange(len(x))>=start)&(x<0)
            # Move the entire ring, its pin and pendant without flattening
            # the loop or bending the metal as the correction blends out.
            delta[active]=(.216,-.097,.232) if n==15 else (.204,.036,.219)
        # Use both the tip approach and wrist's release, so the ornament
        # unwinds over several frames rather than snapping behind the blade.
        expr=("max(0,min(1,(-h-.308)*8,(b-2.58)*.675,(s+.82)/.86,"
              "max((y+2.37)/1.64,(-x-.332)*7.1))) if w else 0")
        vars={'x':'pose.bones["Sword_R"].tail[0]','y':'pose.bones["Sword_R"].tail[1]',
              'b':'pose.bones["Sword_R"].tail[2]','w':'["Sword"]',
              's':'pose.bones["sheath"].head[1]','h':'pose.bones["hand_R"].head[0]'}
    tag='D59Quiver' if quiver else 'D59Hilt' if run else 'D59Sheath' if braid else 'D59Sword'
    ob.data.attributes.new(tag,'FLOAT_VECTOR','POINT').data.foreach_set('vector',delta.ravel())
    trees=ctx.setdefault("trim_layers",{})
    if tag not in trees:
        tree=bpy.data.node_groups.new('衣冠 · '+tag,'GeometryNodeTree')
        tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        inp=tree.nodes.new('NodeGroupInput');inp.location=(-410,120)
        attr=tree.nodes.new('GeometryNodeInputNamedAttribute')
        attr.data_type='FLOAT_VECTOR';attr.inputs['Name'].default_value=tag
        attr.location=(-410,-60)
        scale=tree.nodes.new('ShaderNodeVectorMath')
        scale.operation='SCALE';scale.location=(-200,-65)
        d=scale.inputs['Scale'].driver_add('default_value').driver
        d.type='SCRIPTED'
        for name,path in vars.items():
            v=d.variables.new();v.name=name;v.type='SINGLE_PROP'
            v.targets[0].id=rig;v.targets[0].data_path=path
        d.expression=expr
        shift=tree.nodes.new('GeometryNodeSetPosition');shift.location=(0,120)
        out=tree.nodes.new('NodeGroupOutput');out.location=(240,120)
        tree.links.new(inp.outputs[0],shift.inputs['Geometry'])
        tree.links.new(attr.outputs['Attribute'],scale.inputs[0])
        tree.links.new(scale.outputs[0],shift.inputs['Offset'])
        tree.links.new(shift.outputs[0],out.inputs[0])
        trees[tag]=tree
    mod=ob.modifiers.new('避箭' if quiver else '避柄' if run else '避鞘' if braid else '避剑','NODES')
    mod.node_group=trees[tag]
    ob.modifiers.move(len(ob.modifiers)-1,0)

