"""D65 individual locks, manual reset, seed replay and invalid choices. Run in a fresh Blender CLI."""
from pathlib import Path
import sys,json,runpy,argparse
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m

def verify(a,report):
    m.load(a.model)
    r=m.rig
    runpy.run_path(str(a.panel),run_name='__main__')
    ops=bpy.ops.d59
    def result(op,expected='FINISHED'):
        m.need(op=={expected},f'operator {op} expected {expected}')
    def step(k,v):
        result(ops.choose(prop=k,value=v))
        m.need(r[k]==v,f'not applied {k} {v}')
    def check():
        m.evaluate()
        s,n=r['Face'],r['D65Face']
        m.need(s in [0,1] and n in range(m.COUNT[s]+1),'invalid display')
        m.need(r['FaceType']==0 and r['D61Look']==1,'legacy portrait activated')
        m.visible(s)
        return s,n
    def standard():
        before=(r['Face'],r['D65Face'])
        result(bpy.ops.d65.standard())
        m.need(m.rig.animation_data.action.name=='Idle' and m.scene.frame_current==0,'standard pose')
        m.need(check()==before,'standard changed face')
        changes={k:(r.get(k),v) for k,v in m.FIXED.items() if r.get(k)!=v}
        m.need(not changes,f'standard not restored {changes}')
    r['PartLocks']=''
    step('Face',0)
    step('D65Face',7)
    step('Face',1)
    m.need(check()==(1,1),'female 7 -> male 1')
    result(ops.choose(prop='D65Face',value=7),'CANCELLED')
    m.need(check()==(1,1),'male 7 rejection')
    for sex in [1,0]:
        step('Face',sex)
        for n in [0,*range(m.COUNT[sex],0,-1),1,0]:
            step('D65Face',n)
            m.need(check()==(sex,n),'manual change')
            step('Hair',3)
            step('Costume',5)
            m.evaluate(Sword=True,Scabbard=True,Hat=True,Mask=True,Trinket=2,Build=5,Height=92.)
            rig_anim=r.animation_data
            rig_anim.action=bpy.data.actions['Cut']
            rig_anim.action_slot=rig_anim.action.slots[0]
            m.scene.frame_set(24)
            standard()
            report['restores']+=1
    step('D65Face',7)
    result(ops.original(sex=1,robe=1))
    m.need(check()==(1,1),'original male fallback')
    step('D65Face',4)
    result(ops.original(sex=0,robe=0))
    m.need(check()==(0,4),'original changed face')
    replay={}
    for flags in [(),('Face',),('D65Face',),('D65Face','Face'),()]:
        for k in ('Face','D65Face'):
            if (k in r['PartLocks'].split())!=(k in flags):result(ops.lock(prop=k))
        step('Face',0)
        step('D65Face',7)
        seen=set()
        for seed in (*range(1,65),63,33,2,1):
            r['LookSeed']=seed
            result(ops.shuffle(next_seed=False))
            actual=check()
            m.need(actual[1]>0,'unexpected old face')
            if 'D65Face' in flags:m.need(actual==(0,7),'locked selection')
            if 'Face' in flags:m.need(actual[0]==0,'requested sex moved')
            seen.add(actual)
            fingerprint=tuple(r[k] for k in ('Face','D65Face','Costume','Hair','Build','Trinket'))
            m.need(replay.setdefault((flags,seed),fingerprint)==fingerprint,'seed drift')
            report['shuffles']+=1
        if not flags:m.need(len({s for s,n in seen})==2,'single sex only')
        if 'D65Face' not in flags:m.need(len({n for s,n in seen})>1,'face did not change')
        report['locks'].append(dict(locks=flags,results=sorted(seen)))
    m.need(m.checksum(a.model)==report['model'],'source changed')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('output',type=Path)
    ap.add_argument('--model',type=Path,default=m.ROOT/'assets/HumanWardrobe/Human-D65.blend')
    ap.add_argument('--panel',type=Path,default=m.ROOT/'docs/tech/d65/panel_d65.py')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.output.exists() and a.output.resolve().is_relative_to(m.ROOT)
    report=dict(model=m.checksum(a.model),panel=m.checksum(a.panel),locks=[],shuffles=0,restores=0)
    try:
        verify(a,report)
        report['status']='passed'
    except Exception as exc:
        report['status']='failed'
        report['reason']=repr(exc)
        raise
    finally:
        a.output.write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
        print(report['status'],report.get('reason'),report['restores'],report['shuffles'])
