"""Audit corrected native BSP light endpoints and actual baked RGB luxels.
This is source/device-independent BSP evidence, not actual browser art.
"""
import json,sys,hashlib,math,struct
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent.parent/'arrakis-r3/source'));from check_arrakis_r3_static import BSP
from tithe_crane_landmark import spots,native
old=BSP(P.parent/'witness-facade-r2/candidate/hive_tithe.bsp');held=BSP(P/'lighting-coordinate-hold/candidate/hive_tithe.bsp');new=BSP(P/'candidate/hive_tithe.bsp')
def point(q):return native((q[0],q[2],q[1]))
defs=new.entities();rows=[]
for i,(o,t,c,p,cone,cone2) in enumerate(spots()):
 tag='tithe_crane_spot_'+str(i);light=next(x for x in defs if x.get('classname')=='light_spot' and x.get('target')==tag);target=next(x for x in defs if x.get('targetname')==tag);a=tuple(map(int,light['origin'].split()));b=tuple(map(int,target['origin'].split()));assert a==point(o) and b==point(t)
 assert new.contents(a,0)==-1,(tag,a,'light inside solid')
 n=math.ceil(math.dist(a,b));first=None
 for k in range(n+1):
  q=tuple(x+(y-x)*k/n for x,y in zip(a,b))
  if new.contents(q,0)!=-1 and first is None:first={'fraction':k/n,'point':q}
 if i<2:assert first is None,(tag,'floor ray blocked',first)
 else:assert first is None or first['fraction']>=.70,(tag,'motor rim ray blocked before target',first)
 rows.append(dict(tag=tag,originNative=a,targetNative=b,originWorld=o,targetWorld=t,color=c,power=p,raySamples=n+1,firstSolid=first))
def floor_sampler(bsp):
 verts=list(struct.iter_unpack('<3f',bsp.lump(3)));edges=list(struct.iter_unpack('<2H',bsp.lump(12)));surf=list(struct.iter_unpack('<i',bsp.lump(13)));tex=list(struct.iter_unpack('<8f2i',bsp.lump(6)));faces=list(struct.iter_unpack('<Hhihh4Bi',bsp.lump(7)));light=bsp.lump(8);parts=[]
 for plane,side,first,n,ti,*tail in faces:
  off=tail[-1]
  if off<0:continue
  pp=[]
  for j in range(first,first+n):
   e=surf[j][0];pp.append(verts[edges[abs(e)][0 if e>=0 else 1]])
  v=np.asarray(pp); 
  if abs(v[:,2]).max()>1e-4 or len(v)<3:continue
  # Only floor at z=0 with nondegenerate XY polygon.
  if np.ptp(v[:,0])<.1 or np.ptp(v[:,1])<.1:continue
  uv=np.asarray(tex[ti][:8]).reshape(2,4);st=v@uv[:,:3].T+uv[:,3]
  lo=np.floor(st.min(0)/16);hi=np.ceil(st.max(0)/16);sz=(hi-lo+1).astype(int);w,h=sz
  assert off+w*h*3<=len(light),(off,w,h,len(light))
  parts.append((v,uv,lo,w,h,off,np.min(v[:,:2],axis=0),np.max(v[:,:2],axis=0)))
 def sample(x,z):
  pt=np.array([x*36,-z*36,0.]);xy=pt[:2]
  for v,uv,lo,w,h,off,mn,mx in parts:
   if np.any(xy<mn-.01) or np.any(xy>mx+.01):continue
   p0=v[:,:2];p1=np.roll(p0,-1,axis=0);cross=(p1[:,0]-p0[:,0])*(xy[1]-p0[:,1])-(p1[:,1]-p0[:,1])*(xy[0]-p0[:,0])
   if not (np.all(cross>=-.1) or np.all(cross<=.1)):continue
   ij=np.rint((uv[:,:3]@pt+uv[:,3])/16-lo).astype(int);ix,iy=ij
   ix=np.clip(ix,0,w-1);iy=np.clip(iy,0,h-1);i=off+(iy*w+ix)*3;return tuple(light[i:i+3])
  raise ValueError(f'No floor lightmap at {x},{z}')
 return sample
a= floor_sampler(old);h=floor_sampler(held);n=floor_sampler(new);samples=[]
for x in (-3,-2.5,-2,-1.5,-1,-.5,0,.5,1,1.5,2,2.5,3):
 for z in (7.5,8,8.5,9,9.5,10,10.5,11):
  aa,hh,nn=a(x,z),h(x,z),n(x,z);samples.append(dict(x=x,z=z,prior=aa,held=hh,corrected=nn,deltaCorrectedHeld=[v-u for u,v in zip(hh,nn)]))
west=[r for r in samples if -2.5<=r['x']<=-.5 and 8<=r['z']<=10];east=[r for r in samples if .5<=r['x']<=2.5 and 8<=r['z']<=10]
mean=lambda rr,key:np.mean([r[key] for r in rr],axis=0)
w=mean(west,'deltaCorrectedHeld');e=mean(east,'deltaCorrectedHeld');print('west corrected-held RGB',w,'east',e,flush=True)
# Actual task spots add light in both local regions, warmer red-dominant
# west vs cooler blue/green east, rather than uniform brightness.
assert w.mean()>2 and e.mean()>2,(w,e)
# Teal can be green-dominant after interreflection with warm pool.
# Require cooler blue:red / green:red ratios east, not arbitrary B>R.
assert w[0]>w[2] and e[1]>e[0] and e[2]/e[0]>w[2]/w[0]+.15 and e[1]/e[0]>w[1]/w[0]+.10,(w,e)
j=dict(status='native-corrected-spot-ray-and-baked-color-pass',candidateBspSHA256=hashlib.sha256((P/'candidate/hive_tithe.bsp').read_bytes()).hexdigest(),nativeLights=rows,floorSamples=samples,westDeltaRGB=w.tolist(),eastDeltaRGB=e.tolist(),scope='Actual compiled BSP luxels and native world ray proof only; not browser screenshot or runtime effects.')
(P/'crane-lighting.proof.json').write_text(json.dumps(j,indent=2));print('PASS',len(samples))
