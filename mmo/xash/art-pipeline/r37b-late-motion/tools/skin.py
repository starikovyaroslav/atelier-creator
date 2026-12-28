"""Read-only Studio v10 blend weights and RLE tracks, local xyz Euler and shortest-arc rotation interpolation."""
from pathlib import Path
import json,numpy as np,struct,hashlib,sys
from scipy.spatial.transform import Rotation
from hashlib import sha256
audit=json.load(open('brief/native-cast-audit.json'))
roles=['shift-ivo','tithe-sari-original','shift-resident','tithe-worker','tithe-watchman']
class Model:
 def __init__(self,D,name,variant=None):
  e=self.e=dict(audit['models'][name])
  if variant:
   b=self.b=(Path('native')/variant['file']).read_bytes()
   e.update(sha=variant['sha'],bytes=variant['bytes'],stride=variant['stride'])
   offset=struct.unpack_from('<i',b,168)[0]
   e['clips']=[dict(id=i,frames=struct.unpack_from('<i',b,offset+176*i+56)[0],animOffset=struct.unpack_from('<i',b,offset+176*i+124)[0],label=b[offset+176*i:offset+176*i+32].split(b'\0')[0].decode()) for i in range(17)]
  else:b=self.b=(Path(D)/e['uri'][1:]).read_bytes()
  assert sha256(b).hexdigest()==e['sha'] and len(b)==e['bytes']
  I=lambda o:struct.unpack_from('<i',b,o)[0]
  self.n=n=I(140);start=I(144);o=start+n*112;assert I(136)==-1073741824 and o+128*n==I(216)
  self.names=[b[p:p+32].split(b'\0')[0].decode() for p in range(start,o,112)]
  self.parent=[I(p+32) for p in range(start,o,112)]
  assert all(-1<=a<i for i,a in enumerate(self.parent))
  self.inverse=np.ndarray((n,3,4),'<f4',b,o,strides=(128,16,4)).astype(float)
  self.rest,self.scales=np.ndarray((n,2,6),'<f4',b,start+64,strides=(112,24,4)).astype(float).transpose(1,0,2)
  v=[];w=[]
  for i in range(I(204)):
   m=I(I(208)+76*i+72);nv=I(m+80)
   v.extend(np.ndarray((nv,3),'<f4',b,I(m+88)));w.extend(np.ndarray((nv,8),'u1',b,I(m+104)))
  self.v=np.c_[np.array(v),np.ones(len(v))]
  self.w=np.array(w)[:,:4].astype(float)/255;self.ids=np.array(w)[:,4:].astype(int)
  assert np.allclose(self.w.sum(1),1) and np.all((self.ids<n)|(self.w==0))
  self.ids[self.ids==255]=0
  self.bind=np.einsum('vkij,vj->vki',self.inverse[self.ids],self.v)
  self.bind=np.concatenate([self.bind,np.ones((*self.w.shape,1))],axis=2)*self.w[:,:,None]
  self.tracks=[];self.rot=[]
  for s in e['clips']:
   N=s['frames'];a=np.zeros((N,n,6))
   for i in range(n):
    p=s['animOffset']+12*i
    for k in range(6):
     offset=struct.unpack_from('<H',b,p+2*k)[0]
     if not offset:continue
     q=p+offset;values=[]
     while len(values)<N:
      valid,total=b[q:q+2];assert 0<valid<=total
      segment=list(struct.unpack_from('<'+'h'*valid,b,q+2));values+=segment+[segment[-1]]*(total-valid);q+=2*(1+valid)
     a[:,i,k]=values[:N]
   a=a*self.scales+self.rest;assert np.isfinite(a).all()
   self.tracks.append(a);self.rot.append(Rotation.from_euler('xyz',a[:,:,3:].reshape(-1,3)).as_quat().reshape(N,n,4))
  self.feet=[i for i,s in enumerate(self.names) if 'foot' in s.lower() or 'toe' in s.lower()]
  assert len(self.feet)==4
 def pose(self,seq,phase):
  a=self.tracks[seq];q=self.rot[seq];u=np.clip(np.atleast_1d(phase),0,1)*(len(a)-1);i=u.astype(int);j=np.minimum(i+1,len(a)-1);k=(u-i)[:,None,None]
  x=q[i];y=q[j];dot=np.sum(x*y,axis=2,keepdims=True);y=np.where(dot<0,-y,y);r=np.arccos(np.minimum(abs(dot),1-1e-12))
  rot=Rotation.from_quat((np.sin((1-k)*r)*x+np.sin(k*r)*y).reshape(-1,4)).as_matrix().reshape(len(u),self.n,3,3)
  M=np.broadcast_to(np.eye(4),(len(u),self.n,4,4)).copy()
  M[:,:,:3,:3]=rot;M[:,:,:3,3]=(a[i,:,:3]*(1-k)+a[j,:,:3]*k)
  for l,p in enumerate(self.parent):
   if p>=0:M[:,l]=M[:,p]@M[:,l]
  return M[:,:,:3,:]
 def skin(self,M):
  return sum(np.einsum('nvij,vj->nvi',M[:,self.ids[:,k]],self.bind[:,k]) for k in range(4))/36
 def feetAt(self,s,p):return self.pose(s,p)[:,:,:,3][:,self.feet]/36
if __name__=='__main__':
 for r in roles:
  m=Model(sys.argv[1],r);e=m.e
  print(r,len(m.v),len(m.tracks),sum(map(len,m.tracks)))
  if r not in roles[2:]:continue
  u=np.arange(1000)/1000;feet=m.feetAt(1,u);rest=m.feetAt(0,0);target=3/e['stride'];off=m.feetAt(1,(u+target)%1)
  loss=np.maximum(np.linalg.norm(feet-rest,axis=2),np.linalg.norm(off-rest,axis=2)).max(1)
  index=np.argmin(loss)
  print('phase',u[index],(u[index]+target)%1,'max',round(loss[index],3),'deltas',np.round((feet[index]-rest[0])[:,1:],2).tolist(),np.round((off[index]-rest[0])[:,1:],2).tolist())
  print('walk fwd1',np.round(feet[::100,0,1],3),'feet z',np.round(feet[::100,0,2],3))
