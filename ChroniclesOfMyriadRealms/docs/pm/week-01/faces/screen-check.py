"""Compare the two visible offline browser canvases against native Blender and game frames."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
session=here.parents[3]/'.godot/testing'
receipt=json.loads((here/'runtime/receipt.json').read_text())
tmp=session/'d65pm/display'/receipt['glb'][:10]
cfg=json.loads((here/'data.js').read_text(encoding='utf8').removeprefix('const catalogue=').strip()[:-1])
rev=cfg['version']
where=here/'history'/rev
ids=cfg['ids']+['F00','M00']
pairs=[(ids[k+7],ids[k%7]) for k in range(8)]
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def read(f):
    with Image.open(f) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)
result={'model':receipt['glb'],'version':rev,'files':{name:sha(here/name) for name in [
    'Review.html','review.js','review.css','replay.js','orbit.js','screen-test.cjs','Orbit.mp4','Walk.mp4']}}
for mode in ['orbit','walk']:
    orbit=mode=='orbit'
    n,w,h,gap=(91,600,600,10) if orbit else (300,320,384,20)
    src=session/('d65orbit/'+rev if orbit else 'd65motion/.godot/testing/d65')
    a,b,c,d=(111,208,490,485) if orbit else (106,142,214,205)
    discrepancies=[]
    all_errors=[]
    for t in range(n):
        name=f'{t:03}.png'
        ref=[read(src/id/name) for id in ids]
        faces=np.stack([frame[b:d,a:c].astype('float32') for frame in ref])
        for l,r in pairs:
            screen=read(tmp/mode/(l+'-'+r)/name)
            assert screen.shape==(h,2*w+gap,3)
            for id,x in [(l,0),(r,w+gap)]:
                view=screen[:,x:x+w]
                expected=ids.index(id)
                mae=float(np.abs(view-ref[expected]).mean())
                all_errors.append(mae)
                score=np.square(faces-view[b:d,a:c]).mean(axis=(1,2,3))
                closest=int(np.argmin(score))
                if expected!=closest or mae>3:
                    if len(discrepancies)<10:print('inspect',mode,l,r,id,t,mae,ids[closest],flush=True)
                    discrepancies.append(dict(pair=[l,r],expected=id,nearest=ids[closest],index=t,mae=mae))
    result[mode]={'sources':len(ids)*n,'displayed':len(all_errors),'pairs':pairs,
                  'meanAbsoluteErrorMedian':float(np.median(all_errors)),
                  'meanAbsoluteErrorMax':max(all_errors),'check':discrepancies}
    print(mode,len(all_errors),'views',len(discrepancies),'flagged',max(all_errors),flush=True)
(tmp/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
if not any(result[m]['check'] for m in ['orbit','walk']):
    (where/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
else:
    raise ValueError('review display differences in '+str(tmp/'screen.json'))
