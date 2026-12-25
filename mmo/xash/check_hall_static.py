"""Audit exact V24 world art replacement, unchanged runtime, state models and native hulls."""
import argparse,hashlib,json,math
from pathlib import Path
from struct import unpack_from
from collections import Counter
from check_shift_atmosphere_hulls import compare,Bsp
from check_shift_story_bsp import check,entities
MAP='xash/shift/hive_shift_vii_art.bsp'
V24='1be0b183e6375f1867188886ca24e8f7f7e7f7931d58570d3eed78e1fa9de040'
PRINTS={'VII_HALL_OATH':(512,512),'VII_HALL_REC':(384,256),'VII_HALL_FLOW':(512,192),'VII_HALL_DUCT':(320,128)}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def embedded(path):
    d=path.read_bytes();at,n=unpack_from('<ii',d,4+2*8);t=d[at:at+n];count,=unpack_from('<I',t);p={}
    for off in unpack_from(f'<{count}i',t,4):
        if off<0:continue
        name,w,h,*mips=unpack_from('<16s6I',t,off);name=name.rstrip(b'\0').decode()
        if name.startswith('VII_'):
            assert mips[0]==40
            end=off+mips[-1]+w*h//64;assert unpack_from('<H',t,end)[0]==256
            p[name]=([w,h],hashlib.sha256(t[off:end+770]).hexdigest())
    return p
def build(base,bsp,out):
    base,bsp,out=map(Path,(base,bsp,out))
    old=base/MAP;assert sha(old)==V24
    mp=base/'shift-lab-manifest.json';man=json.loads(mp.read_text())
    assert man['kind']=='production-quest-expansion-candidate-not-release'
    rows={v['path']:v for v in man['files']}
    assert len(rows)==len(man['files'])==428
    assert {str(f.relative_to(base)) for f in base.rglob('*') if f.is_file()}==set(rows)|{'shift-lab-manifest.json'}
    for k,v in rows.items():assert (base/k).stat().st_size==v['bytes'] and sha(base/k)==v['sha256']
    h=compare(old,bsp);assert h['pass'] and h['pointSamples']==562799
    check(base/'xash/shift/hive_shift_vii_r1.bsp',bsp)
    fixed=lambda path:[e for e in entities(path) if e['classname'] in ('info_player_start','func_door')]
    assert fixed(old)==fixed(bsp)
    a,c=embedded(old),embedded(bsp);assert all(c[k]==v for k,v in a.items())
    assert set(c)-set(a)==set(PRINTS) and all(c[k][0]==list(v) for k,v in PRINTS.items())
    ration_dir=base/'xash/shift/ration'
    model_rows=json.loads((ration_dir/'manifest.json').read_text())['entries']
    states={v['mode']:sha(ration_dir/v['file']) for v in model_rows}
    assert len(states)==5 and all(states[v['mode']]==v['sha256'] for v in model_rows)
    # Centerline and +/- 3, 6 native unit offsets for extra camera routes.
    # Return around physical old toolbox to the existing center aisle.
    path=[(-4,-13.3),(-7.65,-13.7),(-4,-13.3),(0,-12.5),(7.72,-13.7),(7.72,-19.3),(0,-19.3),(0,-18),(-5,-19),(0,-18),(0,-19.3)]
    before,after=Bsp(old),Bsp(bsp);route=[]
    for a0,b0 in zip(path,path[1:]):
        n=math.ceil(math.dist(a0,b0)*36);dx,dz=(b0[j]-a0[j] for j in range(2));length=math.hypot(dx,dz)
        for offset in (0,-3,3,-6,6):
            pts=[((a0[0]+dx*i/n)*36-dz/length*offset,-(a0[1]+dz*i/n)*36-dx/length*offset,36.03) for i in range(n+1)]
            solid=sum(after.contents(q,1)!=-1 for q in pts);diff=sum(before.contents(q,1)!=after.contents(q,1) for q in pts)
            route.append({'segment':[a0,b0],'offsetUnits':offset,'samples':len(pts),'solid':solid,'differences':diff})
    assert not any(v['differences'] or v['solid'] for v in route)
    replacement={'path':MAP,'sha256':sha(bsp),'bytes':bsp.stat().st_size}
    newrows=[replacement if v['path']==MAP else v for v in man['files']]
    d=bsp.read_bytes()
    proof={'status':'static-pass','sourceManifestKind':man['kind'],'sourceManifestSha256':sha(mp),'sourceFilesVerified':len(rows),'changedOnly':[MAP],'oldMap':rows[MAP],'newMap':replacement,'hulls':h,'denseCameraRoute':{'method':'standing hull center 36.03 units; <=1 unit intervals ±3,6 offset; static only','samples':sum(v['samples'] for v in route),'solid':0,'differences':0,'rows':route},'previousEmbeddedPrintsExact':len(a),'hallPrints':{k:c[k] for k in PRINTS},'rationStateModelHashes':states,'castManifestSha256':sha(base/'xash/shift/cast/manifest.json'),'spawnAndGateExact':True,'faces':unpack_from('<ii',d,4+7*8)[1]//20,'lightmapBytes':unpack_from('<ii',d,4+8*8)[1],'lightCounts':dict(Counter(e['classname'] for e in entities(bsp) if e['classname'].startswith('light')))}
    out.mkdir(parents=True,exist_ok=True)
    (out/'static.proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    (out/'candidate-inventory-plan.json').write_text(json.dumps({**man,'kind':'v24-hall-art-candidate-not-release','files':newrows},indent=2)+'\n')
    print('HALL_STATIC_PASS',len(rows),proof['faces'],proof['lightmapBytes'],proof['denseCameraRoute']['samples'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for a in ('base','bsp','out'):p.add_argument(a,type=Path)
    q=p.parse_args();build(q.base,q.bsp,q.out)
