"""One skinned head. All face types, eyebrows and eyelids share its topology."""
import bpy
from math import sin,cos,sqrt,pi,exp
import numpy as np
from appearance.geometry import Surface,clip,catalog,driver,key,prop,size

FACES="鹅蛋 圆润 清长 方正 短方 菱形".split()
EYES="杏眼 圆杏 桃花 柳叶 丹凤 瑞凤 平直 狭长 垂尾 弯月 竹叶 覆睑".split()
BROWS="平直 细柳 剑眉 弯月 浓平 远山 短挑 八字".split()
NOSES="小圆 秀直 高挺 宽鼻翼".split()
MOUTHS="平唇 弓唇 薄唇 丰唇".split()
EARS="贴耳 圆耳 招风耳 垂珠耳".split()
EYE_COLS=23
# Width, upper arch, lower arch, canthal tilt, center, curvature, lid weight, lower-lid lift.
LIDS=[
 (.081,.048,.036,.002, .00,.63,.010,.000),
 (.068,.053,.037,.002, .00,.50,.009,.000),
 (.090,.046,.032,.015, .19,.79,.011,.000),
 (.102,.034,.029,.002, .00,.96,.008,.000),
 (.099,.037,.027,.031, .17,.88,.011,.000),
 (.091,.041,.035,.018,-.24,.54,.010,.000),
 (.089,.032,.026,.000, .00,.44,.012,.000),
 (.106,.028,.025,.005, .00,.77,.008,.000),
 (.090,.040,.033,-.023,-.23,.66,.011,.000),
 (.083,.037,.021,.002, .00,.86,.009,.014),
 (.097,.039,.026,.019, .28,1.0,.011,.000),
 (.085,.026,.040,.002, .00,.50,.014,.000)]
# Height at the inner, middle and outer sections, width, half-length and crest offset.
ARCHES=[
 (0,.003,.004,.000,-.004,.010,.084,.0),
 (.000,.012,.018,.008,-.010,.010,.090,.0),
 (-.020,-.009,.006,.026,.031,.016,.103,.0),
 (-.006,.014,.027,.020,.000,.011,.081,.0),
 (.000,.005,.008,.008,.004,.020,.097,.0),
 (-.006,.007,.019,.022,.001,.012,.104,.0),
 (-.008,.000,.015,.026,.014,.013,.072,.011),
 (.022,.015,.003,-.013,-.021,.012,.086,.0)]
FACIAL={
 'FaceLength':'脸长','BrowWidth':'额宽','CheekWidth':'颧宽','CheekFull':'颊部饱满',
 'JawWidth':'下颌宽','JawAngle':'颌角','ChinLength':'下巴长短','ChinRound':'下巴尖圆','ChinDepth':'下巴前后',
 'EyeSpacing':'眼距','EyeHeight':'眼位','EyeLength':'眼裂长短','EyeOpen':'开合','EyeTilt':'眼尾倾角',
 'LowerLid':'下睑弧度','IrisSize':'虹膜大小','BrowHeight':'眉位','BrowWeight':'眉粗细',
 'BrowArch':'眉峰','BrowSpacing':'眉间距','Bridge':'鼻梁高度','NoseWing':'鼻翼宽度','NoseTip':'鼻尖翘度',
 'MouthWidth':'嘴宽','LipWeight':'唇厚','MouthCorner':'嘴角','MouthHeight':'唇位',
 'EarSize':'耳大小','EarHeight':'耳位','EarFlare':'外张','Lobe':'耳垂'}
# Radius samples at fixed rest heights. All feature vertices are warped along
# the same slices as the head, so a wider jaw cannot leave lips behind.
PROFILE=np.array([
 [2.562,.022,.042,-.173],[2.580,.090,.097,-.147],[2.625,.165,.16,-.116],
 [2.703,.257,.244,-.090],[2.782,.332,.306,-.056],[2.855,.373,.341,-.036],
 [2.941,.396,.377,-.008],[3.016,.403,.391,-.001],[3.15,.406,.397,0],
 [3.284,.398,.384,.007],[3.395,.373,.352,.014],[3.469,.304,.295,.014],
 [3.528,.214,.215,.012],[3.558,.126,.132,.011],[3.575,.028,.03,.010]])
