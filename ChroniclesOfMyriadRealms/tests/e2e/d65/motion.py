"""Independent D65 take verification against raw 30 Hz PNGs and 15-up MP4.
Pass a pinned session containing F01/000.png..M00/299.png, inspect/, motion.json,
Walk.mp4, receipt.json, Human.glb, out.log and err.log. Writes statistics only.
"""
from pathlib import Path
import argparse,itertools,json,hashlib,re,io
from collections import Counter
import numpy as np
from PIL import Image
import imageio_ffmpeg as ff

parser=argparse.ArgumentParser()
parser.add_argument('session',type=Path)
parser.add_argument('output',type=Path)
p=parser.parse_args()
s=p.session
assert not p.output.exists()
sha=lambda data:hashlib.sha256(data).hexdigest()
read=lambda name:json.loads((s/name).read_text('utf8'))
meta=read('motion.json')
model=read('receipt.json')
names=['F0'+str(i) for i in range(1,8)]+['M0'+str(i) for i in range(1,7)]+['F00','M00']
assert names==meta['ids']
assert meta['model']==model['glb']==sha((s/'Human.glb').read_bytes())
assert meta['mp4']==sha((s/'Walk.mp4').read_bytes())
assert not (s/'err.log').read_text().strip()
log=(s/'out.log').read_text('utf8')
assert 'D65 replay complete 15' in log
rows=[line.split() for line in log.splitlines() if line.startswith('Replay ')]
assert len(rows)==4500
paths={}
for i,key in enumerate(names):
    paths[key]=sorted((s/key).glob('*.png'))
    assert [f.name for f in paths[key]]==[f'{j:03}.png' for j in range(300)]
    for t in range(300):
        line=rows[i*300+t]
        assert line[1:3]==[key,str(t)]
        assert line[3:]==rows[t][3:] and abs(float(line[-1])-t/30)<.00051
    assert sha((s/'inspect'/(key+'.png')).read_bytes())==sha(paths[key][0].read_bytes())==meta['inspect'][key]
ref=rows[:300]
clips=[int(line[3]) for line in ref]
heading=[int(line[4]) for line in ref]
x=[float(line[5][1:-1]) for line in ref]
assert x[0]==x[-1] and set(line[6] for line in ref)=={'1782)'}
walking=[t for t in range(300) if clips[t]]
assert walking==list(range(55,88))+list(range(146,179))
assert all(x[t]<x[t-1] for t in walking[:33]) and all(x[t]>x[t-1] for t in walking[33:])
blocks={'front':[t for t in range(300) if heading[t]==0],'left':[t for t in walking if heading[t]==2],
        'right':[t for t in walking if heading[t]==6], 'angled':[t for t in range(300) if heading[t] in (1,7)],
        'stopping':[t for t in range(300) if not clips[t] and heading[t] in (2,6)]}
