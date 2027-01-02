"""D59. Cross-check the offline review document, PNG originals and D58 IDs."""
from pathlib import Path
from hashlib import sha256
from base64 import b64decode
from ast import literal_eval
import json
from PIL import Image


def check():
    week = Path(__file__).resolve().parents[3] / 'docs/pm/week-01'
    art = week / 'costumes-01'
    spec = (week / 'character-options/README.md').read_text('utf-8')
    raw = (art / 'Review.html').read_bytes()
    html = raw.decode('utf-8')
    prefix, src = html.split('const src=', 1)
    rows = literal_eval(prefix.split('const rows=', 1)[1].strip())
    sources, offset = json.JSONDecoder().raw_decode(src)
    anchor=prefix.split('src="data:image/png;base64,',1)[1].split('"',1)[0]
    ref=(week/'realtime/people.png').read_bytes()
    assert b64decode(anchor,validate=True)==ref
    assert html.count('data:image/png;base64,')==11
    print('PASS people.png exact embedded PNG',len(ref),sha256(ref).hexdigest())
    prefix=prefix.replace('data:image/png;base64,'+anchor,'__ANCHOR__')
    assert prefix + 'const src=__IMAGES__' + src[offset:] == (art / 'book.html.in').read_bytes().decode('utf-8')
    assert len(rows) == len(sources) == len(set(sources)) == 10
    names = '月白 青玉 墨梅 逐风 藏夜 松岭 青囊 听雨 镇关 渡川'.split()
    print('Review.html', len(raw), sha256(raw).hexdigest())
    print('ID / name / dimensions / height at 71px / bytes / SHA-256')
    for i, ((name, kind, description), data) in enumerate(zip(rows, sources)):
        key = f'W{i+1:02}'
        assert names[i] == name and f'| {key} | {name} · {kind} |' in spec and description, key
        tag, text = data.split(',', 1)
        png = art / (key + '.png')
        original = png.read_bytes()
        assert tag == 'data:image/png;base64' and b64decode(text, validate=True) == original, key
        with Image.open(png) as image:
            assert image.format == 'PNG'
            image.verify()
        with Image.open(png) as image:
            # Dark figure silhouette on paper. Includes contact shadow if dark enough.
            w, h = image.size
            mask = image.convert('L').point(lambda v: 255 if v < 153 else 0)
            heights = []
            for part in (0, 1):
                x0, y0, x1, y1 = mask.crop((part*w//2, 0, (part+1)*w//2, h)).getbbox()
                assert x0/w > .04 and x1/w < .46 and y0/h > .062 and y1/h < .938, key
                heights.append(f'{(y1-y0)*71/h:.1f}')
            print(key, name, f'{w}x{h}', '/'.join(heights), len(original), sha256(original).hexdigest())
    print('PASS 10 unique PNGs in order, sources and template match, D58 labels match')
    shots = week / 'realtime'
    with Image.open(shots/'people.png') as grid:
        assert grid.size == (624, 427)
        for i,name in enumerate(('close','jade','plum','male-white','male','plum-male')):
            col,row=i%3,i//3
            x,y=208*col+104,214*row+108
            u,v=721-col,390-row
            with Image.open(shots/(name+'.png')) as source:
                a=grid.crop((x-50,y-80,x+50,y+76)).convert('RGB')
                b=source.crop((u-50,v-80,u+50,v+76)).convert('RGB')
                assert a.tobytes()==b.tobytes(), name
                print('PASS people.png',i+1,name,'100x156',sha256(a.tobytes()).hexdigest())


if __name__ == '__main__':
    check()