def section(z):
    i=max(0,min(len(PROFILE)-2,int(np.searchsorted(PROFILE[:,0],z))-1))
    a,b,c,d=PROFILE[max(0,i-1)],PROFILE[i],PROFILE[i+1],PROFILE[min(len(PROFILE)-1,i+2)]
    t=clip((z-b[0])/(c[0]-b[0]))
    low=(c-a)*(c[0]-b[0])/(c[0]-a[0]); high=(d-b)*(c[0]-b[0])/(d[0]-b[0])
    return (b+(c-b)*(3-2*t)*t*t+low*t*(1-t)**2-high*t*t*(1-t))[1:]
def front(x,z,depth=.007):
    width,b,y=section(z)
    return y-b*sqrt(max(.005,1-(x/width)**2))-depth

def blush(x,y,z):
    h=clip((z-3.057)*3.1)+.52*clip((2.811-z)*5)+.27*clip((abs(x)-.23)*6)
    r=exp(-((abs(x)-.213)/.098)**2-((z-2.858)/.067)**2)*clip(-5*y)
    return (1-.11*h,.748*(1-.23*h-.205*r),.503*(1-.19*h-.126*r))
def skull(s):
    rows=[]
    for z in np.linspace(2.562,3.575,61):
        a,b,y=section(z)
        rows.append([(a*sin(i*pi/32),y-b*cos(i*pi/32),z) for i in range(64)])
    s.grid(rows,blush,wrap=True,caps=True)

_levels=np.linspace(2.78,3.26,250)
_sections=np.array([section(z) for z in _levels])
def fit_ink(s,start):
    """Flatten the eye layers onto the same elliptical slices as the face.
    Small clearances keep the white, pupil and liner in their intended order."""
    p=np.asarray(s.p[start:])
    x,y,z=p.T
    width,b,center=[np.interp(z,_levels,column) for column in _sections.T]
    skin=center-b*np.sqrt(np.maximum(.005,1-(x/width)**2))
    y[:]=skin+.22*(y-skin)-.00025
    s.p[start:]=p.tolist()

def eye(s,t,c):
    start=len(s.p)
    index=c.get('Eyes',1)-1
    width,upper,lower,rise,skew,power,rim,smile=LIDS[index]
    width*=.84*(1+.16*c.get("EyeLength",0))
    x0=.154+.017*c.get("EyeSpacing",0)
    z0=2.967+.020*c.get("EyeHeight",0)
    opening=.945*(1+.16*c.get("EyeOpen",0))
    rise+=.009*c.get("EyeTilt",0)
    lower*=1+.15*c.get("LowerLid",0)
    # Every painted layer is a separate curved strip fitted to the cheek.
    def aperture(u):
        belly=max(.0001,1-u*u)**power*(1+skew*u)
        upper_arc=upper*belly
        if index==10:
            l,r=(u+1)/1.34,(1-u)/.66
            peak=max(.001,(l+r-sqrt((l-r)**2+.35**2))/1.65)
            upper_arc=upper*(.68*peak+.32*belly)
        if index==11:upper_arc-=.010*exp(-(u/.50)**2)
        l=z0+rise*u+smile*belly
        return l-lower*belly*opening,l+upper_arc*opening
    def pt(u,z,d):
        x=t*(x0+u*width)
        return (x,front(x,z,d),z)
    def patch(a,b,color,d,shape):
        rows=[[],[],[]]
        for i in range(EYE_COLS):
            u=a+(b-a)*i/(EYE_COLS-1)
            bottom,top=shape(u)
            for j,f in enumerate((0,.5,1)):
                rows[j].append(pt(u,bottom+(top-bottom)*f,d))
        s.grid(rows,color,reverse=t<0)
    patch(-1,1,"fff8ee",.005,aperture)
    iris=.044*(1+.16*c.get('IrisSize',0))
    def orb(rad,z):
        def bounds(u):
            lo,hi=aperture(u)
            h=sqrt(max(.0000001,rad**2-(u*width)**2))
            return clip(z-h,lo,hi),clip(z+h,lo,hi)
        return bounds
    for radius, height, color, depth in [(iris,z0+.003,'33212a',.009),(iris*.85,z0+.001,'8f5131',.011),(iris*.65,z0+.014,'2e1e24',.013)]:
        r=min(.94,radius*.999/width)
        patch(-r,r,color,depth,orb(radius,height))
    for sign,h,r,col in [(-1,.66,.0095,'fffcdf'),(1,.26,.004,'e4ab69')]:
        u=.013*t*sign/width
        lo,hi=aperture(u); z=lo+(hi-lo)*h
        p=pt(u,z,.017)
        s.ball(p,(r,.0025,min(r*.94,(hi-lo)*.15)),col,n=8)
    for upper_lid in (True,False):
        arc=[];rr=[]
        for i in range(17):
            u=i/8-1
            z=aperture(u)[int(upper_lid)]
            arc.append(pt(u,z,.016 if upper_lid else .012))
            rr.append((rim*(.35+.70*sin(.82*pi*i/16)+.16*u) if upper_lid else .0026*(1+.48*u)))
        if upper_lid:
            arc.append(pt(1.21,arc[-1][2]+.008+rise*.39,.012));rr.append(.0007)
        s.tube(arc,rr,'2b1b22' if upper_lid else '925848',flat=.50,n=7)
    fit_ink(s,start)

