"""R3/R4 cross-version walk comparison, independent of the active Blender scene."""
from pathlib import Path
from PIL import Image
import argparse,numpy as np,json
from concurrent.futures import ThreadPoolExecutor
ap=argparse.ArgumentParser()
for k in ('old','new','output'):ap.add_argument(k,type=Path)
args=ap.parse_args()
assert not args.output.exists()
sessions=[args.old,args.new]
meta=[json.loads((s/'motion.json').read_text('utf8')) for s in sessions]
assert meta[0]['ids']==meta[1]['ids']
def check(key):
    def read(s,t):
        with Image.open(s/key/f'{t:03}.png') as image:return np.array(image.convert('RGB'),dtype='int16')
    peaks,counts,off,bounds=[],[],[],[]
    for t in range(300):
        d=np.abs(read(sessions[0],t)-read(sessions[1],t)).max(axis=-1)
        peaks.append(int(d.max()))
        y,x=np.where(d>=16)
        counts.append(int(x.size))
        if x.size:bounds.append([int(x.min()),int(y.min()),int(x.max()),int(y.max())])
        d[146:206,100:220]=0
        off.append(int(d.max()))
    bbox=None if not bounds else [min(a for a,b,c,d in bounds),min(b for a,b,c,d in bounds),max(c for a,b,c,d in bounds),max(d for a,b,c,d in bounds)]
    return key,dict(max_diff=max(peaks),outside_max=max(off),at16_frames=sum(c>0 for c in counts),
                    peak_count=max(counts),first_peak=counts.index(max(counts)),bbox=bbox)
with ThreadPoolExecutor(max_workers=2) as pool:
    cases=dict(pool.map(check,meta[0]['ids']))
args.output.write_text(json.dumps(dict(movies=[j['mp4'] for j in meta],cases=cases),indent=1),'utf8')
print(cases)

