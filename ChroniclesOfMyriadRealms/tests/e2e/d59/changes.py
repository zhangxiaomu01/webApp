"""Compare independent Blender outputs field by field. Only compact deltas are retained."""
from pathlib import Path
from itertools import zip_longest
from hashlib import sha256
import argparse,csv,json
from collections import Counter,defaultdict

p=argparse.ArgumentParser()
p.add_argument('old',type=Path)
p.add_argument('new',type=Path)
p.add_argument('output',type=Path)
p.add_argument('tags',nargs='+')
a=p.parse_args()
source=[sha256(base.with_suffix('.blend').read_bytes()).hexdigest() for base in (a.old,a.new)]

def paths(tag,ext):
    return [base.with_name(base.name+'-'+tag+'.'+ext) for base in (a.old,a.new)]

def hair():
    before,after=[json.loads(f.read_text('utf8')) for f in paths('hairmotion','json')]
    assert [d['source'] for d in [before,after]]==source
    report={}
    for series in ('neutral','combat'):
        prev,curr=before[series],after[series]
        assert set(prev)==set(curr)
        changed=Counter()
        old,new=Counter(),Counter()
        pose_hash=[sha256(),sha256()]
        samples=0
        peaks={}
        for key in sorted(prev):
            assert prev[key]['steps']==curr[key]['steps']
            samples+=prev[key]['steps']
            label=key.split('-')[1]
            if prev[key]['hash']!=curr[key]['hash']:changed[label]+=1
            for i,(r,counts) in enumerate(((prev[key],old),(curr[key],new))):
                pose_hash[i].update(key.encode()+bytes.fromhex(r['hash']))
                tag=label+'-'+('old' if not i else 'new')
                if tag not in peaks or peaks[tag][0]<r['peak_motion'][0]:
                    peaks[tag]=[*r['peak_motion'],key]
                for part,v in r['contacts'].items():
                    counts[label+'-'+part]+=v['n']
        report[series]=dict(samples=samples,groups=len(prev),changed_motion_groups=changed,
                            motion_sha256=[h.hexdigest() for h in pose_hash],peak_motion=peaks,
                            before=old,after=new)
    return report

def matrix(tag):
    files=paths(tag,'csv')
    keys=['size','mode','robe','hair','face','level','gaze','action','frame']
    stats=defaultdict(Counter)
    subjects=Counter()
    cases=[]
    changed=rows=0
    with files[0].open(encoding='utf-8-sig') as old,files[1].open(encoding='utf-8-sig') as new:
        r1,r2=csv.reader(old),csv.reader(new)
        fields=next(r1)
        assert fields==next(r2)
        idx=[fields.index(k) for k in keys if k in fields]
        where=fields.index('sha256') if 'sha256' in fields else None
        for r,s in zip_longest(r1,r2):
            rows+=1
            assert len(r)==len(s)==len(fields)
            if where is not None:
                assert [r[where],s[where]]==source
                r[where]=s[where]=''
            if r==s:continue
            changed+=1
            assert all(r[i]==s[i] for i in idx)
            subjects[r[fields.index('hair')] if 'hair' in fields else r[fields.index('robe')]]+=1
            for k,x,y in zip(fields,r,s):
                if x==y:continue
                x,y=float(x),float(y)
                stats[k]['different']+=1
                if y==0:stats[k]['cleared']+=1
                if x==0:stats[k]['new']+=1
                if y>x:stats[k]['higher']+=1
                if len(cases)<4 or (x==0 and len(cases)<8):
                    cases.append([[s[i] for i in idx],k,x,y])
        assert rows>0
    return dict(rows=rows,changed_rows=changed,changed_subjects=subjects,
                csv_sha256=[sha256(f.read_bytes()).hexdigest() for f in files],metrics=stats,
                sample_keys=[fields[i] for i in idx],examples=cases)

report={'source':source}
for tag in a.tags:
    report[tag]=hair() if tag=='hairmotion' else matrix(tag)
    if tag=='hairmotion':
        print(tag,report[tag]['neutral']['changed_motion_groups'],report[tag]['combat']['after'])
    else:print(tag,report[tag]['rows'],report[tag]['changed_rows'],dict(report[tag]['changed_subjects']),
               {k:v['new'] for k,v in report[tag]['metrics'].items() if v['new']})
with a.output.open('x',encoding='utf8') as f:json.dump(report,f,indent=1)
