"""Read-only validation for the v2 regional artwork. No pixels are changed."""
from pathlib import Path
from PIL import Image
import json

here=Path(__file__).resolve().parent
root=here.parents[2]/'assets'/'region'
sheets={
 'forest':12,'cliffs':12,'waterside':12,'transition':12,'bankdetail':7,
 'hero_hd':16,'folk':16,'folk_a':20,'folk_b':20,'folk_ns_a':20,'folk_ns_b':20,'folk_rest':20
}
ground={'grass_hd','water_hd','field_hd','dirt_hd','ditch_hd'}

for name in sorted(sheets.keys()|ground):
    assert (here/(name+'.txt')).read_text('utf8').strip()
    with Image.open(root/(name+'.png')) as im:
        assert im.format=='PNG'
        if name in ground:
            assert im.width==im.height==1254
            im.verify()
            continue
        assert im.mode=='RGBA'
        boxes=json.loads((root/(name+'.json')).read_text('utf8'))
        assert len(boxes)==sheets[name]
        for i,(x,y,w,h) in enumerate(boxes):
            assert 0<=x<x+w<=im.width and 0<=y<y+h<=im.height,(name,i)
            assert any(im.getpixel((a,b))[3]>80 for a in range(x,x+w,3) for b in range(y,y+h,3)), (name,i)
print(f'{len(sheets)} atlases, {sum(sheets.values())} source rectangles, {len(ground)} surfaces validated')
