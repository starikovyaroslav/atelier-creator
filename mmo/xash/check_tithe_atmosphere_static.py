"""Static source/actual shipped hull and inventory proof. Not native gameplay QA."""
import argparse,json,math,re,hashlib,shutil
from pathlib import Path
from struct import unpack_from
from collections import Counter
from check_shift_atmosphere_hulls import Bsp
from check_shift_story_bsp import entities
MAP='xash/worlds/hive/tithe/hive_tithe.bsp'
PREV='053297cb1b937e1ef0214000285c2c61a8e40f84d9cc27cdfceccf1ca44e77d9'
V27='0871ef434a091df9a286dfd5ce8f6ac4ac9566b2e07126678e494491015391e3'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def planes(path):
    s=path.read_text();i=s.index('\n}\n{\n"classname" "func_detail"') if '"classname" "func_detail"' in s else s.index('\n}\n{\n"classname" "info_player_start"')
    return [l.rsplit(' ) ',1)[0]+' )' for l in s[:i].splitlines() if l.startswith('(')]
def mipnames(path):
    d=path.read_bytes();off,size=unpack_from('<ii',d,20);raw=d[off:off+size];n=unpack_from('<i',raw)[0];out={}
    for i in unpack_from(f'<{n}i',raw,4):
        if i<0:continue
        name,w,h,*m=unpack_from('<16s6I',raw,i);name=name.rstrip(b'\0').decode();end=i+m[-1]+w*h//64
        assert m[0]==40 and unpack_from('<H',raw,end)[0]==256;out[name]={'size':[w,h],'sha256':hashlib.sha256(raw[i:end+770]).hexdigest()}
    return out

def compare(old,new):
    a,b=Bsp(old),Bsp(new);assert len(a.models)==len(b.models)==1 and a.models[0][:9]==b.models[0][:9]
    rows=[];xs=range(-684,685,12);ys=range(-900,901,12)
    for h in (1,2,3):
        for z in (18,35,36,37,48,72,108,144,180,216,288,360,432,480):
            c=Counter();examples=[]
            for x in xs:
                for y in ys:
                    p=(x,y,z);u,v=a.contents(p,h),b.contents(p,h)
                    if u!=v:
                        c[f'{u}->{v}']+=1
                        if len(examples)<5:examples.append([p,u,v])
            rows.append({'hull':h,'nativeHullHeight':z,'samples':len(xs)*len(ys),'diff':sum(c.values()),'types':dict(c),'examples':examples})
    # Dense routes: actual spawn/nave, approach both cargo devices, ledger,
    # lift via east-side loop, supervisory stairs/landing. Standing and crouch
    # centers on the proper floor elevation. A sample can touch an original
    # solid at a boundary; count exact equality rather than hiding those cases.
    route=[((0,20,0),(0,9,0)),((0,9,0),(-10,9,0)),((-10,9,0),(-12,3.3,0)),((-12,3.3,0),(-10,9,0)),((-10,9,0),(0,9,0)),((0,9,0),(10,9,0)),((10,9,0),(12,3.3,0)),((12,3.3,0),(0,3.3,0)),((0,3.3,0),(0,-8.2,0)),((0,-8.2,0),(4,-8,0)),((4,-8,0),(4,-18,0)),((4,-18,0),(0,-18.2,0)),((10,1,0),(14,-2,0)),((14,-2,0),(14,-3,0)),((14,-11,3),(16,-17,3)),((16,-17,3),(14,-21,3))]
    rr=[]
    for p,q in route:
        dx,dz=q[0]-p[0],q[1]-p[1];L=math.hypot(dx,dz);n=math.ceil(L*36)
        for h,z0 in ((1,36.03),(3,18.03)):
            for d in (0,-3,3,-6,6):
                pts=[((p[0]+dx*i/n)*36-dz/L*d,-(p[1]+dz*i/n)*36-dx/L*d,z0+p[2]*36) for i in range(n+1)]
                diffs=sum(a.contents(t,h)!=b.contents(t,h) for t in pts);rr.append({'segment':[p,q],'offset':d,'hull':h,'samples':len(pts),'diff':diffs,'oldSolid':sum(a.contents(t,h)!=-1 for t in pts)})
    # Dense stair grid sweeps depth and elevation rather than assume a
    # continuous slope through the actual discrete steps.
    for h in (1,2,3):
        pts=[(x,y,z) for x in range(13*36,15*36+1,3) for y in range(3*36,11*36+1,3) for z in range(18,151,3)]
        rr.append({'segment':'stairs-volume','hull':h,'samples':len(pts),'diff':sum(a.contents(t,h)!=b.contents(t,h) for t in pts)})
    return {'status':'pass' if not any(r['diff'] for r in rows+rr) else 'fail','samples':sum(r['samples'] for r in rows+rr),'diff':sum(r['diff'] for r in rows+rr),'grid':rows,'denseRoutes':rr}

