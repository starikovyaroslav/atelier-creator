"""Raster source native UV foot coverage in actual geometry space. This fixes mismatching side leather.
Also build source-aligned reinforced trouser knees with original fold and scuff channels."""
from pathlib import Path
import sys,numpy as np
from PIL import Image
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'hive-r15'));from audit_native_skin import Mdl
M=Mdl(R.parent/'hive-r16/ivo/clerk-native/worker-weighted.mdl');p=M.parts[1];v=p['pos']/36;uv=p['uv'];pos=v[p['tri']];h=w=512;coords=np.zeros((h,w,3),float);count=np.zeros((h,w),int);eligible=np.zeros((h,w),int);skin=np.zeros((h,w),bool)
# UV source actual triangle barycentric mask, all source UV overlaps counted.
for q,P in zip(uv,pos):
 x0=max(0,int(q[:,0].min()));x1=min(w-1,int(q[:,0].max()));y0=max(0,int(q[:,1].min()));y1=min(h-1,int(q[:,1].max()));den=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1]);
 if not den:continue
 yy,xx=np.mgrid[y0:y1+1,x0:x1+1];A=((q[1,1]-q[2,1])*(xx-q[2,0])+(q[2,0]-q[1,0])*(yy-q[2,1]))/den;B=((q[2,1]-q[0,1])*(xx-q[2,0])+(q[0,0]-q[2,0])*(yy-q[2,1]))/den;C=1-A-B;inside=(A>=-1e-5)&(B>=-1e-5)&(C>=-1e-5);xyz=A[...,None]*P[0]+B[...,None]*P[1]+C[...,None]*P[2];Y=yy[inside];X=xx[inside];z=xyz[...,2];count[Y,X]+=1;coords[Y,X]+=xyz[inside];eligible[Y,X]+=(z[inside]<.145);skin[Y,X]|=(np.abs(xyz[...,0][inside])>.37)&(z[inside]>1.18)
coords/=np.maximum(count,1)[...,None];foot=(count>0)&(eligible==count)&~skin
# Include nearest texture padding by bounded one-pixel dilate, never change protected UV skin.
from PIL import ImageFilter
foot=np.asarray(Image.fromarray(foot.astype('uint8')*255).filter(ImageFilter.MaxFilter(3)))>0;foot&=~skin
O=R/sys.argv[-1];orig=np.asarray(Image.open(R.parent/'hive-r16/ivo/native/m103_body.png').convert('RGB'));out=np.asarray(Image.open(O/'m103_body.png').convert('RGB')).copy();l=orig.astype(float)@np.array([.299,.587,.114]);a=out.astype(float);rng=np.random.default_rng(423);old=orig.astype(float);redcloth=(old[:,:,0]-old[:,:,1]>7)&(old[:,:,0]-old[:,:,2]>8);foot &= (~redcloth)&(l>27);a[foot]=[65,66,58]+(l[foot]-100)[:,None]*.60+rng.normal(0,1.2,(h,w))[foot,None];
# Source 3D knee skin-space front-facing z .38–.64m. Continuous smooth blend, no fake unrelated decal.
X,Y,Z=coords[:,:,0],coords[:,:,1],coords[:,:,2];u=np.clip((Z-.38)/.26,0,1);knee=(count>0)&(Z>.38)&(Z<.64)&(Y<-.025)&~skin;blend=np.sin(np.pi*u)**1.3*np.clip((-Y-.025)/.055,0,1);f=np.array([72,78,65])+(l-55)[...,None]*.75;a[knee]=a[knee]*(1-blend[knee,None]*.6)+f[knee]*blend[knee,None]*.6
# Exact source arm/hand UV protected. Original alpha/UV unchanged.
assert np.array_equal(np.clip(a,0,255).astype('uint8')[skin],out[skin]);Image.fromarray(np.clip(a,0,255).astype('uint8')).save(O/'m103_body.png');print('foot-pixels',foot.sum(),'knee',knee.sum(),'protected skin',skin.sum())
