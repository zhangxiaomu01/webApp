"""Check raw D59 release sample identities, signatures, uniqueness and coverage outside Blender."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from math import prod
import argparse
import csv
import json

# Frame numbers include clip endpoints. Playback may omit matching loop endpoints.
ALL={a:tuple(range(last+1)) for a,last in dict(Idle=52,Walk=52,Run=36,Draw=21,Cut=72,
                                              Rise=69,Thrust=60,Sweep=76,Return=30).items()}
FORTY=dict(Idle=[0],Walk=[10,13,42],Run=[5,7,26,31,33,35],Draw=[8,10,15],
           Cut=[13,14,15,16,17,19,24,25,26,27,29,30],Rise=[19,37,39,48],
           Thrust=[5,20,27],Sweep=[18,19,21,22,26,39],Return=[10,24])
CLOTHES=['Robe'+n for n in 'White Jade Plum Wind Night Pine Herb Rain Guard Ferry'.split()]
PROFILES=['standard','male','thin','wide']
ADAPTED=[4,9,13,14,15,16,18]
WEAPONS=['HairSword','HairBlade','HairScabbard','ArrowHair','QuiverHair','QuiverArm','ScabbardArm',
         'BladeHand','BladeArm','HairArm','HairHand']
TRIMS=[p+k for p in ('Hairpin','Fringe') for k in ('Sword','Blade','Scabbard','Quiver','Robe','Body','Arm','Hand')]
NAMES=['size','hair','robe','gaze','mode','action','frame']

def timestamp(base):
    lines=base.with_suffix('.time').read_text('utf-8-sig').splitlines()
    assert len(lines)==3 and int(lines[2])==0, (base,lines)
    elapsed=(datetime.fromisoformat(lines[1])-datetime.fromisoformat(lines[0])).total_seconds()
    assert elapsed>0
    return dict(start=lines[0],end=lines[1],elapsed=round(elapsed,2))

def collect(base,source,kind,prof=None):
    f=base.with_suffix('.csv')
    fingerprint=sha256(f.read_bytes()).hexdigest()
    full=kind=='full'
    if not full:
        meta=json.loads(base.with_suffix('.json').read_text('utf8'))
        assert meta['suite']==kind and meta['sha256']==fingerprint and meta['source']==source
    frames=ALL|{'Fit':[0]} if full else FORTY if kind=='risk40' else ALL
    sample={(a,str(i)) for a,indices in frames.items() for i in indices}
    profiles=['standard','male','short','tall','wide','thin'] if full else ['standard','male'] if kind=='risk40' else [prof]
    axes=dict(size=profiles,robe=CLOTHES if full else [str(i) for i in range(1,11)] if kind=='risk40' else ['6'])
    if full:
        metrics=['torsoExposed','armExposed','bladeBody','bladeHits','swordHits']
    else:
        metrics=WEAPONS+(TRIMS if kind=='details' else [])
        axes.update(mode=['quiver','sword'],gaze=['0'] if kind=='risk40' else ['0','1'],
                    hair=list(map(str,ADAPTED if kind=='details' else range(1,25))))
    expected=len(sample)*prod(len(s) for s in axes.values())
    seen=set()
    counts=Counter()
    peaks={}
    daily=Counter()
    focused=Counter()
    relevant=defaultdict(Counter)
    samples=0
    with f.open(encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            a=row['action']
            t=row['frame']
            assert (a,t) in sample and all(row[k] in values for k,values in axes.items())
            assert row['sha256']==source if full else row['level']==row['face']=='0'
            case=tuple(row.get(k,'') for k in NAMES)
            assert case not in seen,case
            seen.add(case)
            samples+=1
            for key in metrics:
                v=int(row[key])
                assert v>=0
                if not v:continue
                counts[key]+=1
                if key not in peaks or peaks[key][0]<v:peaks[key]=[v,*case]
                if a in ('Idle','Walk','Run'):daily[key]+=1
                if key in ('HairBlade','HairScabbard','HairSword','ArrowHair','QuiverHair'):
                    if row['hair'] in ('10','15','17','19','22'):
                        focused[key+':H'+row['hair']]+=1
                    if key in ('HairBlade','ArrowHair') and a in ('Cut','Rise','Thrust','Sweep'):
                        relevant[key]['H'+row['hair'].zfill(2)+'-'+a]+=1
    assert samples==expected==len(seen)
    if not full:assert samples==meta['rows']
    return dict(csv=f.name,sha256=fingerprint,rows=samples,unique=len(seen),**timestamp(base),profiles=profiles,
                positive={k:counts[k] for k in metrics},daily=daily,peaks=peaks,focus=focused,attack=relevant)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('base',type=Path,help='Directory and basename prefix of QA copy, without extension')
    parser.add_argument('dest',type=Path)
    parser.add_argument('kind',choices=['full','expanded','details','risk40'])
    parser.add_argument('--profiles',nargs='*',default=PROFILES)
    a=parser.parse_args()
    source=sha256(a.base.with_suffix('.blend').read_bytes()).hexdigest()
    if a.kind in ('expanded','details'):
        tag='exp' if a.kind=='expanded' else 'pins'
        assert set(a.profiles)<=set(PROFILES) and len(set(a.profiles))==len(a.profiles)
        files=[collect(Path(str(a.base)+'-'+tag+'-'+p),source,a.kind,p) for p in a.profiles]
    else:
        files=[collect(Path(str(a.base)+'-'+a.kind),source,a.kind)]
    def joined(key):
        return {k:sum(f[key].get(k,0) for f in files) for k in sorted(set().union(*(f[key] for f in files)))}
    result=dict(source=source,suite=a.kind,peak_columns=['value',*NAMES],
                samples=sum(r['rows'] for r in files),positive=joined('positive'),daily=joined('daily'),
                focus=joined('focus'),runs=files)
    if a.kind=='risk40':result['poses']=FORTY
    if a.kind=='details':result['adapted']=ADAPTED
    print(a.kind,result['samples'],result['positive'],result['focus'])
    with a.dest.open('x',encoding='utf8') as f:json.dump(result,f,indent=1)

if __name__=='__main__':main()
