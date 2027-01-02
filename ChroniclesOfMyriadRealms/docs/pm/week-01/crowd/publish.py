"""Verify PM camera output before publishing offline figures and the silent film."""
from pathlib import Path
import hashlib, json, shutil, sys
from PIL import Image

here=Path(__file__).resolve().parent
root=here.parents[3]
src=root/'.godot/testing/d67pm/live/photo'
dest=here/'images'
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
stills=src/'album-source.json'
sources=json.loads(stills.read_text())
model=sources['assets/HumanCrowd/Human.glb']
if '--draft' not in sys.argv:
    assert model==sha(root/'assets/HumanCrowd/Human.glb')
    for f in (root/'docs/tech/d67').glob('*.cs.txt'):
        assert sha(f)==sources['src/'+f.stem],f.name
else:
    print('DRAFT. Rebuild with approved sources before release.')
    assert '--movie' not in sys.argv
data=json.loads((src/'album.json').read_text(encoding='utf8'))
assert data['world']==1701 and len(data['people'])==128 and len(data['views'])==14
data['model']=model
files={}
def check(stem,size):
    f=src/(stem+'.png')
    with Image.open(f) as im:
        assert im.size==size,f
        if size[0]==280:
            x,y,w,h=im.getchannel('A').getbbox()
            assert 0<x<w<280 and 0<y<h<462 and h-y>235,(f,x,y,w,h)
        im.load()
    files[f]=sha(f)
    return files[f]
baseline={}
anchors={}
for v in range(2):
    group=[p for p in data['people'] if p['variant']==v]
    assert len(group)==len(set(p['code'] for p in group))==len(set(p['id'] for p in group))==64
    assert len(set(p['code'].split(' ')[0] for p in group))==52
    for key,n in [('hair',20),('robe',10),('brow',4)]:
        assert {p[key] for p in group}==set(range(1,n+1))
    assert len({(p['male'],p['face']) for p in group})==13
    assert {p['hair'] for p in group[:20]}==set(range(1,21))
    fronts=set()
    for slot,p in enumerate(group):
        assert slot==p['slot']
        who=tuple(p[k] for k in ('id','name','job','age','taste','male'))
        assert baseline.setdefault(slot,who)==who
        front,back=[check(f'p{v}-{slot:02}-{direction}',(280,462)) for direction in (0,1)]
        assert front!=back and front not in fronts
        fronts.add(front)
    for scene in data['views']:
        if scene['variant']!=v:continue
        key=scene['key']
        assert scene['seed']==1701+v
        assert scene['points'] and anchors.setdefault(key,scene['points'])==scene['points']
        for pt in scene['points']:assert pt['id']==group[pt['slot']]['id']
        check(f'{key}-{v}',(1440,840))
assert len(files)==270 and len(anchors)==7
assert all(a['code']!=b['code'] for a,b in zip(data['people'],data['people'][64:]))
assert not any('BORDER' in s for s in (src.parent/'album.log').read_text(encoding='utf8').splitlines())
print('Coverage OK:',model[:12],len(files),'pictures;',len({p['slot'] for pts in anchors.values() for p in pts}),'different residents on camera')
if '--movie' in sys.argv:
    import imageio_ffmpeg
    assert sha(stills)==sha(src/'movie-source.json')
    clip=src/'Street.mp4'
    assert 'D67 street complete 522' in (src.parent/'movie.log').read_text(encoding='utf8')
    frames,seconds=imageio_ffmpeg.count_frames_and_secs(str(clip))
    assert frames==522 and abs(seconds-17.4)<.08
    shutil.copyfile(clip,here/clip.name)
dest.mkdir(exist_ok=True)
for f in files:shutil.copyfile(f,dest/f.name)
(here/'book.js').write_text('const book='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
shutil.copyfile(stills,here/'sources.json')
