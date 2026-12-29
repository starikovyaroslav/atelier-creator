"""Independent second encoding from committed byte donor, no import of primary transform.
Compare exact original per-corner semantic tuple stream using original independent R7 verifier."""
import struct,hashlib,numpy as np
from validate_tithe_mdl import decode

def reproduce(raw):
 def i(k):return struct.unpack_from('<i',raw,k)[0]
 result=bytearray(raw)
 for bp in range(i(204)):
  m=i(i(208)+bp*76+72);n=i(m+92);ni=i(m+96);np0=i(m+100);mo=i(m+76);newToOld=[];meshRows=[]
  for mesh in range(i(m+72)):
   desc=mo+mesh*20;at=i(desc+4);cmds=[]
   while struct.unpack_from('<h',raw,at)[0]!=0:
    count=struct.unpack_from('<h',raw,at)[0];assert count==3;at+=2
    for _ in range(count):
     cmd=struct.unpack_from('<4h',raw,at);cmds.append((at+2,cmd[1]));at+=8
   ids=np.unique(np.array([k for _,k in cmds],dtype=np.int32));newToOld.extend(ids.tolist());meshRows.append((desc+12,len(ids),cmds))
  indices=np.array(newToOld,dtype=np.int32);assert np.array_equal(np.sort(indices),np.arange(n));oldToNew=np.argsort(indices);assert np.array_equal(indices[oldToNew],np.arange(n))
  # Alternate vectorized reordering path, still one normal vector and one bone byte per slot.
  result[ni:ni+n]=np.frombuffer(raw,dtype=np.uint8,count=n,offset=ni)[indices].tobytes();result[np0:np0+n*12]=np.frombuffer(raw,dtype=np.uint8,count=n*12,offset=np0).reshape(n,12)[indices].tobytes()
  for countOff,nCount,commands in meshRows:
   result[countOff:countOff+4]=int(nCount).to_bytes(4,'little',signed=True)
   for off,k in commands:result[off:off+2]=int(oldToNew[k]).to_bytes(2,'little',signed=True)
 return bytes(result)
def verify_original_decoder(before,after):
 a,x,t=decode(before);b,y,u=decode(after);assert {k:v for k,v in a.items()if k!='sha256'}=={k:v for k,v in b.items()if k!='sha256'};assert len(x)==len(y) and len(t)==len(u)
 for q,r in zip(x,y):
  assert q['texture']==r['texture'];assert all(np.array_equal(q[k],r[k])for k in ('verts','normals','uv'))
 for q,r in zip(t,u):
  assert {k:v for k,v in q.items()if k!='pixels'}=={k:v for k,v in r.items()if k!='pixels'} and np.array_equal(q['pixels'],r['pixels'])
 return {'originalVerifierDecodeExactAllTriangles':len(x),'originalVerifierDecodeExactAllTextures':len(t),'rigBoundsAndCountsExactExceptSHA':True}
