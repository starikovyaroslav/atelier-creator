import json,struct,hashlib,sys,numpy as np
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent.parent));from audit_native_skin import Mdl
old=Path('sari-native-array-overflow-hold/worker-weighted.mdl');new=Path('sari-native/worker-weighted.mdl')
def parse(path):
 b=path.read_bytes();m=Mdl(path);i=lambda o:struct.unpack_from('<i',b,o)[0];tex={}
 for k in range(i(180)):
  q=i(184)+80*k;n=b[q:q+64].split(b'\0')[0].decode();w,h,o=i(q+68),i(q+72),i(q+76);tex[n]=(i(q+64),w,h,hashlib.sha256(b[o:o+w*h+768]).hexdigest())
 names=[x['name'] for x in m.bones];tri=Counter();norms={};parts=[]
 for j in range(i(204)):
  p=i(208)+j*76;assert i(p+64)==1 and i(p+68)==1,'simultaneous bodyparts only';k=0
  q=i(p+72)+k*112;n=i(q+80);nn=i(q+92);v=np.frombuffer(b,'<f4',count=n*3,offset=i(q+88)).reshape(n,3);vn=np.frombuffer(b,'<f4',count=nn*3,offset=i(q+100)).reshape(nn,3)
  vw=np.frombuffer(b,'u1',count=n*8,offset=i(q+104)).reshape(n,8);nw=np.frombuffer(b,'u1',count=nn*8,offset=i(q+108)).reshape(nn,8)
  def wi(a):return tuple(sorted((names[int(j)],int(w)) for w,j in zip(a[:4],a[4:].view('i1')) if w and j>=0))
  vertKeys=[(tuple(v[k].view('<u4').tolist()),wi(vw[k])) for k in range(n)]
  normalKeys=[(tuple(vn[k].view('<u4').tolist()),wi(nw[k])) for k in range(nn)]
  cmd=0;nt=0;meshRows=[]
  for k0 in range(i(q+72)):
   z=i(q+76)+k0*20;t=i(z+4);skin=i(z+8);vc=0;tc=0;strips=0
   while True:
    c=struct.unpack_from('<h',b,t)[0];t+=2
    if not c:break
    arr=np.frombuffer(b,'<i2',count=abs(c)*4,offset=t).reshape(-1,4).astype(int);t+=abs(c)*8;vc+=abs(c);strips+=1
    for r in range(2,len(arr)):
     sel=[0,r-1,r] if c<0 else ([r-2,r-1,r] if r%2==0 else [r-1,r-2,r]);corners=[(vertKeys[arr[z0,0]],tuple(arr[z0,2:4])) for z0 in sel];nc=[normalKeys[arr[z0,1]] for z0 in sel]
     # Oriented cyclic order canonicalization; reverse winding not allowed.
     c0=min(range(3),key=lambda j:tuple(corners[j:]+corners[:j]));key=(skin,tuple(corners[c0:]+corners[:c0]));tri[key]+=1;norms.setdefault(key,[]).append(tuple(nc[c0:]+nc[:c0]));tc+=1
   assert tc==i(z);cmd+=vc;nt+=tc;meshRows.append(dict(material=skin,triangles=tc,emittedCommandVertices=vc,strips=strips))
  parts.append(dict(bodypart=j,submodelCount=i(p+64),bodygroupBase=i(p+68),nativeVertices=n,nativeNormals=nn,triangleCount=nt,drawCommandVertices=cmd,drawArrayVertexLimit=16384,safetyMargin=16384-cmd,drawIndexCount=nt*3,drawIndexLimit=16384*6,meshes=meshRows))
 return m,tex,tri,norms,parts
a,ta,tria,na,pa=parse(old);b,tb,trib,nb,pb=parse(new)
assert len(pa)==1 and pa[0]['drawCommandVertices']==31610
assert len(pb)==4 and all(x['drawCommandVertices']<16384 and x['drawIndexCount']<x['drawIndexLimit'] and x['nativeVertices']<16384 for x in pb)
assert sum(x['triangleCount'] for x in pb)==sum(x['triangleCount'] for x in pa)==24926
print('triangles exact',tria==trib,'left only',sum((tria-trib).values()),'right only',sum((trib-tria).values()),'textures exact',ta==tb,flush=True)
assert tria==trib and ta==tb
# Normal dedup may choose a different quantized representative at a split
# seam. Compare all oriented corners and normal weights via counterpart keys.
differentNormalCorners=0;maxNormalDelta=0;normalWeightMismatches=0
for key,rows in na.items():
 assert len(rows)==len(nb[key])
 for A,B in zip(sorted(rows),sorted(nb[key])):
  for x,y in zip(A,B):
   maxNormalDelta=max(maxNormalDelta,float(np.linalg.norm(np.array(x[0],dtype='<u4').view('<f4')-np.array(y[0],dtype='<u4').view('<f4'))))
   differentNormalCorners+=x[0]!=y[0];normalWeightMismatches+=x[1]!=y[1]
print('normal corners changed',differentNormalCorners,'max direction delta',maxNormalDelta,'weight mismatches',normalWeightMismatches,flush=True)
assert normalWeightMismatches==0 and maxNormalDelta==0 and differentNormalCorners==0
assert set(x['name'] for x in a.bones)==set(x['name'] for x in b.bones) and a.seqs!=[] and len(a.seqs)==len(b.seqs)==17
idx={x['name']:i for i,x in enumerate(b.bones)};order=[idx[x['name']] for x in a.bones];assert np.max(abs(a.bind()-b.bind()[order]))<1e-8
maxDelta=0;count=0
for x,y in zip(a.seqs,b.seqs):
 assert x['name']==y['name'] and x['frames']==y['frames'] and x['fps']==y['fps']
 for t in np.arange(0,x['frames']-1+.001,.5):
  A=a.globals(a.values(x,t));B=b.globals(b.values(y,t))[order];maxDelta=max(maxDelta,float(np.max(abs(A-B))));count+=1
assert maxDelta<1e-8
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
proof=dict(status='pass-exact-native-draw-budget-split',scope='Actual pinned upstream R_StudioDrawPoints resets arrays per submodel and accumulates strip command vertices per material. 16,384 limit was exceeded by one bodypart (31,610). Four simultaneous bodyparts all one model and base1, exact triangle winding/position weights/UV/material palette and source animation preserved. No actual game acceptance yet.',engineSource='https://raw.githubusercontent.com/x8BitRain/xash3d-fwgs/592e3e60d0b6ade50b2b71beb1aa93b2eddb00f4/ref/gl/gl_studio.c',engineHeader='https://raw.githubusercontent.com/x8BitRain/xash3d-fwgs/592e3e60d0b6ade50b2b71beb1aa93b2eddb00f4/engine/studio.h',originalSha256=sha(old),splitSha256=sha(new),original=pa,split=pb,exactTriangleWeightUvWinding=True,exactTextures=True,normalWeightMismatches=normalWeightMismatches,maxNormalDirectionDelta=maxNormalDelta,differentNormalCorners=differentNormalCorners,allDecodedPoseSamples=count,maxNativeBoneGlobalMatrixDeviation=maxDelta)
Path('sari-native/draw-budget-split.proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
