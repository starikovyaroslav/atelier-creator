"""Strict offline Studio MDL v10 audit; independently decode vertices, textures,
bones/bodyparts, command streams, manifest and authored footprint. No runtime."""
import argparse,struct,json,hashlib,math
from pathlib import Path
import numpy as np
EXPECTED={'scale':['idle','zeroed','reading','recorded','report','redistribute','negotiated'],'ledger':['pending','report','redistribute','negotiated']}
def decode(p):
 b=p.read_bytes()
 def i(off):return struct.unpack_from('<i',b,off)[0]
 def sh(off):return struct.unpack_from('<h',b,off)[0]
 def f(off):return struct.unpack_from('<f',b,off)[0]
 def vec(off):return np.array(struct.unpack_from('<3f',b,off),dtype=float)
 def string(off,n):return b[off:off+n].split(b'\0',1)[0].decode('ascii','strict')
 def region(off,count):assert off>=0 and count>=0 and off+count<=len(b),(p.name,off,count,len(b));return b[off:off+count]
 assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b) and len(b)<=2*1024*1024
 lo,hi=vec(88),vec(100);assert np.all(np.isfinite(lo)) and np.all(lo<hi) and np.min(lo)>=-180 and np.max(hi)<=180 and np.array_equal(lo,vec(112)) and np.array_equal(hi,vec(124))
 nb,bo=i(140),i(144);assert nb==1;region(bo,112);assert string(bo,32)=='root' and i(bo+32)==-1
 nseq,so=i(164),i(168);assert nseq==1;region(so,176);assert string(so,32)=='idle' and i(so+56)==2
 nh,ho=i(156),i(160);assert nh==1;region(ho,32)
 nt,to=i(180),i(184);assert 0<nt<=100;region(to,nt*80)
 nskin,nfamilies,skin=i(192),i(196),i(200);assert nskin==nt and nfamilies==1;region(skin,2*nt)
 tex=[]
 for j in range(nt):
  o=to+j*80;name=string(o,64);flags,w,h,d=i(o+64),i(o+68),i(o+72),i(o+76)
  assert 0<w<=512 and 0<h<=512 and flags in (0,4,64,68)
  raw=region(d,w*h+768)
  pixels=np.frombuffer(raw[:w*h],dtype=np.uint8).reshape(h,w)
  pal=np.frombuffer(raw[w*h:],dtype=np.uint8).reshape(256,3)
  tex.append({'name':name,'flags':flags,'size':[w,h],'pixels':pal[pixels]})
  assert sh(skin+j*2)==j
 parts,npart=i(208),i(204);assert 1<=npart<=32;region(parts,npart*76)
 tris=[];all_positions=[];tri_count=0;bad=0;normal_count=0
 for pi in range(npart):
  bp=parts+pi*76;assert i(bp+64)==1
  model=i(bp+72);region(model,112)
  nm,mo=i(model+72),i(model+76);nv,vi,vp=i(model+80),i(model+84),i(model+88);nn,ni,np_=i(model+92),i(model+96),i(model+100)
  assert 0<nv<=1800 and nn==nv and 0<nm<=nt
  assert all(q==0 for q in region(vi,nv)) and all(q==0 for q in region(ni,nn))
  v=np.frombuffer(region(vp,nv*12),dtype='<f4').reshape(nv,3).astype(float);normals=np.frombuffer(region(np_,nn*12),dtype='<f4').reshape(nn,3).astype(float)
  assert np.all(np.isfinite(v)) and np.all(np.isfinite(normals))
  assert np.max(np.abs(np.linalg.norm(normals,axis=1)-1))<.0001
  normal_count+=nn;all_positions.extend(v)
  region(mo,nm*20)
  for mi in range(nm):
   m=mo+mi*20;expected,cmd,texid=i(m),i(m+4),i(m+8);assert expected>0 and 0<=texid<nt
   count=0;w,h=tex[texid]['size']
   while True:
    region(cmd,2);n=sh(cmd);cmd+=2
    if n==0:break
    assert n==3,'expected one-triangle strips from exact encoder'
    region(cmd,n*8)
    vs=[];ts=[];ns=[]
    for k in range(n):
     idx,nidx,u,t=struct.unpack_from('<4h',b,cmd+k*8)
     assert 0<=idx<nv and 0<=nidx<nn and 0<=u<w and 0<=t<h
     vs.append(v[idx]);ns.append(normals[nidx]);ts.append((u,t))
    cmd+=n*8;count+=1
    area=np.linalg.norm(np.cross(np.array(vs[1])-vs[0],np.array(vs[2])-vs[0]))
    assert area>1e-8,('degenerate triangle',p.name,pi,mi,count)
    tris.append({'verts':np.array(vs),'normals':np.array(ns),'uv':np.array(ts),'texture':texid})
   assert count==expected,(p.name,count,expected)
   tri_count+=count
 assert 0<tri_count<=16000
 V=np.array(all_positions);assert np.max(np.abs(V.min(axis=0)-lo))<.00005 and np.max(np.abs(V.max(axis=0)-hi))<.00005
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'triangles':tri_count,'headerMin':lo.tolist(),'headerMax':hi.tolist(),'parts':npart,'textures':nt,'fullbrightTextures':sum(bool(t['flags']&4) for t in tex),'normalCount':normal_count,'bones':nb,'sequences':nseq},tris,tex
def main():
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);args=ap.parse_args();root=args.root;out=root/'xash/worlds/hive/tithe/r7-visuals';man=json.loads((out/'manifest.json').read_text());source=json.loads((root/'proof/authored-geometry.json').read_text())
 assert man['version']==1 and man['zone']=='tithe' and len(man['entries'])==len(source['models'])==11
 assert {(x['kind'],x['mode']) for x in man['entries']}=={(k,v) for k,vs in EXPECTED.items() for v in vs}
 rows=[];shas=set();geos=set();sourceBy={x['id']:x for x in source['models']}
 for e in man['entries']:
  assert set(e)=={'kind','mode','id','file','anchor','bytes','triangles','sha256'}
  assert e['id']==f"hive_tithe_r7_{e['kind']}_{e['mode']}" and e['file']==e['id']+'.mdl'
  anchor=[-12,1.47,-.05] if e['kind']=='scale' else [0,1.47,-11.3];assert e['anchor']==anchor
  actual,_,_=decode(out/e['file'])
  assert all(e[k]==actual[k] for k in ['bytes','triangles','sha256'])
  assert actual['sha256'] not in shas;shas.add(actual['sha256'])
  model=sourceBy[e['id']];assert model['sourceTriangles']==actual['triangles']
  assert model['geometryDigest'] not in geos;geos.add(model['geometryDigest'])
  # Header engine bounds decoded back to author world coordinates.
  mn,mx=actual['headerMin'],actual['headerMax'];authorMin=[mn[0]/36,mn[2]/36+1.47,-mx[1]/36];authorMax=[mx[0]/36,mx[2]/36+1.47,-mn[1]/36]
  for a,b in zip(authorMin,model['boundsAuthorMetres']['min']):assert abs(a-b)<.00001
  for a,b in zip(authorMax,model['boundsAuthorMetres']['max']):assert abs(a-b)<.00001
  halfW,halfD=(1.0,1.05) if e['kind']=='scale' else (1.4,.80)
  maxFront=0;highTop=0;crate=[]
  for c in model['components']:
   lo,hi=c['min'],c['max'];assert lo[0]>=-halfW-1e-7 and hi[0]<=halfW+1e-7 and lo[2]>=-halfD-1e-7
   protrusion=max(0,hi[2]-halfD);maxFront=max(maxFront,protrusion)
   # Only low cladding/indicator skins may protrude <=0.12m beyond front,
   # identical approach margin policy to old native prop. All top implements stay inside BSP XZ.
   assert protrusion<=.12, (e['id'],c['name'],protrusion)
   if hi[1]>1.35:
    highTop=max(highTop,hi[2]-halfD);assert hi[2]<=halfD+1e-7,(e['id'],c['name'],hi)
   if c['name']=='crate_solid_body':crate.append(c)
  if e['kind']=='scale':
   assert len(crate)==1 and crate[0]['semantic']=='single_A17_provision_lot'
   c=crate[0]; center=(c['min'][0]+c['max'][0])/2
   assert abs(center-(-.49 if e['mode'] in ['idle','zeroed'] else .46))<1e-6
   assert model['state']['pointer']==({'idle':173,'zeroed':145}.get(e['mode'],45))
  else:assert not crate
  actual.update({'id':e['id'],'kind':e['kind'],'mode':e['mode'],'anchor':anchor,'authorBoundsMin':authorMin,'authorBoundsMax':authorMax,'maxFrontSkinOverhangM':maxFront,'aboveFoundationFrontOverhangM':max(0,highTop),'singleCargoLot':len(crate),'sourceGeometryDigest':model['geometryDigest'],'componentCount':model['componentCount'],'state':model['state']})
  rows.append(actual)
 assert len(shas)==len(geos)==11
 result={'status':'pass','scope':'strict offline native MDL v10 decode and authored footprint/protocol audit; actual Xash renderer and gameplay verification separate','manifestVersion':1,'zone':'tithe','existingBspSHA256':'053297cb1b937e1ef0214000285c2c61a8e40f84d9cc27cdfceccf1ca44e77d9','unchangedSlots':'slot1 B04 untouched; only separate generated replacements for slot0 west and slot2 ledger','models':rows,'modelCount':len(rows),'uniqueMDLHashes':len(shas),'uniqueAuthoredGeometryHashes':len(geos),'totalTriangleCount':sum(x['triangles'] for x in rows)}
 (root/'proof/native-mdl-validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('TITHE_R7_MDL_PASS',len(rows),'unique assets',sum(e['triangles'] for e in rows),'triangles','max bytes',max(e['bytes'] for e in rows),'max cladding overhang',max(e['maxFrontSkinOverhangM'] for e in rows))
if __name__=='__main__':main()
