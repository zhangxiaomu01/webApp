"""Measure the D69 white-robe hero in the fixed 1440x840 game captures."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
import numpy as np

areas=dict(bun=(700,210,40,15), cheek=(713,301,14,8),
           brow=(704,288,4,1), pupil=(706,296,4,4), jade=(718,236,4,4),
           wrist=(720,365,3,4), sleeve=(686,348,19,15), collar=(714,323,12,11),
           belt=(698,380,40,14))

def measure(folder):
    rows=[]
    for i in range(2,8):
        p=folder/f'tint-{i}.png'
        a=np.asarray(Image.open(p).convert('RGB')).astype('int16')
        assert a.shape==(840,1440,3)
        if i==2:original=a
        data={}
        for k,(x,y,w,h) in areas.items():
            tile=a[y:y+h,x:x+w]
            d=np.abs(tile-original[y:y+h,x:x+w])
            data[k]=dict(median='#%02X%02X%02X'%tuple(np.median(tile,axis=(0,1)).astype('int')),
                         maxChange=int(d.max()))
        rows.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),regions=data))
    return dict(rectangles_xywh=areas,frames=rows)

if __name__=='__main__':
    folder=Path(sys.argv[1])
    out=Path(sys.argv[2])
    assert not out.exists()
    print('Saving',out)
    out.write_text(json.dumps(measure(folder),indent=1),'utf8')

