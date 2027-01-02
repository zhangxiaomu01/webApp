"""Verify the fixed Blender orbit and pack full 600 px frames for paired viewing."""
import hashlib,json,shutil,subprocess
from pathlib import Path
import imageio_ffmpeg as ff
from PIL import Image
import numpy as np

here=Path(__file__).resolve().parent
root=here.parents[3]
cfg=json.loads((here/'data.js').read_text(encoding='utf8').removeprefix('const catalogue=').strip()[:-1])
revision=cfg['version']
tmp=root/'.godot/testing/d65orbit'/revision
proof=here/'history'/revision
art=root/'docs/art/d65'/revision
report=json.loads((tmp/'manifest.json').read_text(encoding='utf8'))
source=json.loads((here/'runtime/receipt.json').read_text(encoding='utf8'))
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def pixels(f):
    with Image.open(f) as image:
        assert image.size==(600,600)
        return np.asarray(image.convert('RGB'),dtype='int16')
assert report['stage']==revision
assert report['model_sha256'].lower()==source['blend']==sha(root/'assets/HumanWardrobe/Human-D65.blend')
assert report['complete'] and report['completed']==1365
assert report['order']==cfg['ids']+['F00','M00']
assert report['camera']['pitch_deg']==20 and report['action']=='Idle' and report['frame']==0
assert [r['yaw_deg'] for r in report['frames']]==list(range(-90,91,2))
for k,v in report['fixed'].items():assert v==source['fixed'][k],k
for name in report['order']:
    for t in range(91):
        f=tmp/name/f'{t:03}.png'
        assert sha(f)==report['rendered'][name][f.name].lower(),f
    front=pixels(art/(name+'.png'))
    assert np.array_equal(pixels(tmp/name/'045.png'),front),name
print('verified 1365 renders and 15 pixel-exact fronts',flush=True)
out=tmp/'Orbit.mp4'
args=[ff.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y']
for name in report['order']:
    args+=['-threads','1','-framerate','20','-i',str(tmp/name/'%03d.png')]
layout='|'.join(f'{600*(k%5)}_{600*(k//5)}' for k in range(15))
args+=['-filter_complex','xstack=inputs=15:layout='+layout,
       '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','13','-preset','fast',
       '-threads','6','-g','5','-bf','0','-movflags','+faststart',str(out)]
subprocess.run(args,check=True)
frames=ff.read_frames(str(out))
header=next(frames)
assert header['fps']==20 and header['size']==(3000,1800)
errors=[]
for t,buffer in enumerate(frames):
    pic=np.frombuffer(buffer,dtype=np.uint8).reshape(1800,3000,3)
    for k,name in enumerate(report['order']):
        x,y=600*(k%5),600*(k//5)
        err=np.abs(pic[y:y+600,x:x+600].astype('int16')-pixels(tmp/name/f'{t:03}.png')).mean()
        assert err<4.0,(name,t,err)
        errors.append(float(err))
assert len(errors)==1365
report.update(mp4=sha(out),fps=20,maximumMeanRGBError=max(errors))
shutil.copyfile(out,here/'Orbit.mp4')
(proof/'orbit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print(report['mp4'],out.stat().st_size,report['maximumMeanRGBError'])
