"""Summarize matching frame hashes and raw divergent image regions captured by baseline.py."""
import csv,sys
control="--control" in sys.argv
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
root=here.parents[3]
tmp=root/'.godot/testing/d59pm'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(model):
    d=tmp/(('control-' if control else 'pose-')+model)
    return d/'.godot/testing/d57',digest(d/'assets/HumanRealtime/Human.glb')
a,old=load('base')
b,new=load('new')
assert old==digest(root/'assets/HumanRealtime/Human.glb')
meta=json.loads((here/'plates/appearance.json').read_text(encoding='utf8'))
assert new==(old if control else meta['glb'])
out=dict(source='Original control' if control else meta['blend'],original=old,export=new)
actions=dict(Idle=53,Walk=53,Cut=73,Rise=70,Thrust=61,Sweep=77,Run=37,Draw=22,Return=31)
def explain(n):
    person,slot=divmod(n,477*8)
    heading,t=divmod(slot,477)
    for name,length in actions.items():
        if t<length:return dict(sex='female' if person<3 else 'male',costume=person%3+1,direction=heading,clip=name,frame=t)
        t-=length
for key,w,h in [('close',436,444),('street',176,198)]:
    first=(a/('paired-'+key+'.txt')).read_text().splitlines()
    second=(b/('paired-'+key+'.txt')).read_text().splitlines()
    assert len(first)==len(second)==22896
    changes=[]
    expected=[n for n,(u,v) in enumerate(zip(first,second)) if u!=v]
    with (b/(key+'-delta.csv')).open() as f:
        for row in csv.DictReader(f):
            values={k:int(v) for k,v in row.items()}
            changes.append(explain(values['index'])|values)
    assert [c['index'] for c in changes]==expected
    stats=dict(width=w,height=h,tests=len(first),identical=len(first)-len(changes),mismatches=len(changes),
             changedPixels=sum(t['pixels'] for t in changes),maxChanged=max((t['pixels'] for t in changes),default=0),
             peakChannel=max((t['maximum'] for t in changes),default=0),pixelsAbove1=sum(t['aboveOne'] for t in changes),
             originalSequence=digest(a/('paired-'+key+'.txt')),newSequence=digest(b/('paired-'+key+'.txt')))
    print(key,stats)
    out[key]=stats|dict(changes=changes)
(here/('original-control.json' if control else 'baseline.json')).write_text(json.dumps(out,indent=2),encoding='utf8')
