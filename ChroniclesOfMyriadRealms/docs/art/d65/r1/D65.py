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
    '圆润': (.047,.012,.007,(.1093,.1254,.1676,.2154,.2654,.3129,.3487,.3708,.3821,.3930)),
    '鹅蛋': (.010,.003,.001,(.092,.105,.140,.183,.229,.273,.313,.349,.376,.393)),
    '短圆': (.084,.016,.021,(.132,.148,.197,.247,.292,.333,.360,.376,.383,.393)),
    '柔方': (.031,.010,.004,(.140,.165,.217,.266,.310,.339,.354,.362,.374,.393)),
    '清秀长': (-.042,.009,-.013,(.078,.090,.130,.174,.216,.261,.307,.351,.378,.390)),
    '饱满': (.017,.030,.002,(.117,.133,.176,.227,.285,.339,.382,.402,.404,.399)),
    '娇小': (.068,-.004,.017,(.096,.111,.153,.191,.231,.271,.309,.351,.377,.390))
}
MALE={
    '圆润': (.087,.008,.023,(.121,.140,.182,.226,.270,.308,.336,.357,.374,.390)),
    '清秀': (.044,.001,.012,(.103,.119,.158,.197,.239,.277,.308,.335,.366,.390)),
    '方正': (.069,.014,.014,(.170,.194,.241,.291,.327,.346,.355,.361,.370,.390)),
    '国字': (.005,.025,.001,(.168,.194,.237,.298,.338,.361,.374,.379,.385,.390)),
    '清瘦长': (-.024,.005,-.012,(.103,.119,.155,.191,.222,.254,.283,.315,.352,.385)),
    '宽厚': (.039,.030,.010,(.144,.162,.210,.264,.315,.357,.382,.390,.398,.398))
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

def model(mesh,xyz,sex,params):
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
            offset=.001+.35*(-d-(.379 if sex else .376))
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
        shape=model(mesh,xyz,sex,profile)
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

