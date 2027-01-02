"""Check D65 91-angle raw rotations and synchronized playback by re-decoding MP4."""
from pathlib import Path
import sys,argparse,io,hashlib,json
from PIL import Image
import numpy as np
import imageio_ffmpeg as ff

ap=argparse.ArgumentParser()
ap.add_argument('session',type=Path)
ap.add_argument('output',type=Path)
args=ap.parse_args()
s=args.session
assert not args.output.exists()
root=Path(__file__).resolve().parents[3]
sha=lambda data:hashlib.sha256(data).hexdigest()
read=lambda path: json.loads(path.read_text('utf8'))
settings=read(s/'manifest.json')
v=settings['stage']
report=read(root/'docs/pm/week-01/faces/history'/v/'orbit.json')
art=root/'docs/art/d65'/v
model=read(root/'docs/qa/d65'/v/'model.json')
assert settings['complete'] and settings['completed']==1365 and settings['camera']['pitch_deg']==20
assert settings['camera']['ortho_scale']==1.98 and settings['action']=='Idle' and settings['frame']==0
assert settings['model_sha256'].lower()==model['model']
assert all(model['controls'][k]==val for k,val in settings['fixed'].items())
assert [(f['index'],f['yaw_deg'],f['file']) for f in settings['frames']]==[(t,2*t-90,f'{t:03}.png')for t in range(91)]
names=['F0'+str(i)for i in range(1,8)]+['M0'+str(i)for i in range(1,7)]+['F00','M00']
assert names==settings['order']==report['order']
assert sha((s/'Orbit.mp4').read_bytes())==report['mp4'].lower()
video=ff.read_frames(str(s/'Orbit.mp4'),output_params=['-threads','2'])
header=next(video)
assert header['size']==(3000,1800) and header['fps']==20
mislabeled=[]
decoded_grids=[]
source_grids=[]
mae=[]
prev=None
movement=[]
areas=[]
centers=[]
for t,data in enumerate(video):
    tile=np.frombuffer(data,np.uint8).reshape(3,600,5,600,3).transpose(0,2,1,3,4).reshape(15,600,600,3)
    src=[]
    for i,key in enumerate(names):
        name=f'{t:03}.png'
        blob=(s/key/name).read_bytes()
        assert sha(blob)==settings['rendered'][key][name].lower()==report['rendered'][key][name].lower()
        with Image.open(io.BytesIO(blob)) as image:
            assert image.size==(600,600)
            frame=np.asarray(image.convert('RGB'))
            if t==45:
                with Image.open(art/(key+'.png')) as front:
                    assert np.array_equal(frame,np.asarray(front.convert('RGB')))
            src.append(frame)
    src=np.stack(src)
    mae.append(np.abs(tile.astype('int16')-src).mean(axis=(1,2,3)))
    # Local area includes both profiles, eyes and chin. Two-pixel grid keeps RGB match affordable.
    crop=(slice(None),slice(288,490,2),slice(144,456,2))
    a=src[crop].astype('float64').reshape(15,-1)
    b=tile[crop].astype('float64').reshape(15,-1)
    source_grids.append(src[:,288:490:6,144:456:6].copy())
    decoded_grids.append(tile[:,288:490:6,144:456:6].copy())
    score=(a*a).sum(axis=1)[None,:]-2*b@a.T
    for i,j in enumerate(np.argmin(score,axis=1)):
        if i!=j:mislabeled.append([t,names[i],names[j]])
    detail=src[:,288:490,144:456].astype('int16')
    if prev is not None:
        movement.append(np.abs(detail-prev).mean(axis=(1,2,3)))
    prev=detail
    r,g,b=detail.transpose(3,0,1,2)
    mask=(r>175)&(r-g>22)&(g-b>12)
    area=mask.sum(axis=(1,2))
    assert area.min()>0
    areas.append(area)
    centers.append((mask.sum(axis=1)*(np.arange(312)+144)).sum(axis=1)/area)
    if t%15==0: print('verified',t,flush=True)
assert t==90
mae=np.array(mae)
movement=np.array(movement)
areas=np.array(areas)
centers=np.array(centers)
def loc(arr,ix):
    return [round(float(arr[ix]),4),2*int(ix)-90]
summary={}
wrong_angle=[]
for i,key in enumerate(names):
    original=np.stack([frame[i] for frame in source_grids]).astype('float64').reshape(91,-1)
    decoded=np.stack([frame[i] for frame in decoded_grids]).astype('float64').reshape(91,-1)
    angles=(original*original).sum(axis=1)[None,:]-2*decoded@original.T
    for t,j in enumerate(np.argmin(angles,axis=1)):
        if t!=j:wrong_angle.append([key,t,int(j)])
    skin=areas[:,i]
    shift=np.diff(centers[:,i])
    delta=movement[:,i]
    summary[key]=dict(centers=[round(float(centers[t,i]),1) for t in (0,45,90)],
                      colorMin=loc(skin,skin.argmin()),maxShift=loc(shift,abs(shift).argmax()),
                      minChange=loc(delta,delta.argmin()),maxChange=loc(delta,delta.argmax()))
    assert centers[0,i]>centers[45,i]>centers[90,i]
    assert delta.min()>0
assert mae.max()<4
result=dict(source=model['model'],movie=report['mp4'],revision=v,order=names,frames=91,
            nearest_angle_mismatches=wrong_angle,
            nearest_identity_mismatches=mislabeled,geometry=[3000,1800],fps=20,
            mae=[float(mae.min()),float(np.median(mae)),float(mae.max())],
            note='second element is yaw (degrees), for differences first of the two angles',
            cases=summary)
args.output.write_text(json.dumps(result,indent=1),'utf8')
print('mae',result['mae'],'mismatches',mislabeled[:10])

