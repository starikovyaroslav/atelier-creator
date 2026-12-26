"""Deterministic V66 role-pinned fixed-size idle-only stream patch. Exact other bytes remain.
Source quaternions are authored by Blender mathutils at the original key times."""
import sys,json,struct,hashlib,itertools,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
r=Path(__file__).resolve().parent;root=r.parent;sys.path.insert(0,str(root/'hive-r15'));from audit_native_skin import Mdl,quat
out=Path(sys.argv[1]);role=sys.argv[2];pins={'clerk':('a_8802dd3c9df9934582a4.mdl','8802dd3c9df9934582a4a33219e18f7f41f3fa56f17bd8171e27efde977ff3b1',8176),'resident':('a_8ae9938b46a272ef6170.mdl','8ae9938b46a272ef617076fb7fe2620c9c6742ade5f6c324ce6a3ebdb7197d57',8008)};fn,expected,capacity=pins[role];p=root/'hive-r25/hive-shift-v66-r25-ivo-relaxed-idle-checked-dist/xash/shift/cast'/fn;m=Mdl(p);assert hashlib.sha256(m.b).hexdigest()==expected
doc=json.loads((out/'authored-idle-tracks.json').read_text());assert doc['role']==role and doc['frames']==61 and doc['fps']==24 and doc['allOtherChannelSHAExact'];tracks=doc['tracks'];names=[b['name'] for b in m.bones];assert set(tracks)=={n for n in names if ('Hand' in n or 'Finger' in n)}
s=m.seqs[0];N=s['frames'];lo=s['anim'];hi=m.seqs[1]['anim'];assert hi-lo==capacity and N==61;orig=m.b[lo:hi]
def raw_stream(i,c):
 p=i*12;offset=struct.unpack_from('<H',orig,p+c*2)[0]
 if not offset:return None,np.zeros(N,dtype=int)
 q=p+offset;start=q;values=[]
 while len(values)<N:
  valid,total=orig[q:q+2];assert 0<valid<=total and q+2*(valid+1)<=len(orig)
  vals=list(struct.unpack_from('<'+'h'*valid,orig,q+2));values.extend(vals+[vals[-1]]*(total-valid));q+=2*(valid+1)
 return orig[start:q],np.array(values[:N],dtype=int)
def encode(vals):
 vals=list(map(int,vals));n=len(vals);assert n==N;best=[None]*(n+1);best[n]=(0,b'')
 for i in range(n-1,-1,-1):
  for j in range(i+1,n+1):
   k=j-1
   while k>i and vals[k]==vals[k-1]:k-=1
   valid=k-i+1;total=j-i;b=bytes((valid,total))+struct.pack('<'+'h'*valid,*vals[i:k+1]);cost=len(b)+best[j][0]
   if best[i] is None or cost<best[i][0]:best[i]=(cost,b+best[j][1])
 return best[0][1]
newvals={};rows=[]
for i,b in enumerate(m.bones):
 name=b['name']
 if name not in tracks:continue
 q=np.asarray(tracks[name]);origvals=np.stack([raw_stream(i,c)[1] for c in range(3,6)],axis=1);old=origvals*b['scale'][3:]+b['value'][3:];eul=Rotation.from_quat(q).as_euler('xyz');quant=[];errs=[]
 for f,v in enumerate(eul):
  cand=[]
  for x in [v,np.array([v[0]+math.pi,math.pi-v[1],v[2]+math.pi])]:
   x=x+2*math.pi*np.round((old[f]-x)/(2*math.pi))
   for k in itertools.product([-1,0,1],repeat=3):
    v2=x+2*math.pi*np.asarray(k);y=np.rint((v2-b['value'][3:])/b['scale'][3:]).astype(np.int64)
    if np.any(y<-32768) or np.any(y>32767):continue
    actual=b['value'][3:]+y*b['scale'][3:];err=(Rotation.from_quat(q[f]).inv()*Rotation.from_quat(quat(actual))).magnitude();cost=np.linalg.norm(actual-old[f])+err*50
    cand.append((cost,y,err))
  if not cand:raise RuntimeError(f'original-scale RANGE HOLD {name} frame{f}: {v.tolist()}')
  _,y,err=min(cand,key=lambda x:x[0]);quant.append(y);errs.append(math.degrees(err))
 quant=np.asarray(quant);assert max(errs)<.02;assert np.array_equal(quant[0],quant[-1]);newvals[i]=quant;rows.append(dict(bone=name,maxQuantizationErrorDeg=max(errs),minimum=quant.min(0).tolist(),maximum=quant.max(0).tolist()))
# Preserve every untouched channel's original compressed byte stream; new block may reorder streams only within idle.
block=bytearray(m.n*12);same=0;edited=0
for i,b in enumerate(m.bones):
 for c in range(6):
  old,_=raw_stream(i,c);data=encode(newvals[i][:,c-3]) if i in newvals and c>=3 else old
  if i in newvals and c>=3:edited+=1
  elif data is not None:same+=1
  if data is None:continue
  off=len(block)-i*12;assert 0<off<=65535;struct.pack_into('<H',block,i*12+c*2,off);block.extend(data)
size=len(block)
if size>len(orig):raise RuntimeError(f'fixed idle block capacity HOLD {size}>{len(orig)}')
block.extend(b'\0'*(len(orig)-len(block)));data=m.b[:lo]+block+m.b[hi:];q=out/'worker-weighted.mdl';q.write_bytes(data);assert data[:lo]==m.b[:lo] and data[hi:]==m.b[hi:] and len(data)==len(m.b)
B=Mdl(q);assert B.seqs==m.seqs and np.array_equal(B.bind(),m.bind())
# source authored quaternion readback from exact native sampled frame. Other native locals all exact.
untouched=0;maxError=0
for si,seq in enumerate(m.seqs):
 for f in np.arange(0,seq['frames']-1+.001,.5):
  a=m.values(seq,f);b=B.values(seq,f)
  for i,(x,y) in enumerate(zip(a,b)):
   assert np.array_equal(x[0],y[0])
   if si!=0 or i not in newvals:assert np.array_equal(x[1],y[1]),(si,f,i);untouched+=1
  if si==0 and f==int(f):
   for i in newvals:
    err=(Rotation.from_quat(tracks[names[i]][int(f)]).inv()*Rotation.from_quat(b[i][1])).magnitude()*180/math.pi;maxError=max(maxError,err)
# Mdl parser clamps final looping sample 1e-5 before endpoint, tolerance below .02 deg.
assert maxError<.02,maxError
proof=dict(role=role,status='exact fixed-size idle block patch',sourceSHA=hashlib.sha256(m.b).hexdigest(),candidateSHA=hashlib.sha256(data).hexdigest(),length=len(data),idleRange=[lo,hi],idleBlockEncoded=size,idleBlockCapacity=len(orig),editedRotationStreams=edited,untouchedExistingCompressedStreams=same,untouchedLocalPoseSamples=untouched,allBytesOutsideOriginalIdleRangeExact=True,allTranslationsBindModelAndNonIdleExact=True,allUnchangedIdleLocalRotationsExact=True,maxNativeAuthoredErrorDegrees=maxError,tracks=rows)
(out/'native-idle-patch.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print({k:v for k,v in proof.items() if k!='tracks'})
