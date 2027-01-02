"""Check the correlation between Blender and the actual game capture.

python collect.py r1          validates then archives raw images under .godot/testing
python collect.py r1 --show   also publishes a selected round into the comparison page
No edits to any image or project asset.
"""
from pathlib import Path
from itertools import combinations
import argparse, hashlib, json, re, shutil
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
root=here.parents[3]
stage=root/'.godot/testing/d65pm'
assets=stage/'assets/HumanRealtime'
images=stage/'.godot/testing/d65'
ids=[f'{sex}{i:02}' for sex,total in [('F',7),('M',6)] for i in range(1,total+1)]
people=ids+['F00','M00']
poses=['near','street','sunset','lamp','hall']+[f'idle{n}' for n in range(1,8)]+[f'walk{n}' for n in range(8)]+['run','cut','rise','thrust','sweep']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check_image(path,size):
    with Image.open(path) as frame:
        assert frame.size==size,(path,frame.size)
        frame.load()
        assert max(x[1]-x[0] for x in frame.convert('RGB').getextrema())>45,path
    return sha(path)

def compare(path,area):
    def load(i):
        with Image.open(path/(i+'.png')) as pic:
            return np.asarray(pic.convert('RGB').crop(area),dtype='int16')
    rgb={i:load(i) for i in ids}
    groups={}
    for sex in 'FM':
        pairs=[]
        for a,b in combinations([i for i in ids if i.startswith(sex)],2):
            diff=np.abs(rgb[a]-rgb[b]).max(axis=2)
            pairs.append(dict(pair=[a,b],pixels16=int((diff>=16).sum()),sumDelta=int(diff.sum())))
        groups[sex]=sorted(pairs,key=lambda p:p['sumDelta'])
    return groups

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('version')
    ap.add_argument('--show',action='store_true')
    args=ap.parse_args()
    assert re.fullmatch(r'r[0-9]+[a-z]?',args.version)
    art=root/'docs/art/d65'/args.version
    archive=stage/'rounds'/args.version
    archive.mkdir(parents=True,exist_ok=True)
    src=root/'assets/HumanWardrobe/Human-D65.blend'
    check=json.loads((assets/'receipt.json').read_text())
    assert check['blend']==sha(src) and check['glb']==sha(assets/'Human.glb')
    assert check['fixed']['D61Look']==1 and check['fixed']['Hair']==13
    assert len(set(check['heads'].values()))==15
    out=(stage/'out.log').read_text(encoding='utf8')
    assert 'D65 complete 375' in out and not (stage/'err.log').read_text().strip()
    entries=[x.split() for x in out.splitlines() if x.startswith('D65 ') and 'complete' not in x]
    assert [(e[1],e[2]) for e in entries]==[(i,p) for p in poses for i in people]
    for e in entries:
        assert float(e[6])==(.87 if e[2]=='street' else 2.45)
        assert e[7]=={'sunset':'1','lamp':'2'}.get(e[2],'0')
        assert e[3:]==next(o[3:] for o in entries if o[2]==e[2])
    render={}
    for category in ('','angle','side'):
        for i in people:
            path=art/category/(i+'.png')
            render[path.relative_to(art).as_posix()]=check_image(path,(512,512) if category else (600,600))
    captures={}
    for group in poses+['nearTown','streetTown','nearFull','streetFull']:
        count=['F03','M04'] if group.endswith('Full') else people
        size=(1440,840) if group.endswith('Full') else (720,456) if group.endswith('Town') else (
            (436,444) if group in poses[-4:] else (112,112) if group=='street' else (206,212))
        for i in count:
            path=images/group/(i+'.png')
            captures[path.relative_to(images).as_posix()]=check_image(path,size)
    assert len(captures)==409
    for i in people:
        for key,rect in [('near',(257,130,463,342)),('street',(304,188,416,300))]:
            with Image.open(images/key/(i+'.png')) as tile, Image.open(images/(key+'Town')/(i+'.png')) as scene:
                assert tile.tobytes()==scene.crop(rect).tobytes(),(key,i)
    compare_stats={
        'front':compare(art,(130,214,470,485)),
        'near':compare(images/'near',(74,37,132,94)),
        'street':compare(images/'street',(43,41,70,77))}
    for key,data in compare_stats.items():
        print(key,'closest by sum of max-channel deltas',data['F'][0],data['M'][0])
    assert all(g[0]['sumDelta']>0 for g in compare_stats['front'].values())
    for f in [src,assets/'Human.glb',stage/'out.log',assets/'receipt.json',stage/'originals.json']:
        dst=archive/f.name
        if dst.exists():assert sha(dst)==sha(f),f'Frozen version changed {dst}'
        else:shutil.copyfile(f,dst)
    for key,digest in captures.items():
        dst=archive/'plates'/key
        dst.parent.mkdir(exist_ok=True,parents=True)
        if dst.exists():assert sha(dst)==digest,dst
        else:shutil.copyfile(images/key,dst)
    evidence=here/'history'/args.version
    evidence.mkdir(exist_ok=True,parents=True)
    summary=dict(version=args.version,source=check,profiles=json.loads((art/'profiles.json').read_text(encoding='utf8')),
                 comparisons=compare_stats,blenderImages=render,gameImages=captures)
    (evidence/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    shutil.copyfile(stage/'out.log',evidence/'capture.log')
    print(args.version,'Blender',len(render),'Godot',len(captures),check['blend'][:12])
    if args.show:
        (here/'runtime').mkdir(exist_ok=True)
        shutil.copyfile(assets/'Human.glb',here/'runtime/Human.glb')
        shutil.copyfile(assets/'receipt.json',here/'runtime/receipt.json')
        for k in captures:
            dst=here/'plates'/k
            dst.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(archive/'plates'/k,dst)
        info=dict(version=args.version,profiles=summary['profiles'],ids=ids)
        (here/'data.js').write_text('const catalogue='+json.dumps(info,ensure_ascii=False,indent=2)+';\n',encoding='utf8')
        print('Published',args.version)

if __name__=='__main__':
    run()
