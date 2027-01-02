"""Summarise pose sweep while retaining first, last, greatest and affected keyframes."""
from pathlib import Path
import argparse,json,collections
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
assert not a.output.exists()
f=a.source.open(encoding='utf8')
meta=json.loads(next(f))
keys=meta['cases']
new=[k for k in keys if not k.endswith('00')]
counts=collections.defaultdict(collections.Counter)
hits=collections.defaultdict(list)
views=collections.defaultdict(list)
samples=collections.defaultdict(set)
broad=collections.Counter()
for line in f:
    row=json.loads(line)
    c,t,g=row['clip'],row['t'],row['group']
    samples[c].add(t)
    for garment,n in row['hair'].items():
        hits['H13-'+garment].append([c,t,g,'H13',n])
    for key,tags in row['contacts'].items():
        for face,objects in tags.items():
            for ob,n in objects.items():
                label=face+'-'+ob
                hits[label].append([c,t,g,key,n])
                counts[key][label]+=1
    for side,cases in row['vis'].items():
        d=int(side)
        for key,records in cases.items():
            # Near eye = whichever eye has more candidate visible samples after skin occlusion.
            near=max(('eye_L','eye_R'),key=lambda part:records[part].get('skinVisible',0))
            for part in [near,'nose','lips']:
                z=records[part]
                base=z.get('skinVisible',0)
                if base<8:continue
                for obj,n in z.items():
                    if obj in ('skinVisible','free'):continue
                    label=('eye' if part==near else part)+'-'+obj
                    broad[label]+=1
                    if n>=base*.25:
                        views[label].append([c,t,d,key,round(n/base,3),base])
assert not meta['sample'] and all(samples[c]==set(range(n+1)) for c,n in meta['clips'].items())
def summary(rows,screen=False):
    brief={}
    for tag,records in sorted(rows.items()):
        notes={}
        for key in ('new','old','shared'):
            sel=[rec for rec in records if ('shared' if rec[3]=='H13' else 'old' if rec[3].endswith('00') else 'new')==key]
            if not sel:continue
            notes[key]=dict(n=len(sel),actions=dict(collections.Counter(rec[0]for rec in sel)),
                           views=dict(collections.Counter(rec[2]for rec in sel)),
                           peak=max(sel,key=lambda x:x[4]))
        brief[tag]=notes
    return brief
res=dict(data=meta,perCase=counts,hits=summary(hits),screens=summary(views),allScreens=broad)
a.output.write_text(json.dumps(res,ensure_ascii=False,indent=1),'utf8')
for section in ['hits','screens']:
    print(section)
    for label,records in res[section].items():
        print(label,{k:[r['n'],r['peak']] for k,r in records.items()})

