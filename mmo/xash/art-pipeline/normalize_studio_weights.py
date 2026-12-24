"""Normalize exact weighted Studio v10 vertex/normal bytes after upstream
compiler rounding. The native shader uses weight/255; a sum 254 or 256
scales absolute positions and tears fine facial/hand mesh seams.
Largest-weight remainder is bounded (at most two quantization units),
all bone indices, geometry, animation, textures and other bytes unchanged.
"""
import pathlib,struct,hashlib,json,sys,collections

def normalize(path):
 p=pathlib.Path(path);orig=p.read_bytes();b=bytearray(orig);i=lambda o:struct.unpack_from('<i',b,o)[0]
 assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b) and i(136)&0xc0000000==0xc0000000
 hist={kind:collections.Counter() for kind in ('vertex','normal')};total=collections.Counter();changed=collections.Counter();offsets=[];maxdelta=0
 for k in range(i(204)):
  bp=i(208)+k*76
  for j in range(i(bp+64)):
   m=i(bp+72)+j*112
   for kind,n,offset in [('vertex',i(m+80),i(m+104)),('normal',i(m+92),i(m+108))]:
    assert 0<n<=16384 and offset>0 and offset+8*n<=len(b)
    for v in range(n):
     loc=offset+8*v;row=struct.unpack_from('<4B4b',b,loc);weights=row[:4];bones=row[4:];s=sum(weights);total[kind]+=1;hist[kind][s]+=1
     assert 253<=s<=257 and all((z>=0 and z<i(140)) if wt else (z==-1 or 0<=z<i(140)) for wt,z in zip(weights,bones)),(kind,v,row)
     delta=255-s
     if delta:
      mx=max(range(4),key=lambda q:weights[q]);new=weights[mx]+delta;assert 0<new<=255 and bones[mx]>=0
      b[loc+mx]=new;changed[kind]+=1;offsets.append(loc+mx);maxdelta=max(maxdelta,abs(delta))
     assert sum(b[loc:loc+4])==255 and b[loc+4:loc+8]==orig[loc+4:loc+8]
 assert len(set(offsets))==len(offsets);assert all(abs(b[o]-orig[o])<=2 for o in offsets)
 assert sum(a!=c for a,c in zip(orig,b))==len(offsets)
 p.write_bytes(b)
 result={'status':'pass','beforeSHA256':hashlib.sha256(orig).hexdigest(),'afterSHA256':hashlib.sha256(b).hexdigest(),'weightRows':dict(total),'changedRows':dict(changed),'priorSums':{k:dict(v) for k,v in hist.items()},'maxByteDelta':maxdelta,'scope':'Every vertex and normal row sums exactly 255. Only one largest weight byte per affected row changed; all bone indices, geometry, animation and textures unchanged.'}
 return result
if __name__=='__main__':print(json.dumps(normalize(sys.argv[1]),indent=2))
