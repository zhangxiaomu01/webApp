"""Compact the independent raw contact CSV files into counts and reproducible peaks."""
from collections import Counter
import argparse
import csv
import hashlib
import json
from pathlib import Path


def summarize(path):
    path=Path(path)
    fingerprint=hashlib.sha256(path.read_bytes()).hexdigest()
    result={'raw':path.name,'sha256':fingerprint,'rows':0}
    meta=path.with_suffix('.json')
    if meta.is_file():
        data=json.loads(meta.read_text('utf8'))
        if data.get('suite'):
            assert data['sha256']==fingerprint, path
            result['source']=data['source']
            result['seconds']=data['seconds']
    with path.open(encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        labels=['mode','size','robe','hair','face','level','gaze','action','frame']
        keys=[k for k in labels if k in reader.fieldnames]
        metrics=[k for k in reader.fieldnames if k not in keys and k!='sha256']
        seen=set()
        unique=Counter()
        sources=set()
        breakdown={k:Counter() for k in ('action','size','mode') if k in keys}
        peaks={}
        hits=Counter()
        daily=Counter()
        for row in reader:
            result['rows']+=1
            case=tuple(row[k] for k in keys)
            seen.add(case)
            unique[(row['size'],row.get('mode',''))]+=1
            if row.get('sha256'):sources.add(row['sha256'])
            for k in breakdown:breakdown[k][row[k]]+=1
            for k in metrics:
                n=float(row[k])
                if n==0:continue
                hits[k]+=1
                if row['action'] in ('Idle','Walk','Run'):daily[k]+=1
                if k not in peaks or peaks[k][0]<n:peaks[k]=[n,*case]
    if sources:result['source']=sorted(sources)
    result['unique']=len(seen)
    assert result['unique']==result['rows'],path
    if result.get('seconds'):assert result['rows']==data['rows']
    result.update(breakdown=breakdown,positive_rows={k:hits[k] for k in metrics},
                  idle_walk_run_positive={k:daily[k] for k in metrics if hits[k]},
                  peak_columns=['value',*keys],peak_rows=peaks)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('sources',type=Path,nargs='+')
    args=p.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    for f in args.sources:
        result=summarize(f)
        with (args.folder/(f.stem+'-summary.json')).open('x',encoding='utf8') as out:
            json.dump(result,out,ensure_ascii=False,indent=2)
        print(f.name,result['rows'],result['unique'],result['sha256'][:8])
