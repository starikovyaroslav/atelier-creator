"""Read-only exact V74 epilogue/Veredict native BSP and proposed anchor audit. No models authored, no renderer."""
from pathlib import Path
import hashlib,json,numpy as np,struct,math
R=Path('work');D=Path(__import__('sys').argv[1]);manifest=json.load(open(D/'hive-build-manifest.json'));assert hashlib.sha256((D/'hive-build-manifest.json').read_bytes()).hexdigest()=='1a7d9c9c2966304b8dd706f907b2a4fd466989782d41d4a559821385cfe36ff0';by={x['path']:x for x in manifest['files']}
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
E=World('epilogue');V=World('verdict');print('exact BSP',E.sha,V.sha)
# Actual R34 itinerary anchors, conservative native centers; optional routes used for actual later proof.
# Board target is at (0,0,9), normal approach southern side z11; Ivo x-12,z0, final vista x0,z-20.
route=[(0,0,20),(0,0,11.8),(-12,0,12),(-12,0,2.8),(-10,0,-8),(0,0,-8),(0,0,-17.2)]
# Preserve both existing NPC ambulatory corridors, not just objectives.
npcs={'resident-a':[(-14,0,6),(-11,0,6)],'resident-b':[(9,0,-5),(12,0,-5)],'ivo':[(-12,0,0),(-12,0,2.8)],'sari':[(12,0,2),(12,0,3)]}
# Exact physical face coords derived source and BSP integer rounding, confirm actual support via sampling.
facades=[]
for sign in [-1,1]:
 for z in [-15,-5,5,15]:
  facades.append({'side':sign,'centreZ':z,**E.rect_support(0,sign*547/36,-sign,[(.12,3.3),(z-2.8,z+2.8)])})
# Existing native sealed rear brass base and cool surface; facing +z (towards player), actual interface near z=-23.15.
rear=[]
for i,f in enumerate(E.surface_summary()):
 if f['texture']=='AT_COOL' and f['normal'][2]>.9 and f['max'][2]<-22:
  lo,hi=f['min'],f['max'];probe=E.rect_support(2,lo[2],1,[(lo[0]+.05,hi[0]-.05),(lo[1]+.05,hi[1]-.05)]);rear.append(dict(face=f['face'],bounds=[lo,hi],**probe))
# Proposed safe origin options for high modular relief / canopy fascia. Actual model origins may be recentered, no final asset yet.
origins=[]
for x in [-14.45,14.45]:
 for z in [-15,-5,5,15]:origins.append({'family':'tenement','sample':E.origin([x,3.15,z])})
for x in [-8,8]:origins.append({'family':'canopy','sample':E.origin([x,3.05,-8.5])})
for x in [-15.18,-10.5,-3.5,3.5,10.5,15.18]:origins.append({'family':'vista','sample':E.origin([x,4.2,-21.6])})
# Proposed extra local practical light slots, native air only and no globally new lights.
lamps=[[-8,3.05,-8.5],[8,3.05,-8.5],[-10,4.2,-21.6],[10,4.2,-21.6]]
# Physical canopy/tenement support moat: native point-hull occupied height at XY on ground route excluding actual known geometry.
X=np.arange(-15,15.01,.25);Z=np.arange(-15,15.01,.25);xx,zz=np.meshgrid(X,Z,indexing='ij');xy=np.c_[xx.ravel(),zz.ravel()];top=np.zeros(len(xy));
for y in np.arange(.02,9,.05):
 p=np.c_[xy[:,0],np.full(len(xy),y),xy[:,1]];solid=E.query(p,0)==-2;top=np.where(solid,y,top)
t=top.reshape(xx.shape);canopy=[]
for x in [-8,8]:
 mask=(abs(xx-x)<=6)&(zz>=-16)&(zz<=-3)&~((abs(xx-x)<=3.1)&(zz>=-12.1)&(zz<=-6.9));a=t[mask];canopy.append({'side':x,'moatGridPositions':int(mask.sum()),'maxOutsideCanopyNativeHeightMeters':float(a.max()),'positionsAbove1m':int((a>1).sum()),'note':'sampled 0.25m XY/0.05m Z; actual crouch-jump attempts still required'})
# Static 1600u cutoff and far camera distances: use proposed dynamic fixed slots for whole-hall atlas/panorama,
# not relying on individual static model culling. Existing short-range decor unaffected.
views=[(0,1.78,20),(0,1.78,11),(-12,1.78,0),(0,1.78,-20),(0,5,16),(0,3,18)]
# Exhaustive coarse floor-center reachable sampling across the whole room, conservative no nav connectivity assumption.
X,Z=np.meshgrid(np.arange(-21.5,21.51,.5),np.arange(-23.5,23.51,.5),indexing='ij');P=np.c_[X.ravel(),np.full(X.size,36.03/36),Z.ravel()];air=E.query(P,1)==-1;eyes=P[air]+[0,28/36,0]
distance=[dict(family=a['family'],origin=a['sample']['world'],maxRouteEyeDistance=max(math.dist(a['sample']['world'],p) for p in views),maxCoarseReachableEyeDistance=float(np.linalg.norm(eyes-np.array(a['sample']['world']),axis=1).max()),coarseEyePositionsBeyond1600Units=int((np.linalg.norm(eyes-np.array(a['sample']['world']),axis=1)>1600/36).sum())) for a in origins]
q={'mapPins':{'epilogue':E.sha,'verdict':V.sha},'stageManifest':hashlib.sha256((D/'hive-build-manifest.json').read_bytes()).hexdigest(),'mapSource':'exact main 7c3be715…, build_hive_chapters.py and layout files independently pinned','nativeEpMap':{'faces':len(E.faces),'planes':len(E.P),'headNodes':list(E.heads),'models':len(E.l[14])//64,'lightmapBytes':len(E.l[8]),'sourceLightAllocationsMatched':sum(b==c for (_,b),(c,_) in zip(E.ranges,E.ranges[1:])),'sourceLightAllocationsTotalPairs':len(E.ranges)-1,'textureNames':E.textures},'nativeVerdictMap':{'faces':len(V.faces),'planes':len(V.P),'models':len(V.l[14])//64},'route':E.route(route),'npcRouteReadOnly':{k:E.route(v) for k,v in npcs.items()},'facadeLowAttachmentSamples':facades,'northVistaExactPaneSamples':rear,'nativeOriginLightingCandidates':origins,'extraLightLocations':[(p,int(E.query([p],0)[0])) for p in lamps],'canopySupportMoat':canopy,'staticCutoffAnalysis':distance,'disclosure':'Planning probes only, no authored mesh and no rendered candidate. Native hull center support and exact existing surface planes are independently audited; final authored triangle-level support, jump/crouch accessible volume, model origin light, fixed slots and true baseline/candidate art remain release gates. No BSP change.'}
(R/'native-audit.json').write_text(json.dumps(q,indent=2)+'\n');(R/'epilogue-native-faces.json').write_text(json.dumps(E.surface_summary(),indent=2)+'\n');print(json.dumps({k:q[k] for k in ['mapPins','nativeEpMap','route','npcRouteReadOnly','facadeLowAttachmentSamples','northVistaExactPaneSamples','extraLightLocations','canopySupportMoat']},indent=2))
