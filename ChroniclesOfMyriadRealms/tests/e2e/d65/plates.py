"""Score same-sex D65 stills only to identify close pairs for visual review.
Requires Pillow and NumPy. No generated plates are edited.
"""
import argparse,hashlib,itertools,json
from pathlib import Path
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[3]
ap=argparse.ArgumentParser()
ap.add_argument('version')
ap.add_argument('output',type=Path)
ap.add_argument('--extra',action='append',default=[],help='group=folder containing F01.png ... M06.png')
args=ap.parse_args()
assert not args.output.exists() and args.output.resolve().is_relative_to(root)
inputs={'front':root/'docs/art/d65'/args.version}
for name in ('angle','side'):inputs[name]=root/'docs/art/d65'/args.version/name
for extra in args.extra:
    name,path=extra.split('=',1)
    inputs[name]=Path(path)
report=dict(version=args.version,groups={},files={})
for view,folder in inputs.items():
    for sex,count in [('F',7),('M',6)]:
        pictures={}
        for i in range(1,count+1):
            key=f'{sex}{i:02}'
            path=folder/f'{key}.png'
            report['files'][f'{view}/{key}']=hashlib.sha256(path.read_bytes()).hexdigest()
            with Image.open(path) as im:
                arr=np.array(im.convert('RGBA'),np.int32)
                pictures[key]=(arr[:,:,:3]*arr[:,:,3:]+(255-arr[:,:,3:])*240+127)//255
        assert len({a.shape for a in pictures.values()})==1
        pairwise=[]
        overall=None
        for a,b in itertools.combinations(pictures,2):
            delta=np.max(np.abs(pictures[a]-pictures[b]),axis=2)
            overall=np.maximum(overall,delta) if overall is not None else delta
            pairwise.append([a,b,int(np.sum(delta>=16)),int(np.sum(delta>=48)),int(np.sum(delta)),int(delta.max())])
        region=np.nonzero(overall>=16)
        bounds=[int(np.min(region[1])),int(np.min(region[0])),int(np.max(region[1])),int(np.max(region[0]))] if region[0].size else []
        pairwise.sort(key=lambda r:(r[2],r[4]))
        report['groups'][view+sex]=dict(resolution=list(overall.shape[::-1]),bounds=bounds,pairs=pairwise)
        print(view,sex,bounds,pairwise[:3])
report['columns']=['face a','face b','pixels with maximum absolute RGB difference >=16','>=48','sum of per-pixel maximum','peak']
args.output.write_text(json.dumps(report,separators=(',',':')),'utf8')