def brow(s,t,c):
    start=len(s.p)
    profile=ARCHES[c.get("Brows",2)-1]
    x=.157+.018*c.get('BrowSpacing',0)+profile[7]
    pts=[];rr=[]
    for i in range(13):
        u=i/12
        dx=x+profile[6]*(2*u-1)
        z=3.081+.017*c.get("BrowHeight",0)+float(np.interp(4*u,range(5),profile[:5]))
        z+=.015*c.get('BrowArch',0)*sin(pi*u)
        pts.append((t*dx,front(dx,z,.010),z))
        rr.append((1+.24*c.get('BrowWeight',0))*profile[5]*(.08+.6*(1-u)+.53*sin(pi*u)))
    s.tube(pts,rr,'543128',flat=.5,n=8)
    fit_ink(s,start)
def nose(s,t,c):
    size,drop,lift,width=[(.017,.071,.024,.018),(.014,.102,.030,.015),(.018,.107,.045,.020),(.020,.077,.026,.031)][c.get("Nose",1)-1]
    lift+=.009*c.get('Bridge',0)
    width+=.005*c.get('NoseWing',0)
    z=2.86+.010*c.get("NoseTip",0)
    if t==1:
        # Every section has its own embedded rear arc. A bent tube between
        # bridge and tip leaves a triangular hole in profile on high noses.
        rows=[]
        for dz,r,reach in [(-.018,.002,-.005),(-.006,size*.72,lift*.71+size*.62),
                           (.007,size,lift*.82+size*.84),(.033,size*.69,lift*.44+size*.56),
                           (drop,.006,-.007)]:
            ring=[]
            for j in range(12):
                a=j*pi/6
                depth=(reach+.024)*(.5+.5*cos(a))-.024
                ring.append((r*sin(a),front(0,z+dz,depth),z+dz))
            rows.append(ring)
        s.grid(rows,'ffdcb3',wrap=True,caps=True)
    s.ball((t*width*.48,front(0,z,lift*.44),z),(width*.64,.009,.009),'f5be99',n=10)
    s.ball((t*width*.65,front(0,z,lift*.44+.008),z-.004),(.004,.003,.0027),'b76c54',n=7)
