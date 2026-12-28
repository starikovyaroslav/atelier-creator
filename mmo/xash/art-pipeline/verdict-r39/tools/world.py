"""Read-only exact V74 epilogue/Veredict native BSP and proposed anchor audit. No models authored, no renderer."""
from pathlib import Path
import hashlib,json,numpy as np,struct,math
R=Path('work');D=Path(__import__('sys').argv[1]);manifest=json.load(open(D/'hive-build-manifest.json'));assert hashlib.sha256((D/'hive-build-manifest.json').read_bytes()).hexdigest()=='cf9874ec559f26523b04b72c7614f27a10d414184184314e2ddcfcdef4ff7549';by={x['path']:x for x in manifest['files']}
class World:
 def __init__(self,zone):
  self.zone=zone;path=f'xash/worlds/hive/{zone}/hive_{zone}.bsp';b=(D/path).read_bytes();self.sha=hashlib.sha256(b).hexdigest();assert self.sha==by[path]['sha256'];self.b=b;self.l=[b[o:o+n] for o,n in [struct.unpack_from('<ii',b,4+i*8) for i in range(15)]];l=self.l;self.P=np.array(list(struct.iter_unpack('<4fi',l[1])))[:,:4];self.N=np.array(list(struct.iter_unpack('<ihh6hHH',l[5])))[:,:3].astype(int);self.C=np.array(list(struct.iter_unpack('<ihh',l[9]))).astype(int);self.L=np.array(list(struct.iter_unpack('<ii6hHH4B',l[10])))[:,0].astype(int);self.heads=struct.unpack_from('<9f7i',l[14])[9:13];self.nodes=list(struct.iter_unpack('<ihh6hHH',l[5]));self.verts=np.array(list(struct.iter_unpack('<3f',l[3])),dtype=float);self.edges=list(struct.iter_unpack('<2H',l[12]));self.surf=[x[0] for x in struct.iter_unpack('<i',l[13])];self.info=list(struct.iter_unpack('<8f2i',l[6]));self.faces=list(struct.iter_unpack('<Hhihh4Bi',l[7]));self.F=[];tex=l[2];self.textures=[]
  for i in range(struct.unpack_from('<i',tex)[0]):
   off=struct.unpack_from('<i',tex,4+i*4)[0];self.textures.append(tex[off:off+16].split(b'\0')[0].decode() if off>=0 else '?')
  for pl,side,first,c,ti,s0,s1,s2,s3,off in self.faces:
   a=self.info[ti];uv=np.array(a[:8]).reshape(2,4);vs=np.array([self.verts[self.edges[abs(e)][0 if e>=0 else 1]] for e in self.surf[first:first+c]]);st=vs@uv[:,:3].T+uv[:,3];lo=np.floor(st.min(axis=0)/16)*16;hi=np.ceil(st.max(axis=0)/16)*16;dim=((hi-lo)/16+1).astype(int);styles=[x for x in [s0,s1,s2,s3] if x!=255];norm=self.P[pl,:3]*(1 if side==0 else -1);self.F.append((uv,lo,hi,dim,off,styles,a[9],vs,norm,self.textures[a[8]]))
  self.ranges=sorted((f[4],f[4]+int(np.prod(f[3]))*3*len(f[5])) for f in self.F if f[4]>=0)
 def native(self,world):
  q=np.asarray(world,float).reshape(-1,3);return q[:,[0,2,1]]*np.array([36,-36,36])
 def query(self,world,h=0):
  q=self.native(world);idx=np.full(len(q),self.heads[h],dtype=int);T=self.N if h==0 else self.C
  while np.any(idx>=0):
   a=np.flatnonzero(idx>=0);rows=T[idx[a]];planes=self.P[rows[:,0]];front=np.einsum('ij,ij->i',q[a],planes[:,:3])>=planes[:,3];idx[a]=np.where(front,rows[:,1],rows[:,2])
  return self.L[-idx-1] if h==0 else idx
 def trace_light(self,i,start,end):
  if i<0:return None
  n=self.nodes[i];plane=self.P[n[0]];a=float(start@plane[:3]-plane[3]);b=float(end@plane[:3]-plane[3]);side=int(a<0)
  if int(b<0)==side:return self.trace_light(n[1+side],start,end)
  mid=start+(a/(a-b))*(end-start);hit=self.trace_light(n[1+side],start,mid)
  if hit is not None:return hit
  for j in range(n[9],n[9]+n[10]):
   uv,lo,hi,dim,off,styles,flag,*_=self.F[j]
   if flag&1:continue
   st=uv[:,:3]@mid+uv[:,3]
   if np.any(st<lo) or np.any(st>hi):continue
   if off<0:return dict(face=j,point=mid.tolist(),rgb=[0,0,0],verifiedAllocation=False)
   ij=np.floor((st-lo)/16+.5).astype(int);p=off+3*(ij[1]*dim[0]+ij[0]);next_off=min((x for x,y in self.ranges if x>off),default=len(self.l[8]));ok=(next_off-off)==np.prod(dim)*3*len(styles);rgb=list(self.l[8][p:p+3]);return dict(face=j,point=mid.tolist(),rgb=rgb,verifiedAllocation=bool(ok))
  return self.trace_light(n[2-side],mid,end)
 def origin(self,p):
  start=self.native([p])[0]+[0,0,8];q=np.asarray([p]);up=q+[0,8/36,0];return dict(world=p,originContents=int(self.query(q,0)[0]),sourceContents=int(self.query(up,0)[0]),hit=self.trace_light(self.heads[0],start,start-[0,0,2048]))
 def rect_support(self,axis,coord,sgn,ranges):
  # sample proposed solid interface exactly at actual BSP plane ±4cm; no claim geometry exists yet.
  axes=[x for x in range(3) if x!=axis];A,B=np.meshgrid(np.linspace(*ranges[0],18),np.linspace(*ranges[1],18),indexing='ij');p=np.zeros((A.size,3));p[:,axis]=coord;p[:,axes[0]]=A.ravel();p[:,axes[1]]=B.ravel();normal=np.zeros(3);normal[axis]=sgn
  inner=self.query(p-normal*.04);outer=self.query(p+normal*.04);return dict(axis=axis,interface=coord,normalSign=sgn,ranges=ranges,samples=len(p),innerSolid=int((inner==-2).sum()),outerAir=int((outer==-1).sum()))
 def route(self,points):
  rows=[]
  for a,b in zip(points,points[1:]):
   a=np.array(a);b=np.array(b);d=np.linalg.norm(b-a);p=a+np.linspace(0,1,max(2,int(d/.025)+1))[:,None]*(b-a);stand=self.query(p+[0,36.03/36,0],1);duck=self.query(p+[0,18.03/36,0],3);rows.append({'from':a.tolist(),'to':b.tolist(),'points':len(p),'standBlocked':int((stand!=-1).sum()),'crouchBlocked':int((duck!=-1).sum()),'nativeGroundSupported':int((self.query(p-[0,.04,0],0)==-2).sum()),'groundSurfaceAir':int((self.query(p+[0,.04,0],0)==-1).sum())})
  return rows
 def surface_summary(self):
  rows=[]
  for i,f in enumerate(self.F):
   vs=f[-3]/36;vs=vs[:,[0,2,1]]*np.array([1,1,-1]);n=f[-2][[0,2,1]]*np.array([1,1,-1]);rows.append({'face':i,'texture':f[-1],'min':vs.min(0).round(5).tolist(),'max':vs.max(0).round(5).tolist(),'normal':n.round(5).tolist()})
  return rows
