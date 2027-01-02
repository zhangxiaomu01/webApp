"""Read-only end-to-end check of D65 handoff files. Run without Python -O."""
import json, hashlib, re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
here=Path(__file__).resolve().parent
root=here.parents[3]

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):
    return json.loads(f.read_text(encoding='utf8'))
def same(file,value):
    assert digest(file)==value, file
def target(base,link):
    if not link or link.startswith(('https:','http:','#')):return
    f=base/unquote(link.split('#')[0])
    assert f.exists(),f
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for key,value in attrs:
            if key in ('href','src'):target(here,value)
def main():
    assert __debug__
    cfg=json.loads((here/'data.js').read_text(encoding='utf8').removeprefix('const catalogue=').strip()[:-1])
    ids=cfg['ids']
    assert ids==[f'{s}{i:02}' for s,n in [('F',7),('M',6)] for i in range(1,n+1)]
    rev=cfg['version']
    art=root/'docs/art/d65'
    archive=here/'history'/rev
    summary=read(archive/'summary.json')
    video=read(archive/'motion.json')
    manifest=read(here/'runtime/receipt.json')
    assert summary['source']==manifest
    same(here/'runtime/Human.glb',manifest['glb'])
    same(root/'assets/HumanWardrobe/Human-D65.blend',manifest['blend'])
    same(root/'assets/HumanWardrobe/Human-D61.blend','2ab68ab9291dfccd6a89e925ea4d806c71a76ad5e9cd52c4647cc107037eeb52')
    same(root/'assets/HumanWardrobe/D65.py',digest(art/rev/'D65.py'))
    assert len(set(manifest['heads'].values()))==15
    assert cfg['profiles']==summary['profiles']==read(art/rev/'profiles.json')
    for folder in (here/'history').glob('r*'):
        evidence=read(folder/'summary.json')
        assert evidence['version']==folder.name
        for key,value in evidence['blenderImages'].items():
            same(art/folder.name/key,value)
        assert len(evidence['blenderImages'])==45
        assert len(evidence['gameImages'])==409
        assert 'D65 complete 375' in (folder/'capture.log').read_text(encoding='utf8')
    for key,value in summary['gameImages'].items():
        same(here/'plates'/key,value)
    assert video['model']==manifest['glb'] and video['version']==rev
    same(here/'Walk.mp4',video['mp4'])
    assert video['frames']==300 and video['ids']==ids+['F00','M00']
    assert set(video['inspect'])==set(video['ids'])
    orbit=read(archive/'orbit.json')
    same(here/'Orbit.mp4',orbit['mp4'])
    assert orbit['model_sha256'].lower()==manifest['blend']
    assert orbit['stage']==rev and orbit['completed']==1365
    assert orbit['order']==video['ids']
    assert [p['yaw_deg'] for p in orbit['frames']]==list(range(-90,91,2))
    if (archive/'screen.json').exists():
        display=read(archive/'screen.json')
        assert display['version']==rev and display['model']==manifest['glb']
        for f,key in display['files'].items():same(here/f,key)
        for mode,count in [('orbit',1456),('walk',4800)]:
            assert display[mode]['displayed']==count and not display[mode]['check']
    for id,value in video['inspect'].items():same(here/'plates/inspect'/(id+'.png'),value)
    assert len(list((here/'plates').rglob('*.png')))==424
    for folder in [here,root/'docs/tech/d65',root/'docs/qa/d65',art]:
        for md in folder.rglob('*.md'):
            for path in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
                target(md.parent,path)
    for f in ['Portraits.png','Inspection.png','Heads.png','Town.png']:
        assert (here/f).stat().st_size>10000
    Links().feed((here/'Review.html').read_text(encoding='utf8'))
    print(rev,'verified', manifest['blend'][:10],manifest['glb'][:10],video['mp4'][:10])
    print('15 shapes, 45 portraits per round, 91 angles x15, 424 Godot stills, 300 frames x15, local links OK')
if __name__=='__main__':main()