def check(base,oldmap,newmap,newbsp,out):
    assert sha(base/'hive-build-manifest.json')==V27 and sha(base/MAP)==PREV
    raw=json.loads((base/'hive-build-manifest.json').read_text());lab=json.loads((base/'shift-lab-manifest.json').read_text());assert len(raw['files'])==442 and len(lab['files'])==441
    assert {str(p.relative_to(base)) for p in base.rglob('*') if p.is_file()}=={v['path'] for v in raw['files']}|{'hive-build-manifest.json'}
    for r in raw['files']:assert (base/r['path']).stat().st_size==r['bytes'] and sha(base/r['path'])==r['sha256']
    assert planes(oldmap)==planes(newmap);txt=newmap.read_text();assert '"zhlt_noclip" "1"' in txt
    old=base/MAP;fixed=lambda p:[e for e in entities(p) if e['classname']=='info_player_start'];assert fixed(old)==fixed(newbsp)
    h=compare(old,newbsp);assert h['status']=='pass',[(r.get('segment',r.get('nativeHullHeight')),r['diff']) for r in h['grid']+h['denseRoutes'] if r['diff']]
    m=mipnames(newbsp);assert set(k for k in m if k.startswith('TT_'))=={'TT_FLOOR','TT_WALL','TT_COLUMN','TT_ROOF','TT_METAL','TT_BRONZE','TT_GRATE','TT_A17','TT_B04','TT_LEDGER','TT_LIFT','TT_OBSERVE','TT_CIVIC'}
    models=[v for v in raw['files'] if 'xash/worlds/hive/tithe/r7-visuals/' in v['path'] and v['path'].endswith('.mdl')];assert len(models)==11
    d=newbsp.read_bytes();pro={'status':'static-pass','sourceManifest':V27,'oldBsp':PREV,'newBsp':sha(newbsp),'newBytes':len(d),'sourcePhysicalPlanesExact':len(planes(oldmap)),'allNewBrushesNoClip':True,'spawnExact':True,'hulls':h,'oldAndNewModelCount':1,'newEmbeddedMaterials':{k:v for k,v in m.items() if k.startswith('TT_')},'titheElevenStateModelsUnchanged':models,'faces':unpack_from('<ii',d,4+7*8)[1]//20,'lightmapBytes':unpack_from('<ii',d,4+8*8)[1],'lightCounts':dict(Counter(e['classname'] for e in entities(newbsp) if e['classname'].startswith('light'))),'onlyChangedAsset':MAP}
    out.mkdir(exist_ok=True,parents=True);(out/'static.proof.json').write_text(json.dumps(pro,indent=2)+'\n')
    replacement={'path':MAP,'bytes':len(d),'sha256':sha(newbsp)};plan={**lab,'kind':'v27-tithe-atmosphere-candidate-not-release','files':[replacement if v['path']==MAP else v for v in lab['files']]};(out/'candidate-inventory-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    print('TITHE_STATIC_PASS',h['samples'],d.__len__(),pro['faces'],pro['lightmapBytes'],d[:4],d.__class__.__name__,pro['newBsp'])
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(n,type=Path) for n in ('base','oldmap','newmap','newbsp','out')];a=p.parse_args();check(a.base,a.oldmap,a.newmap,a.newbsp,a.out)
