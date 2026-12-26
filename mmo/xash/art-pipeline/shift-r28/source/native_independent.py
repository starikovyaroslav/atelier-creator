"""Audit decoded actual native model positions versus Blender world geometry."""
from pathlib import Path
import struct,json,numpy as np
from scipy.spatial import cKDTree
rows=json.load(open('output/weigh-kit/manifest.json'))['entries'];out=[];seen=set()
for e in rows:
 b=(Path('output/weigh-kit')/e['file']).read_bytes();I=lambda x:struct.unpack_from('<i',b,x)[0]
 assert b[:4]==b'IDST' and I(4)==10 and I(72)==len(b) and I(140)==1 and I(164)==1
 names=[]
 for i in range(I(180)):
  t=I(184)+80*i;name=b[t:t+64].split(b'\0')[0].decode();assert name not in seen;seen.add(name);names.append(name)
  flags,w,h,o=struct.unpack_from('<4i',b,t+64);assert flags in (0,4) and 0<w<=512 and 0<h<=512 and o+w*h+768<=len(b)
 p=[];count=0;maxv=0
 for i in range(I(204)):
  d=I(208)+76*i;assert I(d+64)==1;m=I(d+72);v=I(m+80);maxv=max(maxv,v);assert 0<v<=1750
  xyz=np.frombuffer(b,'<f4',v*3,I(m+88)).reshape(-1,3).astype(float)+np.array(e['anchorNative'])
  for j in range(I(m+72)):
   s=I(m+76)+20*j;n,co,tex,_,_=struct.unpack_from('<5i',b,s);assert n>0 and 0<=tex<I(180)
   for k in range(n):
    a=struct.unpack_from('<13h',b,co+26*k);assert a[0]==3;ids=[a[i] for i in (1,5,9)];assert all(0<=i<v for i in ids);p.append(xyz[ids[::-1]]);count+=1
   assert struct.unpack_from('<h',b,co+26*n)[0]==0
 a=np.load('kit/'+e['id']+'.npz')['positions'].astype(float)*36;decoded=np.array(p);ac=a.mean(1);dc=decoded.mean(1);tree=cKDTree(ac);dist,ix=tree.query(dc);assert dist.max()<.0002 and count==len(a)
 for x,i in zip(decoded,ix):
  if np.max(np.abs(x-a[i]))>.0002:assert any(np.max(np.abs(x-a[j]))<.0002 for j in tree.query_ball_point(x.mean(0),.0002))
 out.append(dict(id=e['id'],triangles=count,maxPartVertices=maxv,textureNames=names,worldCentroidErrorNative=float(dist.max()),triangleVerticesAllMatched=True))
Path('proof/native-independent.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