def lips(s,c):
    width,h,lift,bow=[(.047,.007,.004,.000),(.044,.010,.006,.006),(.059,.004,.002,.000),(.052,.014,.005,.002)][c.get("Mouth",1)-1]
    width*=1+.18*c.get("MouthWidth",0); h*=1+.24*c.get('LipWeight',0)
    lift+=.009*c.get("MouthCorner",0)
    rows=[[],[],[]];p=[];rr=[]
    for i in range(19):
        u=i/9-1
        z=2.778+.017*c.get("MouthHeight",0)+lift*u*u
        x=u*width
        a=1-u*u
        for j,f in enumerate((-h*a,0,h*a+bow*sin(abs(u)*pi)**2)):
            rows[j].append((x,front(x,z+f,.005 if j==1 else -.001),z+f))
        p.append((x,front(x,z,.0055),z+bow*.4*sin(abs(u)*pi)**2))
        rr.append(.001+.003*a)
    s.grid(rows[:2],'e28070')
    s.grid(rows[1:],'bd635f')
    s.tube(p,rr,'954341',flat=.75,n=6)
def ear(s,t,c):
    dx,dz,rx,rz,turn=[(.377,2.915,.054,.084,.03),(.383,2.911,.070,.078,.02),(.407,2.921,.068,.102,.33),(.383,2.902,.058,.113,.14)][c.get("Ears",1)-1]
    dx+=.014*c.get('EarFlare',0)
    turn+=.12*c.get('EarFlare',0)
    dz+=.022*c.get('EarHeight',0)
    rx*=1+.15*c.get("EarSize",0)
    rz*=1+.15*c.get("EarSize",0)
    s.ball((dx*t,-.043,dz),(rx,.059,rz),'ffd6ad',turn=t*turn)
    s.ball(((dx+.016)*t,-.099,dz+.007),(rx*.52,.013,rz*.61),'df8e76',turn=t*turn,n=12)
    s.ball((t*(dx+.005),-.107,dz-.002),(rx*.39,.009,rz*.39),'f8b895',turn=t*turn,n=12)
    s.ball((dx*t,-.075,dz-rz*.69),(.031,.034,.031+.012*c.get("Lobe",0)),'ffd4ad',n=12)

def features(c,preview=False):
    s=Surface(preview)
    skull(s)
    for t in (-1,1):
        eye(s,t,c);brow(s,t,c);nose(s,t,c);ear(s,t,c)
    lips(s,c)
    return s

def morph(base,variant):
    # Horizontal scalars across the mandible/cheek/forehead and chin translation.
    profiles=[
        ([1]*8,0.,0.),([1.29,1.25,1.16,1.10,1.054,1.028,1.,1.],.061,-.009),
        ([.94,.89,.884,.90,.92,.955,.991,1.],-.061,.001),
        ([1.76,1.42,1.235,1.07,1.016,.986,1.,1.],-.018,-.006),
        ([1.54,1.31,1.125,1.072,1.034,1.022,1.,1.],.045,-.009),
        ([.82,.81,.894,1.014,1.075,.984,.919,1.],-.015,-.004),
        ([1.22,1.12,1.086,1.044,1.01,1.,1.,1.],-.025,-.006)]
    f,chin,depth=profiles[variant-1]
    p=base.copy()
    z=p[:,2]
    heights=[2.59,2.66,2.74,2.821,2.931,3.08,3.21,3.49]
    if variant==5:
        curve=np.mean([np.interp(z+dz,heights,f) for dz in np.linspace(-.045,.045,13)],axis=0)
    else:
        curve=np.interp(z,heights,f)
    p[:,0]*=curve
    weight=np.clip((3.096-z)/.502,0,1)
    p[:,1]+=weight*depth
    p[:,2]+=weight*chin
    return p

def male_delta(base,variant):
    """Extra jaw correction on masculine faces F04 and F05, also for masks."""
    delta=np.zeros_like(base)
    if variant==4:
        stops=[2.56,2.59,2.625,2.66,2.70,2.74,2.78,2.82,2.87,2.93,3.0]
        amount=[.31,.31,.293,.195,.169,.135,.109,.052,.023,.007,0]
    elif variant==5:
        stops=[2.56,2.59,2.625,2.66,2.70,2.74,2.78,2.82,2.87,2.93,3.0,3.15]
        amount=[.19,.19,.173,.15,.121,.103,.096,.096,.074,.043,.013,0]
    else:
        return delta
    delta[:,0]=-base[:,0]*np.interp(base[:,2],stops,amount)
    return delta

