"""Read-only verification of the delivered book, reference, Blender views and town footage.
Run with local Python 3 and Pillow from any directory. Does not create or edit images.
"""
from pathlib import Path
from base64 import b64decode
from hashlib import sha256
from PIL import Image
import json, re, sys

if not __debug__:
    raise RuntimeError("Run without -O to keep verification enabled")
base=Path(__file__).resolve().parent
root=base.parents[3]
book=base.parent/'costumes-01'
ref=base.parent/'realtime/people.png'
def digest(file):
    return sha256(file.read_bytes()).hexdigest()
def record(rel):
    return json.loads((base/rel).read_text(encoding='utf8'))
def check(file,sz=None):
    with Image.open(file) as pic:
        pic.load()
        if sz:assert pic.size==sz,(file,pic.size,sz)
        return pic.tobytes()
def source(file):
    with Image.open(file) as im:
        return im.convert('RGBA').tobytes()

concepts=[book/f'W{n:02}.png' for n in range(1,11)]
html=(book/'Review.html').read_bytes()
encoded=re.findall(rb'data:image/png;base64,([A-Za-z0-9+/=]+)',html)
assert sorted(sha256(b64decode(s,validate=True)).hexdigest() for s in encoded)==sorted(map(digest,concepts+[ref]))
for f in concepts:check(f,(1254,1254))
print('Book',len(encoded),'original PNGs')
plates=base/'plates'
check(ref,(624,427))
check(plates/'matched.png',(624,427))
assert source(ref)==source(plates/'matched.png'),'D60 pixel mismatch'
print('D60',624*427,'RGBA pixels equal')
master=digest(root/'assets/HumanWardrobe/Human.blend')
meta=record('plates/appearance.json')
assert master==meta['blend']
assert len(meta['profiles'])==9 and len(meta['looks'])==12 and len(meta['robes'])==10
assert 'Review complete 463' in (plates/'review.log').read_text(encoding='utf8')
imgs={}
for i in range(1,11):
    for sex in 'fm':
        for view in 'front back turn street run sweep thrust night'.split():
            imgs[f'W{i:02}-{sex}-{view}']=(390,262) if view in ('run','sweep','thrust') else (206,212)
for i in range(1,25):
    for view in ('front','back'):imgs[f'H{i:02}-{view}']=(206,212)
for i in range(1,13):imgs[f'Face{i:02}']=(206,212)
for i in range(1,10):
    for view in ('front','back','street'):imgs[f'P{i:02}-{view}']=(206,212)
    for v in range(3):
        for d in range(8):imgs[f'P{i:02}-v{v}d{d}']=(248,248)
assert len(imgs)==463
for name,sz in imgs.items():check(plates/(name+'.png'),sz)
print('Town',len(imgs),'views delivered')
sample=record('roster/appearance.json')
assert sample['blend']==master
assert [int(p['name']) for p in sample['profiles']]==list(range(2720,2744))
choices=json.loads((base/'roster/choices.js').read_text(encoding='utf-8-sig').partition('=')[2])
assert choices==[dict(name=p['name'],options=p['options']) for p in sample['profiles']]
for n in range(1,25):
    for side in ('front','back','street'):
        check(base/'roster'/f'P{n:02}-{side}.png',(206,212))
print('Roster 24 consecutive seeds, 72 views')
adapted=json.loads(re.search(r'const adapted=(\[[0-9, ]+\])',(base/'Review.html').read_text(encoding='utf8')).group(1))
rear={f'H14-0{pin}-back' for pin in range(3)} if 14 in adapted else set()
for group,num in [('tailoring',20),('study',76),('pins',9*len(adapted)+len(rear))]:
    views=record(group+'/manifest.json')
    assert views['sha256']==master and len(views['frames'])==num,group
    for frame in views['frames']:check(base/group/(frame+'.png'))
    if group=='pins':
        assert set(views['frames'])==rear|{f'H{n:02}-{f}{pin}' for n in adapted for f in range(3) for pin in range(3)}
    print('Blender',group,num)
for name,file,count,n in [('turn','Turn.mp4',2160,9),('reel','Wardrobe.mp4',3360,20)]:
    clip=record(name+'.json')
    assert (clip['blend'],clip['glb'])==(master,meta['glb']),name
    assert (clip['frames'],clip['fps'],len(clip['chapters']))==(count,30,n)
    assert digest(base/file)==clip['sha256']
    print(file,count,'frames',n,'chapters',clip['sha256'])
studio=record('studio.json')
assert studio['blend']==master and studio['sha256']==digest(base/'Studio.mp4')
assert studio['frames']==720 and studio['fps']==30 and len(studio['chapters'])==3
print('Studio.mp4',studio['frames'],'frames, 3 actions in two views')
if '--media' not in sys.argv:
    panel=record('panel-check.json')
    assert panel['blend']==master and panel['restored'] and panel['ok']
    assert sorted(panel['adapted'])==sorted(adapted) and len(panel['temporaryHidden'])>=3
    audit=record('seeds.json')
    assert audit['blend']==master and audit['count']>=10000 and audit['sexHairClothes']==480
    print('Blender panel and',audit['count'],'seed selections OK')
    playback=record('playback.json')
    assert playback['blend']==master
    assert {r['id']:r['last'] for r in playback['reports']}=={'movie':112,'turn':72,'studio':24}
    assert all(r['total']==r['duration']*30 for r in playback['reports'])
    print('Edge',playback['browser'],'played all three videos to the end')
    saved=record('persistence.json')
    assert saved['blend']==master and [entry['case'] for entry in saved['sessions']]==list(range(88))
    assert max(entry['maxAbsError'] for entry in saved['sessions'])<1.e-5
    print('Blender',len(saved['sessions']),'session copies reopened')
    paired=record('baseline.json')
    control=record('original-control.json')
    assert paired['source']==master and paired['export']==meta['glb']
    assert paired['original']==control['original']==control['export']==digest(root/'assets/HumanRealtime/Human.glb')
    for mode in ('street','close'):
        for data in (paired,control):
            result=data[mode]
            assert result['tests']==22896==result['identical']+len(result['changes'])
            assert result['changedPixels']==sum(item['pixels'] for item in result['changes'])
            assert result['pixelsAbove1']==sum(item['aboveOne'] for item in result['changes'])
    print('D60 motion checks and R9 control: 2 distances, 22896 poses each')
for link in re.findall(r'(?:href|src)="([^"]+)"',(base/'Review.html').read_text(encoding='utf8').split('<script>')[0]):
    if not link.startswith(('#','http','data:')):assert (base/link.split('#')[0]).is_file(),link
print('Verified',master)
