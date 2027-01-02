"""Read the PM plates without touching them. Quantify how many pixels can separate two looks."""
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import json,sys
import numpy as np
from PIL import Image

folder=Path(__file__).resolve().parent
plates=folder.parents[2]/'.godot/testing/d61pm/.godot/testing/d57'
out=folder/sys.argv[1]
assert out.resolve().parent==folder and not out.exists()
def pixels(files):
    images=[]
    for path in files:
        raw=path.read_bytes()
        report['files'][path.name]=sha256(raw).hexdigest()
        with Image.open(path) as im:
            images.append(np.asarray(im.convert('RGB'),dtype=np.int16))
    return images
report={'files':{},'groups':{}}
for name in ('front','forehead','street','turn','side','night','walk','art'):
    for sex in range(2):
        if name=='art':paths=[folder.parents[2]/'docs/art/d61'/f'{"FM"[sex]}{i}.png' for i in range(5)]
        else:paths=[plates/f'{name}-{sex}-{i}.png' for i in range(5)]
        images=pixels(paths)
        d={}
        union=np.zeros(images[0].shape[:2],bool)
        for a,b in combinations(range(5),2):
            diff=np.abs(images[b]-images[a]).max(axis=-1)
            union|=diff>0
            d[str(a)+str(b)]=[int((diff>0).sum()),int((diff>=16).sum()),int((diff>=48).sum()),int(diff.max())]
        if union.any():
            ys,xs=np.where(union)
            box=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
        else:box=[]
        report['groups'][name+str(sex)]={'width':union.shape[1],'height':union.shape[0],'bbox':box,'pairs':d}
        print(name,sex,box,'most similar',min((v[1],k,v) for k,v in d.items() if k[0]!='0'))
report['legend']=['any change','max RGB delta >=16','max RGB delta >=48','peak channel delta']
out.write_text(json.dumps(report,separators=(',',':')),'utf8')
