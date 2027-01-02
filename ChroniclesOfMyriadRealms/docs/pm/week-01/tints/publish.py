"""Validate Godot captures of the three D69 subjects. Keep original PNG bytes."""
from pathlib import Path
from PIL import Image
import numpy as np
import json,shutil,hashlib,re

here=Path(__file__).resolve().parent
root=here.parents[3]
stage=root/'.godot/testing/d69pm/live/photo'
out=here/'pictures'
sources=json.loads((stage/'album-source.json').read_text())
for rel,expected in sources.items():
    assert hashlib.sha256((root/'.godot/testing/d69tech/live'/rel).read_bytes()).hexdigest()==expected,rel
pair=json.loads((stage/'pair.json').read_text(encoding='utf8'))
assert [p['name'] for p in pair]==['顾棠松','白如风']
assert all('H12' in p['Code'] and 'W10' in p['Code'] for p in pair)
def path(m,h,s,b):
    return stage/f'{m}-{h}-{s}-{b}.png'
def frame(m,h,s,b):
    with Image.open(path(m,h,s,b)) as im:
        assert im.size==(280,462) and im.mode=='RGBA'
        return np.asarray(im).astype(np.int16)
def diff(a,b):
    return np.abs(a-b).max(axis=2)
for m in range(3):
    for d in range(2):
        ref=frame(m,0,0,d)
        assert (ref[:,:,3]>127).sum()>12000
        if m:
            with Image.open(here.parent/'crowd/images'/f"p1-{pair[m-1]['Person']:02}-{d}.png") as im:
                assert diff(ref,np.asarray(im)).max()<=2,'D67 base colour drift'
        mixed=frame(m,5,4,d)-frame(m,0,4,d)-frame(m,5,0,d)+ref
        assert np.abs(mixed).max()<=3,'combined hair and skin differ from independent passes'

        for h in range(6):
            for s in range(5):
                subject=frame(m,h,s,d)
                assert np.array_equal(ref[:,:,3],subject[:,:,3]),(m,h,s,d)
                if h:assert (diff(subject,frame(m,0,s,d))>5).sum()>500,(m,h,s,d)
                if s and not d:assert (diff(subject,frame(m,h,0,d))>5).sum()>300,(m,h,s,d)
out.mkdir(exist_ok=True)
for m in range(3):
    for h in range(6):
        for s in range(5):
            for d in range(2):
                f=path(m,h,s,d)
                shutil.copyfile(f,out/f.name)
stats={}
for mode in ['original','tinted']:
    a,b=[frame(i+1,p['Hair'] if mode=='tinted' else 0,p['Skin'] if mode=='tinted' else 0,1) for i,p in enumerate(pair)]
    stats[mode]=int((diff(a,b)>12).sum())
print('Pixels with difference >12 in one or more channels, back view',stats)
colors=re.findall(r'new\("([^"]+)","([0-9a-fA-F]{6})",',(root/'docs/tech/d69/Pigment.cs.txt').read_text(encoding='utf8'))
assert len(colors)==11
(here/'pair.js').write_text('const pair='+json.dumps(pair,ensure_ascii=False)+';\nconst palettes='+json.dumps(colors,ensure_ascii=False)+';\n',encoding='utf8')
(here/'capture.json').write_text(json.dumps({'changes':stats,'inputs':sources},indent=2)+'\n',encoding='utf8')
