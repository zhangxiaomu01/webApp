"""Validate mixed_people.py from its local per-seed trace; write only compact statistics."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import itertools,json,sys

source,target=map(Path,sys.argv[1:])
record=json.loads(source.read_text('utf8'))
trace=source.with_suffix('.jsonl')
key=sha256(trace.read_bytes()).hexdigest()
assert key==record['trace_sha256']
assert not target.exists()
positions=Counter()
labels=defaultdict(Counter)
phases=Counter()
aggregates=Counter()
appearance=set()
transitions=Counter()
groups=defaultdict(set)
problems=Counter()
miniris=Counter()
moves=Counter()
actions=Counter()
pop=Counter()
limits=Counter()
fail=[]
with trace.open('r',encoding='utf8') as f:
    for index,line in enumerate(f):
        r=json.loads(line)
        assert r['seed']==record['first']+index
        assert set(r['events'])=={'run','idle','strike'}
        assert 'exception' not in r
        if r.get('errors'):fail.append(r['seed'])
        o=r['options']
        assert o['Costume']!=r['alt']
        assert r['t'] in record['attack'][r['action']] and r['run'] in record['run']
        moves[r['run']]+=1
        actions[(r['action'],r['t'])]+=1
        transitions[(o['Costume'],r['alt'])]+=1
        appearance.add(tuple(sorted(o.items())))
        for k in record['local']+record['face_axes']:
            assert -1<=o[k]<=1
            if abs(o[k])==1:limits[k]+=1
        for k in ('Hair','FaceType','Eyes','Brows','Nose','Ears','Mouth','Build','Height','Costume'):
            groups[k].add(o[k])
        hair=8 if o['Hat'] else o['Hair']
        pop['all']+=1
        pop['sword']+=o['Sword']
        pop['quiver']+=o['Quiver'] and not(o['Sword'] or o['Scabbard'])
        pop['blocked']+=o['Quiver'] and (o['Sword'] or o['Scabbard'])
        pop['mask_and_sword']+=o['Mask'] and o['Sword']
        pop['hat_and_sword']+=o['Hat'] and o['Sword']
        pop['bag']+=o['Bag']
        pop['mask']=pop['mask']+o['Mask']
        pop['hat']=pop['hat']+o['Hat']
        pop['hood']=pop['hood']+o['Hood']
        miniris[min(r['iris'][1])]+=1
        seen=set()
        for phase,data in r['events'].items():
            phases[phase]+=1
            for name,n in data.items():
                assert n>0
                seen.add(name)
                aggregates[phase+'-'+name]+=1
                pose={'strike':r['action']+str(r['t']),'run':'Run'+str(r['run']),'idle':'Idle0'}[phase]
                labels[name]['H%02d'%hair]+=1
                positions[name+'/'+pose]+=1
        problems.update(seen)
        if seen:pop['any_contact']+=1
assert len(appearance)==record['distinct_configured']
assert pop['sword']==record['actual_sword'] and pop['quiver']==record['actual_quiver']
assert pop['blocked']==record['blocked_quiver']
assert len(fail)==record['error_seeds'] and min(miniris)==record['minimum_iris']
assert aggregates==record['hits'] and problems==record['affected_people']
assert len(transitions)==record['robe_transitions']
assert pop['all']==record['requested']==record['count']==record['states']//5
if record['requested']>=10000:
    assert set(transitions)==set(itertools.permutations(range(10),2))
    assert set(moves)==set(record['run'])
    assert set(actions)=={(clip,t) for clip,ts in record['attack'].items() for t in ts}
summary=dict(source=record['source'],trace=key,population=pop,phase_counts=phases,
             sampled_values={k:len(v) for k,v in groups.items()},limits_by_slider=limits,
             iris_min_per_person=miniris,errors=len(fail),example_error_seeds=fail[:10],
             wardrobe_pairs=len(transitions),min_swaps=min(transitions.values()),max_swaps=max(transitions.values()),
             unique_run_frames=len(moves),unique_attack_frames=len(actions),contact_hair=labels,contact_pose=positions)
target.write_text(json.dumps(summary,indent=1),'utf8')
print(pop,problems,len(fail),miniris,summary['sampled_values'])
