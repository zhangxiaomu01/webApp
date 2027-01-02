"""Shape keys in garment bind space. Preserve all joint names and lengths."""
import numpy as np
from appearance.geometry import catalog,driver,prop,key,points

INPUTS = [
    # Slim, neutral, trained, broad, full-bodied
    ("Shoulders","肩宽",(-.54,0,.57,.94,.36)),
    ("Chest","胸背厚度",(-.64,0,.52,.72,.78)),
    ("Waist","腰围",(-.62,0,-.34,.37,.95)),
    ("Hips","胯宽",(-.40,0,-.18,.50,.83)),
    ("Arms","上臂粗细",(-.54,0,.52,.85,.72)),
    ("Legs","腿部粗细",(-.50,0,.44,.81,.61))]
TYPES = "清瘦 匀称 精练 宽壮 丰厚".split()

def ease(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)
def fit(coords,name):
    """Same spatial field on body, lining, panels, piping and hanging objects."""
    x,y,z=coords.T
    a=np.abs(x)
    sgn=np.sign(x)
    torso=1-ease((a-.26)/.28)
    neck=1-ease((z-2.32)/.20)
    shoulder=ease((z-1.79)/.43)*neck*(1-ease((a-.43)/.29))
    chest=ease((z-1.72)/.26)*(1-ease((z-2.25)/.19))*torso
    mid=ease((z-1.31)/.28)*(1-ease((z-1.79)/.25))*torso
    hips=ease((z-.80)/.56)*(1-ease((z-1.57)/.26))*torso
    arm=ease((a-.30)/.15)*ease((z-1.63)/.28)*(1-ease((z-2.26)/.11))
    arm_center=.299+(2.30-z)*.54
    leg=ease((z-.236)/.16)*(1-ease((z-1.4)/.2))
    p=np.zeros_like(x)
    if name=='Shoulders':return .147*x*shoulder,p
    if name=='Chest':return .051*x*chest,.205*y*chest
    if name=='Waist':return .177*x*mid,.175*y*mid
    if name=='Hips':return .147*x*hips,.138*y*hips
    if name=='Arms':return .198*sgn*np.clip(a-arm_center,-.14,.14)*arm,.189*(y+.067)*arm
    if name=='Legs':return .18*x*leg*(1-ease((a-.243)/.16)),.115*y*leg
    raise ValueError(name)

def install(ctx):
    rig=ctx['rig']
    catalog(rig,"Build",TYPES,2)
    prop(rig,'Height',100.,92.,108.,'身高，原作身高为 100')
    for i in range(3):
        driver(rig,"scale",rig,"h*.01",{"h":"Height"},i)
    for name,text,_ in INPUTS:
        prop(rig,name,0.,-1.,1.,text+' · 叠加在体型上，合计保持在安全范围内')
    for mesh_id,ob in list(ctx['parts'].items()):
        if (mesh_id.startswith(('Face','Hair')) or mesh_id in ('Portrait','Scabbard','Sword')
            or ob.get('HairID') or ob.get('D59')=='Headwear'):continue
        coords=points(ob)
        for name,label,weights in INPUTS:
            dx,dy=fit(coords,name)
            if np.max(abs(dx)+abs(dy))<1e-5:continue
            new=coords.copy()
            new[:,0]+=dx;new[:,1]+=dy
            expr='+'.join(f'({v} if b=={i} else 0)' for i,v in enumerate(weights,1) if v)
            key(ob,label,new,rig,'max(-1,min(1,a+'+expr+'))',{'a':name,'b':'Build'},True)
        if mesh_id=="Body":
            # Leave clearance at a raised elbow and near the shoulder blades.
            # Neutral body and the R9 characters retain their bind shape.
            x,y,z=coords.T
            normal=np.empty_like(coords)
            ob.data.vertices.foreach_get('normal',normal.ravel())
            depth=.017*ease((z-1.91)/.13)*(1-ease((z-2.31)/.115))*ease((abs(x)-.06)/.12)
            key(ob,'内衬余量',coords-depth[:,None]*normal,rig,
                'max(0,min(1,-.5*(a+b+c)-.5))',dict(a='Shoulders',b='Chest',c='Arms'))
            arm=ease((abs(x)-.35)/.10)*ease((z-1.84)/.13)*(1-ease((z-2.12)/.12))
            back=ease((abs(x)-.10)/.10)*ease((z-2.20)/.13)*(1-ease((z-2.38)/.08))
            depth=(.027*arm+.016*back)*ease((y+.12)/.13)
            key(ob,'后肩与臂弯',coords-depth[:,None]*normal,rig,
                'max(0,min(1,.45*(a+b+c)+(1 if d==4 else .77 if d==5 else .62 if d==3 else 0)))',
                dict(a='Shoulders',b='Chest',c='Arms',d='Build'))
            depth=.007*back*ease((y+.12)/.13)
            key(ob,'后肩 · 加宽',coords-depth[:,None]*normal,rig,
                'max(0,min(1,.5*(a+b+c)-.5))',dict(a='Shoulders',b='Chest',c='Arms'))
            # W10 is a split apron. Keep the concealed front waist inside its
            # short lining on kick and thrust poses. This key only affects W10.
            depth=.027*ease((z-1.23)/.15)*(1-ease((z-1.56)/.16))*ease((-y-.01)/.085)
            # Bind-pose hands are at the same height. Restrict the adjustment
            # to waist weights so cuffs, arms and fingers never receive it.
            waist=np.array([ob.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name
                            in ('hips','spine') for v in ob.data.vertices])
            depth*=waist*(1-ease((abs(x)-.30)/.14))
            key(ob,'渡川 · 腰下余量',coords-depth[:,None]*normal,rig,
                'c==9',dict(c='Costume'))
    print('Body: uniform stature and 6 coordinated shape fields',flush=True)
