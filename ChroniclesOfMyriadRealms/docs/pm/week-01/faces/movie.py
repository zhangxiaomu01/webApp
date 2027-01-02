"""Validate and mux the native Godot takes without retiming, tweening or resampling.
Run after the separate --motion capture. All clips are 10 s at 30 fps.
"""
from pathlib import Path
import hashlib, json, subprocess, shutil
import imageio_ffmpeg as ff
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
session=here.parents[3]/'.godot/testing/d65motion'
raw=session/'.godot/testing/d65'
config=json.loads((here/'data.js').read_text(encoding='utf8').removeprefix('const catalogue=').strip()[:-1])
roster=config['ids']+['F00','M00']
revision=config['version']
evidence=here/'history'/revision
manifest=json.loads((session/'assets/HumanRealtime/receipt.json').read_text())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
assert manifest==json.loads((here/'runtime/receipt.json').read_text())
assert manifest['glb']==sha(session/'assets/HumanRealtime/Human.glb')
assert manifest['glb']==sha(here/'runtime/Human.glb')
raw_log=(session/'out.log').read_text(encoding='utf8')
assert 'D65 replay complete 15' in raw_log
assert not (session/'err.log').read_text().strip()
rows=[line.split() for line in raw_log.splitlines() if line.startswith('Replay ')]
assert len(rows)==300*15
hist={}
for k,id in enumerate(roster):
    data=rows[300*k:300*(k+1)]
    assert [(r[1],r[2]) for r in data]==[(id,str(t)) for t in range(300)]
    assert all(r[3:]==rows[t][3:] for t,r in enumerate(data)),id
    assert {r[4] for r in data}==set('01267')
    assert sum(r[3]=='1' for r in data)==66
    frames=sorted((raw/id).glob('*.png'))
    assert len(frames)==300
    hashes=[sha(p) for p in frames]
    hist[id]=dict(distinct=len(set(hashes)),sequence=hashlib.sha256(''.join(hashes).encode()).hexdigest())
    assert hist[id]['distinct']>=150,(id,hist[id])
    with Image.open(frames[0]) as f:
        assert f.size==(320,384)
    shots=here/'plates'/'inspect'
    shots.mkdir(exist_ok=True)
    shutil.copyfile(frames[0],shots/(id+'.png'))
# Check for non-facial drift. Same transforms, camera, walking route and lighting
# should yield identical backgrounds, legs and feet for each sex throughout.
support={}
for sex in 'FM':
    group=[key for key in roster if key.startswith(sex)]
    def pixels(i,t):
        with Image.open(raw/i/f'{t:03}.png') as f:
            return np.asarray(f.convert('RGB'),dtype='int16')
    bounds=[]
    for t in range(300):
        anchor=pixels(group[0],t)
        delta=np.zeros((384,320),dtype=bool)
        for id in group[1:]:
            delta |= (np.abs(pixels(id,t)-anchor).max(axis=-1)>=16)
        y,x=np.where(delta)
        if x.size:
            bounds.append([int(x.min()),int(y.min()),int(x.max()),int(y.max())])
    assert len(bounds)>290,len(bounds)
    support[sex]=dict(changedFrames=len(bounds),xMin=min(a for a,b,c,d in bounds),
                      yMin=min(b for a,b,c,d in bounds),xMax=max(c for a,b,c,d in bounds),
                      yMax=max(d for a,b,c,d in bounds))
    print(sex,support[sex],flush=True)
out=session/'Walk.mp4'
args=[ff.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y']
for id in roster:
    args+=['-threads','1','-framerate','30','-i',str(raw/id/'%03d.png')]
layout='|'.join(f'{320*(k%5)}_{384*(k//5)}' for k in range(15))
args+=['-filter_complex','xstack=inputs=15:layout='+layout,
       '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','12','-preset','fast',
       '-threads','6','-g','15','-movflags','+faststart',str(out)]
subprocess.run(args,check=True)
frames=ff.read_frames(str(out))
header=next(frames)
assert header['fps']==30 and header['size']==(1600,1152)
count=0
for t,buffer in enumerate(frames):
    count+=1
    if t not in [0,49,69,119,155,211,299]:continue
    pic=np.frombuffer(buffer,dtype=np.uint8).reshape(1152,1600,3)
    for k,id in enumerate(roster):
        x,y=320*(k%5),384*(k//5)
        cropped=pic[y:y+384,x:x+320].astype('int16')
        assert np.abs(cropped-pixels(id,t)).mean()<4.0,(id,t)
assert count==300
shutil.copyfile(out,here/'Walk.mp4')
report=dict(version=revision,model=manifest['glb'],mp4=sha(out),ids=roster,tiles=[5,3],
           tileSize=[320,384],frames=count,framesPerSecond=30,perActor=hist,
           regionComparedToFirstIncludingControls=support,
           inspect={i:sha(shots/(i+'.png')) for i in roster})
(evidence/'motion.json').write_text(json.dumps(report,indent=2)+'\n')
print(revision,report['mp4'],out.stat().st_size)
