"""D65 · original FaceF and FaceM with thirteen selectable jaw profiles.
Read Human-D61.blend. Write Human-D65.blend only. No extra modules or autoexec.
Run in Blender 5.3 with --background --factory-startup --disable-autoexec.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from mathutils.bvhtree import BVHTree
import bpy
import numpy as np

SOURCE=Path(__file__).resolve().with_name('Human-D61.blend')
OUTPUT=SOURCE.with_name('Human-D65.blend')
HEAD=1498

# Independent horizontal half-widths of the lower facial section, in rest
# coordinates, sampled on the existing silhouette rings. The lips and nose
# will be landed on the resulting surface rather than scaled with the skull.
# Each row gives chin elevation, anterior fullness, lip elevation and radii.
FEMALE={
    '圆润': (.044,.012,.007,(.109,.125,.167,.214,.265,.310,.344,.368,.381,.393)),
    '鹅蛋': (.010,.003,.001,(.092,.105,.140,.183,.229,.273,.313,.349,.376,.393)),
    '短圆': (.084,.020,.022,(.116,.135,.185,.235,.288,.326,.363,.379,.388,.395)),
    '柔方': (.030,.010,.008,(.136,.154,.214,.264,.301,.323,.341,.355,.376,.391)),
    '清秀长': (-.039,.009,-.013,(.091,.106,.140,.184,.228,.273,.316,.350,.372,.390)),
    '饱满': (.009,.029,.001,(.101,.118,.164,.220,.281,.329,.377,.394,.400,.397)),
    '娇小': (.068,-.001,.017,(.098,.113,.153,.197,.239,.279,.315,.347,.376,.390))
}
MALE={
    '圆润': (.094,.010,.024,(.120,.137,.183,.228,.269,.302,.331,.354,.373,.390)),
    '清秀': (.039,.001,.009,(.103,.116,.154,.195,.235,.270,.299,.331,.364,.390)),
    '方正': (.069,.014,.014,(.170,.194,.241,.291,.327,.346,.355,.361,.370,.390)),
    '国字': (.011,.020,.001,(.145,.166,.221,.270,.311,.336,.348,.360,.378,.390)),
    '清瘦长': (-.014,.006,-.015,(.102,.118,.159,.204,.240,.274,.307,.333,.357,.385)),
    '宽厚': (.031,.034,.007,(.107,.125,.165,.219,.272,.315,.351,.375,.385,.395))
}
LEVELS=(
    (2.5792,2.5815,2.5941,2.6213,2.6609,2.7118,2.7722,2.8368,2.9023,2.9757),
    (2.5189,2.5227,2.5427,2.5783,2.6191,2.6632,2.7124,2.7758,2.8607,2.9585)
)
W0=(
    (.0683,.0794,.1095,.1517,.2006,.2540,.3064,.3498,.3776,.3930),
    (.1055,.1217,.1608,.2091,.2605,.3051,.3325,.3513,.3718,.3897)
)

def smooth(v):
    x=np.clip(v,0.,1.)
    return x*x*(3.-2.*x)

def model(mesh,xyz,sex,params,name):
    rise,fullness,lip,radii=params
    p=xyz.copy()
    x,y,z=p[:HEAD].T
    h=z.copy()
    scale=np.interp(h,[*LEVELS[sex],3.05],[*(np.array(radii)/W0[sex]),1.])
    # Keep both orbits fixed. Blend shape differences into the temples only.
    flank=smooth((np.abs(x)-.255)/.114)
    mask=smooth((h-2.825)/.086)
    # Ease the upper cheek into the existing hairline above the jaw hinge.
    temple=smooth((h-2.694)/.156)*smooth((y+.249)/.14)
    x*=1.+(scale-1.)*(1.-mask*(1.-flank))*(1.-temple*np.where(scale>1.,.44,.97))
    u=smooth((2.93-h)/(.424 if sex else .358))
    # Roll the underside of the chin into the throat, keeping the forward lip plane.
    front=smooth((-y-.14)/.11)
    heel=smooth(((2.638 if sex else 2.694)-h)/.122)
    y-=fullness*u-front*heel*(.036 if sex else .021)
    z+=rise*u
    # A convex cheek below the orbit reads at oblique angles without
    # displacing the temple, facial features or the locks next to the ears.
    if name=='宽厚':
        roll=smooth((np.abs(x)-.068)/.18)*smooth((.359-np.abs(x))/.094)
        belly=smooth((h-2.565)/.16)*smooth((2.896-h)/.15)
        y-=.021*roll*belly*smooth((-y-.092)/.15)
    # Ease the rear of the jaw up to the throat. The chin still dips below
    # the collar at the front, away from the existing seams and clasp.
    # Broad smooth threshold avoids a shelf at the chin-to-neck transition.
    contact=smooth((2.614-z.min())/.046)
    low=smooth((2.648-z)/.116)
    y+=.024*low*smooth((-y-.14)/.077)*smooth((y+.274)/.061)
    support=2.605-.765*np.maximum(-y-.112,0.)
    delta=support-z
    z+=contact*.45*(delta+np.sqrt(delta**2+.058**2))*smooth((2.801-z)/.17)
    # Reduce the abrupt slope change at the under-chin loop, feathering
    # along both sides without changing the upper lip, eyes or collar.
    if name in ('清秀长','清瘦长','国字'):
        # Offsets follow the contour from the front of the chin to the rear.
        # Interpolate in depth so adjacent, nearly coincident loops move
        # together, including at the edges of the frontal contour.
        marks={
            '清瘦长':(.187,.200,.243,.284),
            '国字':(.202,.220,.263,.297),
            '清秀长':(.188,.198,.229,.265)
        }
        offsets={
            '清瘦长':[[3,6],[-3,0],[4,-1]],
            '国字':[[1.4,3.7],[-4,2.3],[4,1.7]],
            '清秀长':[[1,2],[-5,0],[6,.4]]
        }
        weights=smooth((.154-np.abs(x))/.103)*smooth((2.726-z)/.10)
        depth=-y.copy()
        for axis,delta in zip((y,z),np.array(offsets[name]).T):
            interp=np.interp(depth,[.152,*marks[name]],[0.,*delta[::-1],0.])
            axis+=weights*interp*.001
    # Closed D61 skin. The rest of FaceF/M consists of disconnected pieces.
    outer=BVHTree.FromPolygons(p[:HEAD],[f.vertices[:] for f in mesh.polygons if max(f.vertices)<HEAD])
    for i in range(3314 if sex else 4110,len(p)):
        a,d,h=p[i]
        mouth=i<3396 if sex else i>=4192
        if mouth:
            h+=lip
            offset=.001+.59*(-d-(.381 if sex else .372))
        else:
            h+=lip*.28
            # Keep the exposed nose ridge unchanged, wrapping only the
            # inward-facing half and the two cap vertices into the skin.
            offset=.001+.35*(-d-(.379 if sex else .376))
            offset-=.0105*smooth((mesh.vertices[i].normal.y+.19)/1.11)
            if i-(3396 if sex else 4110)>=80:offset=-.003
        hit=outer.ray_cast((a,-1.,h),(0.,1.,0.))[0]
        p[i]=(a,hit.y-offset,h)
    return p

def install(rig,sex,profiles):
    obj=bpy.data.objects[('FaceF','FaceM')[sex]]
    mesh=obj.data
    assert len(mesh.vertices)==(3478 if sex else 4274)
    assert len(mesh.shape_keys.key_blocks)==5
    xyz=np.array([v.co[:] for v in mesh.shape_keys.reference_key.data])
    for i,(name,profile) in enumerate(profiles.items(),start=1):
        shape=model(mesh,xyz,sex,profile,name)
        assert np.isfinite(shape).all()
        assert np.array_equal(xyz[HEAD:3314 if sex else 4110],shape[HEAD:3314 if sex else 4110])
        key=obj.shape_key_add(name=f'D65 · {"FM"[sex]}{i:02} {name}',from_mix=False)
        key.data.foreach_set('co',np.ascontiguousarray(shape,dtype=np.float32).ravel())
        key.value=float(i==1)
        driver=key.driver_add('value').driver
        param=driver.variables.new()
        param.name='choice'
        param.type='SINGLE_PROP'
        param.targets[0].id=rig
        param.targets[0].data_path='["D65Face"]'
        driver.expression='choice == 1 or choice == 7' if sex and i==1 else f'choice == {i}'

def main():
    if not bpy.app.background:raise RuntimeError('Use a separate background process')
    if OUTPUT.resolve()==SOURCE.resolve():raise RuntimeError('Refusing to replace D61')
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=True,use_scripts=False)
    rig=bpy.data.objects['Human']
    rig['D65Face']=1
    rig.id_properties_ui('D65Face').update(min=0,max=7,default=1,
        description='0 D61原型   女 1–7 '+ '、'.join(FEMALE)+'   男 1–6 '+'、'.join(MALE))
    rig.property_overridable_library_set('["D65Face"]',True)
    install(rig,0,FEMALE)
    install(rig,1,MALE)
    settings=dict(Face=0,FaceType=0,D61Look=1,Hair=13,Fringe=1,Hairpin=1,Costume=0,
                  Build=2,Height=100.,Trinket=0,Sword=False,Scabbard=False,Hat=False,
                  Bag=False,Quiver=False,Hood=False,Mask=False,R9Gaze=False,BrowLink=True)
    for k in ('Shoulders','Chest','Waist','Hips','Arms','Legs','SkinTint','HairTint','IrisTint','BrowTint'):
        settings[k]=0
    for k,v in settings.items():rig[k]=type(rig[k])(v)
    rig.animation_data.action=bpy.data.actions['Idle']
    rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    rig.update_tag()
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    with TemporaryDirectory(prefix='.build_d65_',dir=OUTPUT.parent) as folder:
        staged=Path(folder)/OUTPUT.name
        bpy.ops.wm.save_as_mainfile(filepath=str(staged),relative_remap=False,copy=True,compress=True)
        staged.replace(OUTPUT)

if __name__=='__main__':main()

