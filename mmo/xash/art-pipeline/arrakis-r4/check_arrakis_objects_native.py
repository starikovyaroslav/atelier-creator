#!/usr/bin/env python3
import argparse,hashlib,json,math,struct
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args();manifest=json.loads((a.root/'manifest.json').read_text());result=[]
for m in manifest['entries']:
 b=(a.root/m['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==m['sha256'];i=lambda o:struct.unpack_from('<i',b,o)[0];v=lambda o:struct.unpack_from('<3f',b,o)
 assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b) and i(140)==1 and i(164)==1
 parts=i(204);assert 0<parts<=32;bp=i(208);total=0;worst=1;negative=0;degenerate=0;allp=[];sizes=[]
 for n in range(parts):
  mod=i(bp+n*76+72);nv=i(mod+80);nn=i(mod+92);assert nv==nn and 0<nv<=1800;pos=np.array([v(i(mod+88)+k*12) for k in range(nv)]);nor=np.array([v(i(mod+100)+k*12) for k in range(nn)]);allp.extend(pos);assert np.max(np.abs(np.linalg.norm(nor,axis=1)-1))<2e-6;sizes.append(nv)
  for j in range(i(mod+72)):
   m0=i(mod+76)+j*20;ptr=i(m0+4);tris=0
   while True:
    count=struct.unpack_from('<h',b,ptr)[0];ptr+=2
    if count==0:break
    assert count==3;ids=[]
    for _ in range(3):
     vi,ni,u,vv=struct.unpack_from('<4h',b,ptr);ptr+=8;assert 0<=vi<nv and vi==ni;ids.append(vi);tid=i(m0+8);to=i(184)+80*tid;assert 0<=u<i(to+68) and 0<=vv<i(to+72)
    t=pos[ids];cross=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(cross);assert l>1e-8;d=float(np.dot(-cross/l,nor[ids].mean(0)));worst=min(worst,d);negative+=int(d<0);tris+=1
   assert tris==i(m0);total+=tris
 assert total==m['triangles'];pp=np.array(allp);assert np.max(np.abs(pp.min(0)-v(88)))<2e-5 and np.max(np.abs(pp.max(0)-v(100)))<2e-5
 assert negative==0,(m['id'],negative,worst)
 result.append({'id':m['id'],'parts':parts,'verticesPerPart':sizes,'triangles':total,'normalAgreementWorst':worst,'degenerate':degenerate,'negativeFaces':negative,'size':len(b),'sha256':m['sha256']})
print(json.dumps({'status':'native-object-format-static-pass','models':result},indent=2))