def adjust(base,control):
    p=base.copy()
    z=p[:,2].copy()
    if control=='FaceLength':p[:,2]-=.032*np.clip((3.18-z)/.58,0,1)
    if control=='ChinLength':p[:,2]-=.021*np.clip((2.78-z)/.18,0,1)
    if control=='ChinDepth':p[:,1]-=.024*np.clip((2.78-z)/.18,0,1)
    for k,loc,span,amount in [
        ('BrowWidth',3.14,.157,.044),('CheekWidth',2.935,.128,.047),
        ('CheekFull',2.834,.10,.062),('JawWidth',2.745,.113,.101),
        ('JawAngle',2.703,.056,.10),('ChinRound',2.63,.060,.21)]:
        if k==control:p[:,0]*=1+amount*np.exp(-((z-loc)/span)**2)
    return p

def lid_bounds(obj,eyes):
    """Shape keys are additive. For stacked eye controls sample the deformed
    white of the eye before posing, so the irises stay inside the aperture."""
    cols=EYE_COLS
    first=np.zeros(len(obj.data.vertices),dtype=np.int32)
    for region,t in eyes:
        # Each patch has three rows. The white is followed by three iris layers.
        first[region.start+3*cols:region.start+12*cols]=region.start
    attr=obj.data.attributes.new("D59Lid","INT","POINT")
    attr.data.foreach_set("value",first)
    nt=bpy.data.node_groups.new("大千录 · 上下眼睑","GeometryNodeTree")
    nt.interface.new_socket(name="Geometry",in_out='INPUT',socket_type='NodeSocketGeometry')
    nt.interface.new_socket(name="Geometry",in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def add(name,x,y):
        n=nt.nodes.new(name);n.location=(x*193,y*230)
        return n
    link=nt.links.new
    def op(action,x,y,*sockets):
        n=add('ShaderNodeMath',x,y);n.operation=action
        for k,v in enumerate(sockets):
            if isinstance(v,(float,int)):n.inputs[k].default_value=v
            else:link(v,n.inputs[k])
        return n.outputs[0]
    def sample(field,index,x,y):
        n=add('GeometryNodeFieldAtIndex',x,y)
        n.data_type='FLOAT';n.domain='POINT'
        link(field,n.inputs['Value']);link(index,n.inputs['Index'])
        return n.outputs['Value']
    bank=add('GeometryNodeInputNamedAttribute',0,-1)
    bank.data_type='INT';bank.inputs['Name'].default_value="D59Lid"
    idx=bank.outputs['Attribute']
    split=add('ShaderNodeSeparateXYZ',1,1)
    link(add('GeometryNodeInputPosition',0,1).outputs[0],split.inputs[0])
    x,y,z=split.outputs
    x0=sample(x,op('ADD',1,0,idx,cols),2,0)
    x1=sample(x,op('ADD',1,-1,idx,2*cols-1),2,-1)
    span=op('SUBTRACT',3,-1,x1,x0)
    t=op('DIVIDE',4,0,op('SUBTRACT',3,0,x,x0),span)
    t=op('MINIMUM',5,-1,op('MAXIMUM',4,-1,t,.03),.97)
    x=op('MULTIPLY_ADD',6,1,t,span,x0)
    chord=op('MULTIPLY',5,0,t,cols-1)
    left=op('ADD',7,0,idx,op('FLOOR',6,0,chord))
    frac=op('FRACT',6,-1,chord)
    limits=[]
    for side,level in enumerate((0,-2)):
        a=sample(z,op('ADD',8,level,left,2*cols*side),9,level)
        b=sample(z,op('ADD',8,level-1,left,2*cols*side+1),9,level-1)
        dz=op('SUBTRACT',10,level-1,b,a)
        value=op('MULTIPLY_ADD',11,level,frac,dz,a)
        limits.append(op('ADD',12,level,value,.0009 if side==0 else -.0006))
    bounded=op('MINIMUM',14,0,op('MAXIMUM',13,0,z,limits[0]),limits[1])
    target=add('ShaderNodeCombineXYZ',15,1)
    for k,field in enumerate((x,y,bounded)):link(field,target.inputs[k])
    move=add('GeometryNodeSetPosition',16,2)
    link(add('NodeGroupInput',0,2).outputs[0],move.inputs['Geometry'])
    link(idx,move.inputs['Selection'])
    link(target.outputs[0],move.inputs['Position'])
    link(move.outputs[0],add('NodeGroupOutput',17,2).inputs[0])
    mod=obj.modifiers.new("面容 · 眼睑","NODES");mod.node_group=nt
    obj.modifiers.move(len(obj.modifiers)-1,0)

def install(ctx):
    rig=ctx["rig"]
    for sex,name in enumerate(("FaceF","FaceM")):
        ob=ctx["parts"][name]
        for field in ("hide_render","hide_viewport"):
            driver(ob,field,rig,f'type_id!=0 or sx!={sex}',dict(type_id='FaceType',sx='Face'))
    catalog(rig,"Face",["女修","男修"],0,0)
    obj=features({}).finish(ctx,"Portrait")
    for field in ("hide_render","hide_viewport"):
        driver(obj,field,rig,'type_id==0',dict(type_id='FaceType'))
    base=np.array([v.co[:] for v in obj.data.vertices],dtype=np.float32)
    key(obj,"性别 · 男",morph(base,7),rig,'v',dict(v='Face'))
    # Square jaw + male would widen the mandible twice. Preserve an angular
    # silhouette, tapering smoothly into the temple. Jaw controls stay additive.
    for i in (4,5):
        key(obj,f'修正 · {FACES[i-1]}男修',base+male_delta(base,i),rig,
            f's==1 and f=={i}',dict(s='Face',f='FaceType'))
    for prop_id,code,names,normal in [
        ('FaceType','F',FACES,1),('Eyes','E',EYES,1),('Brows','B',BROWS,2),
        ('Nose','N',NOSES,1),('Mouth','M',MOUTHS,1),('Ears','A',EARS,1)]:
        if prop_id=='FaceType':catalog(rig,prop_id,['原作']+names,0,0)
        else:catalog(rig,prop_id,names,normal)
        for i,label in enumerate(names,1):
            if i==normal:continue
            mesh=morph(base,i) if prop_id=='FaceType' else features({prop_id:i},True).array()
            key(obj,f'{code}{i:02} {label}',mesh,rig,'v=='+str(i),dict(v=prop_id))
    # Nonlinear lid clipping depends on both the preset and each control.
    # Restrict the correction delta to the two lids, leaving cheeks and ears alone.
    eye_slices=[]
    s=Surface(True); skull(s)
    for t in (-1,1):
        start=len(s.p);eye(s,t,{})
        eye_slices.append((slice(start,len(s.p)),t))
        brow(s,t,{});nose(s,t,{});ear(s,t,{})
    def eyes_only(settings):
        v=base.copy()
        for region,t in eye_slices:
            s=Surface(True);eye(s,t,settings)
            v[region]=s.array()
        return v
    presets={k:eyes_only({"Eyes":k}) for k in range(1,13)}
    for i,(control,label) in enumerate(FACIAL.items()):
        prop(rig,control,0.,-1.,1.,label)
        p=adjust(base,control) if i<9 else features({control:1},True).array()
        key(obj,label,p,rig,'v',dict(v=control),True)
        if control in ("EyeOpen","IrisSize","EyeLength","EyeTilt","LowerLid"):
            for e in range(2,13):
                correction=eyes_only({"Eyes":e,control:1})-presets[e]-(p-base)
                if np.abs(correction).max()<.0003:continue
                key(obj,f'修正 · E{e:02} · {label}',base+correction,rig,
                    f'v if e=={e} else 0',dict(v=control,e="Eyes"),True)
    lid_bounds(obj,eye_slices)
    print('Portrait',len(obj.data.vertices),'vertices',len(obj.data.shape_keys.key_blocks),'shape keys',flush=True)