assert len(set(sum(blocks.values(),[])))==300
assert [heading[t] for t in (0,44,70,138,161)]==[0,1,2,7,6]
video=ff.read_frames(str(s/'Walk.mp4'),output_params=['-threads','2'])
header=next(video)
assert header['size']==(1600,1152) and header['fps']==30
new=names[:-2]
pairs=list(itertools.combinations(range(7),2))+list(itertools.combinations(range(7,13),2))
hashes=[[] for _ in names]
deltas=[]
compressed=[]
mislabels=[]
errors=[]
skin=[]
outside=Counter()
edges=[]
# Same reference rectangle throughout both walking directions, including control faces.
x0,x1,y0,y1=100,220,146,206
for t,payload in enumerate(video):
    enc=np.frombuffer(payload,np.uint8).reshape(3,384,5,320,3).transpose(0,2,1,3,4).reshape(15,384,320,3)
    raw=[]
    for i,key in enumerate(names):
        data=paths[key][t].read_bytes()
        hashes[i].append(sha(data))
        with Image.open(io.BytesIO(data)) as f:
            assert f.size==(320,384)
            raw.append(np.asarray(f.convert('RGB')))
    raw=np.stack(raw)
    diff=np.abs(raw.astype('int16')-enc)
    errors.append(diff.mean(axis=(1,2,3)).tolist())
    for label,ids in [('F',[*range(7),13]),('M',[*range(7,13),14])]:
        sub=raw[ids]
        gap=np.max(sub,0)-np.min(sub,0)
        gap[y0:y1,x0:x1]=0
        outside[label+'-any']+=int(np.count_nonzero(np.any(gap,axis=-1)))
        outside[label+'-16']+=int(np.count_nonzero(np.any(gap>=16,axis=-1)))
    a=raw[:,y0:y1,x0:x1].astype('int16')
    z=enc[:,y0:y1,x0:x1].astype('int16')
    # Nearest identity using squared RGB residual in the jaw and cheek region.
    # Compare all 15 candidates at each instant, including the two controls.
    src=a.astype('float64').reshape(15,-1)
    decoded=z.astype('float64').reshape(15,-1)
    distances=(src**2).sum(axis=1)[None,:]-2*decoded@src.T
    for i,winner in enumerate(np.argmin(distances,axis=1)):
        if winner!=i:mislabels.append([t,names[i],names[winner]])
    def counts(pics):
        return [int(np.count_nonzero(np.abs(pics[i]-pics[j]).max(axis=-1)>=16)) for i,j in pairs]
    deltas.append(counts(a))
    compressed.append(counts(z))
    r,g,b=a.transpose(3,0,1,2)
    skin.append(((r>210)&(r-g>24)&(g-b>16)).sum(axis=(1,2)).tolist())
    # Track dark outlines in a broad band around the character and inspect extrema by eye.
    yy,xx=np.where((raw[0,:,:,:].max(axis=-1)<64)|(raw[7,:,:,:].max(axis=-1)<64))
    edges.append([int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())])
    if t%60==59:print('verified',t+1,flush=True)
assert t==299
for i,key in enumerate(names):
    assert len(set(hashes[i]))==300 and sha(''.join(hashes[i]).encode())==meta['perActor'][key]['sequence']
by_pair={}
for mode,counts in [('raw',deltas),('mp4',compressed)]:
    table=np.array(counts)
    assert table.shape==(300,36)
    by_pair[mode]={}
    for k,(i,j) in enumerate(pairs):
        stats={}
        for label,ids in blocks.items():
            vals=table[ids,k]
            stats[label]=[int(vals.min()),float(np.median(vals)),int(vals.max()),int(ids[vals.argmin()]),int(ids[vals.argmax()])]
        by_pair[mode][names[i]+'-'+names[j]]=stats
e=np.array(errors)
mins=np.array(skin)
edge=np.array(edges)
i,j=np.unravel_index(e.argmax(),e.shape)
cuts={str(t):dict(clip=clips[t],direction=heading[t],x=x[t]) for t in (0,44,70,138,161,299)}
report=dict(revision=meta['version'],model=meta['model'],source=model['blend'],fixed=model['fixed'],movie=meta['mp4'],
    geometry=list(header['size']),fps=header['fps'],ordered_paths=names,frames=t+1,unique_per_source=300,
    nearest_identity_mismatches=mislabels,
    blocks={k:len(v) for k,v in blocks.items()},cuts=cuts,walk_ranges=[[55,87],[146,178]],xrange=[min(x),max(x)],
    rgb_mae=[float(e.min()),float(np.median(e)),float(e.max())],worst=[names[j],int(i)],outside=outside,roi=[x0,y0,x1,y1],
    skin_min={key:[int(mins[:,j].min()),int(mins[:,j].argmin())] for j,key in enumerate(names)},
    edges=[[int(edge[:,k].min()),int(edge[:,k].argmin())] if k<2 else [int(edge[:,k].max()),int(edge[:,k].argmax())] for k in range(4)],
    stats='min, median, max, first frame of min, first frame of max of RGB maximum-channel delta >=16 counts per pose group',pairs=by_pair)
p.output.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':')),'utf8')
print({k:v for k,v in report.items() if k not in ('pairs','fixed')})
assert e.max()<4

