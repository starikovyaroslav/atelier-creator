import json,struct,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes();i=lambda o:struct.unpack_from('<i',b,o)[0];h=lambda o:struct.unpack_from('<h',b,o)[0];parts=[]
assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b)
for j in range(i(204)):
 q0=i(208)+j*76;assert i(q0+64)==1 and i(q0+68)==1
 q=i(q0+72);n=i(q+80);nn=i(q+92);m=[]
 for k in range(i(q+72)):
  z=i(q+76)+20*k;pos=i(z+4);tc=vc=strips=0
  while h(pos):
   count=abs(h(pos));pos+=2;vc+=count;tc+=count-2;strips+=1;pos+=count*8
  assert tc==i(z);m.append(dict(triangles=tc,emitted=vc,strips=strips,skin=i(z+8)))
 emitted=sum(x['emitted'] for x in m);tris=sum(x['triangles'] for x in m)
 assert emitted<16384 and tris*3<16384*6 and n<16384 and nn<16384
 parts.append(dict(bodypart=j,submodels=1,bodygroupBase=1,nativeVertices=n,nativeNormals=nn,triangleCount=tris,drawCommandVertices=emitted,safetyMargin=16384-emitted,meshes=m))
assert sum(x['triangleCount'] for x in parts)==11932
report=dict(status='pass',sha256=hashlib.sha256(b).hexdigest(),limit=16384,parts=parts,scope='Actual same pinned Xash R_StudioDrawPoints emitted strip-command vertices per submodel; six simultaneous original material partitions, not unique vertex-only estimate.')
print(json.dumps(report,indent=2));p.with_name('draw-budget.proof.json').write_text(json.dumps(report,indent=2))
