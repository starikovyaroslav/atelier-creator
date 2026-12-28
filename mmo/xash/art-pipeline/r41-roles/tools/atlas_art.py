"""Original R41 uniform atlas art. Project source Blender UV triangles to body-space placement.
No external images, use exact MIT donor base color for inherited folds only."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import distance_transform_edt
import json,sys
R=Path(__file__).resolve().parents[1]
def smooth(x,a,b):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def projection(d,mat,h,w):
 V,T,L,M,UV=(d[k] for k in ('V','T','L','M','UV'));xyz=np.zeros((h,w,3));mask=np.zeros((h,w),bool);nor=np.zeros((h,w,3))
 for ti in np.flatnonzero(M==mat):
  q=UV[L[ti]].copy();q[:,0]*=w-1;q[:,1]=(1-q[:,1])*(h-1);p=V[T[ti]];lo=np.maximum(0,np.floor(q.min(0)).astype(int));hi=np.minimum([w-1,h-1],np.ceil(q.max(0)).astype(int));A,B=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1));P=np.stack([A,B],-1);a,b,c=q;D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
  if abs(D)<1e-8:continue
  u=((P[...,0]-a[0])*(c[1]-a[1])-(P[...,1]-a[1])*(c[0]-a[0]))/D;v=((b[0]-a[0])*(P[...,1]-a[1])-(b[1]-a[1])*(P[...,0]-a[0]))/D;ok=(u>=-.015)&(v>=-.015)&(u+v<=1.015)
  if not ok.any():continue
  rows=B[ok];cols=A[ok];xyz[rows,cols]=p[0]+u[ok,None]*(p[1]-p[0])+v[ok,None]*(p[2]-p[0]);mask[rows,cols]=True;n=np.cross(p[1]-p[0],p[2]-p[0]);n/=max(np.linalg.norm(n),1e-10);nor[rows,cols]=n
 return xyz,nor,mask
def blend(out,color,alpha):out[:]=out*(1-alpha[...,None])+np.asarray(color)*alpha[...,None]
def box(x,z,cx,cz,wx,hz):return (abs(x-cx)<wx/2)&(abs(z-cz)<hz/2)
def line_diag(x,z,a,b,c,d,thick):
 ux=c-a;uz=d-b;t=np.clip(((x-a)*ux+(z-b)*uz)/(ux*ux+uz*uz),0,1);return ((x-a-t*ux)**2+(z-b-t*uz)**2)<thick**2
def glyph7(x,z,cx,cz,size):
 t=size*.08;return line_diag(x,z,cx-size*.23,cz+size*.3,cx,cz-size*.3,t)|line_diag(x,z,cx,cz-size*.3,cx+size*.23,cz+size*.3,t)|box(x,z,cx+size*.43,cz,t*2,size*.61)|box(x,z,cx+size*.65,cz,t*2,size*.61)
def nearline(a,t,w):return smooth(abs(a-t),w*2,w)
def author(role,name,base,xyz,N,mask):
 a=base.astype(float);x,y,z=xyz.transpose(2,0,1);front=(N[...,1]<-.35)&(y<-.045);back=(N[...,1]>.35)&(y>.04);ax=abs(x);shape=base.shape[:2];r,c=np.indices(shape);noise=(np.sin(r*2.941+c*.886)+np.sin(r*.27-c*.73)+np.sin(r*1.223+c*2.15))/3
 lum=a.mean(-1);detail=np.clip((lum-78)/90,-.55,.65);out=a.copy();body='body' in name;helm='helmet' in name;head='head' in name;tools='tools' in name
 if body:
  # Donor face/hands/boots unchanged anatomically; keep skin pixels and sole finish.
  skin=(a[...,0]>a[...,1]*1.18)&(a[...,1]>a[...,2]*1.07)&(a[...,0]>100)&(ax>.48);cloth=mask&~skin&(z>.015)
  if role=='raven':
   baseCol=np.array([52,57,60]);shade=1+detail*.50+noise*.055;new=baseCol*shade[...,None]
   # Formal yoke on both sides, structured maroon chest/back upper inset and shoulder stripes.
   yoke=cloth&(z>1.37)&(ax<.29);new[yoke]=np.array([81,36,37])*(1+detail[yoke,None]*.60+noise[yoke,None]*.07)
   lower=cloth&(z<1.01)&(ax<.25);new[lower]=np.array([37,43,46])*(1+detail[lower,None]*.65)
   blend(out,new,cloth.astype(float)*.98)
   # Long vertical closed coat, beveled lapel/fastening and side seams, not borrowed insignia.
   chest=cloth&front&(ax<.22)&(z>1.07)&(z<1.55)
   brass=np.array([142,115,67]);black=np.array([25,30,31]);
   borders=(nearline(ax,.127,.006)+nearline(ax,.139,.002))*(chest|((cloth&back)&(ax<.23)&(z>1.1)&(z<1.48)));blend(out,brass,np.clip(borders,0,1)*.86)
   seam=nearline(x,.018,.006)*chest;blend(out,black,seam*.9)
   for h in [1.12,1.22,1.32,1.42]:
    g=((x-.042)**2+(z-h)**2<.009**2)&chest;blend(out,[168,139,79],g.astype(float));g2=((x-.042)**2+(z-h+.004)**2<.004**2)&chest;blend(out,[74,61,40],g2.astype(float))
   plate=box(x,z,-.091,1.416,.093,.05)&chest;blend(out,[134,108,66],plate.astype(float));inner=box(x,z,-.091,1.416,.083,.039)&chest;blend(out,[39,43,43],inner.astype(float));blend(out,[195,167,106],(glyph7(x,z,-.102,1.416,.040)&inner).astype(float))
   # Original raised epaulet silhouette supported by same cloth; rank bars on upper shoulders.
   shoulder=cloth&(ax>.195)&(ax<.31)&(z>1.45);blend(out,[28,34,36],shoulder.astype(float)*.76)
   bars=shoulder&((nearline(ax,.215,.004)+nearline(ax,.238,.004)+nearline(ax,.261,.004))>.2);blend(out,brass,bars.astype(float)*.85)
   belt=cloth&(z>.91)&(z<.98)&(ax<.25);blend(out,[32,28,27],belt.astype(float)*.9)
  else:
   # Industrial insulated Vox workwear; warm neutral and cool teal distinction visible in native light.
   baseCol=np.array([86,94,88]);shade=1+detail*.50+noise*.08;new=baseCol*shade[...,None]
   lower=cloth&(z<.96)&(ax<.29);new[lower]=np.array([54,61,59])*(1+detail[lower,None]*.70);boot=cloth&(z<.255);new[boot]=np.array([38,42,40])*(1+detail[boot,None]*.60)
   pad=cloth&(z>1.15)&(z<1.50)&(ax<.225);new[pad]=np.array([103,112,97])*(1+detail[pad,None]*.45+noise[pad,None]*.06)
   blend(out,new,cloth.astype(float)*.96)
   chest=cloth&front&(ax<.22)&(z>1.06)&(z<1.52);backpad=cloth&back&(ax<.22)&(z>1.06)&(z<1.52)
   # Chromed/ceramic reinforced central panel, original padded quilting and heat seams.
   edge=(nearline(ax,.16,.006)+nearline(z,1.13,.004)+nearline(z,1.49,.004))*(chest|backpad);blend(out,[38,48,48],np.clip(edge,0,1)*.95)
   ribs=np.zeros(shape)
   for h in [1.19,1.26,1.33,1.40,1.47]:ribs+=nearline(z,h,.002)
   blend(out,[39,54,54],np.clip(ribs,0,1)*(chest|backpad)*.45)
   hoses=chest&((nearline(ax,.118,.007)+nearline(ax,.13,.002))>.32);blend(out,[37,66,67],hoses.astype(float));
   bands=cloth&(ax>.18)&(ax<.32)&(z>1.43);blend(out,[77,113,108],bands.astype(float)*.9)
   for q in [.208,.244,.28]:blend(out,[179,142,67],(bands&(nearline(ax,q,.003)>.3)).astype(float))
   label=box(x,z,-.085,1.392,.10,.060)&chest;blend(out,[26,43,43],label.astype(float));outline=label&~box(x,z,-.085,1.392,.090,.050);blend(out,[108,163,148],outline.astype(float));
   sig=np.zeros(shape,bool); points=[(-.119,1.39),(-.107,1.39),(-.098,1.411),(-.086,1.375),(-.077,1.405),(-.067,1.39),(-.052,1.39)]
   for (u,v),(q,w) in zip(points,points[1:]):sig|=line_diag(x,z,u,v,q,w,.0028)
   blend(out,[166,207,181],(sig&label).astype(float))
   patch=box(x,z,.095,1.37,.078,.050)&chest;blend(out,[132,109,66],patch.astype(float));patch2=box(x,z,.095,1.37,.067,.039)&chest;blend(out,[37,47,45],patch2.astype(float));blend(out,[180,159,99],(glyph7(x,z,.079,1.37,.035)&patch2).astype(float))
   collar=cloth&(z>1.49)&(ax<.16);blend(out,[40,55,53],collar.astype(float)*.86)
 elif helm:
  shade=1+detail*.55+noise*.08
  if role=='raven':
   crown=mask&(z>1.69);blend(out,np.array([52,43,44])*shade[...,None],crown.astype(float)*.98)
   trim=mask&(z>1.655)&(z<1.695);blend(out,[119,96,59],trim.astype(float)*.93)
   lower=mask&(z<1.655);blend(out,np.array([40,44,46])*shade[...,None],lower.astype(float)*.82)
   crest=mask&(ax<.024)&(z>1.72);blend(out,np.array([148,120,73])*shade[...,None],crest.astype(float)*.95)
   crestEdge=crest&(ax>.019);blend(out,[63,52,40],crestEdge.astype(float)*.8)
  else:
   blend(out,np.array([90,109,103])*shade[...,None],mask.astype(float)*.93)
   band=mask&(z>1.635)&(z<1.681);blend(out,[40,52,53],band.astype(float)*.95)
   ridge=mask&(ax<.022)&(z>1.714);blend(out,[177,143,69],ridge.astype(float)*.91)
   side=mask&(ax>.072)&(z>1.69)&(z<1.746);blend(out,[50,82,80],side.astype(float)*.82)
   emblem=mask&front&box(x,z,0,1.725,.065,.044);blend(out,[37,57,57],emblem.astype(float));blend(out,[163,190,168],(glyph7(x,z,-.011,1.725,.032)&emblem).astype(float))
 elif head:
  # Original faces retained. Age/work grime only on actual visible skin, not eyes/teeth/hair.
  skin=mask&(a[...,0]>a[...,1]*1.11)&(a[...,1]>a[...,2]*1.04)&(a[...,0]>95)
  cheek=skin&(z>1.57)&(z<1.69)&(ax>.028)&(ax<.09)&(y<-.02)
  if role=='raven':
   undertone=out*np.array([.92,.94,.96]);blend(out,undertone,skin.astype(float)*.52)
   lower=skin&(z>1.57)&(z<1.635)&(y<-.045);blend(out,[59,53,50],lower.astype(float)*(.13+.055*noise));blend(out,[91,71,65],cheek.astype(float)*(.10+.03*noise))
  else:blend(out,[104,91,76],cheek.astype(float)*(.13+.06*noise))
 elif tools:
  # Visual inert utility pouches and harness, keep original hardware shading, no functionality.
  shade=1+detail*.55+noise*.05;blend(out,np.array([58,64,61])*shade[...,None],mask.astype(float)*.73)
  stripe=mask&(z>.91)&(z<.96);blend(out,[122,100,63],stripe.astype(float)*.76)
 # Extend modified atlas boundaries by 2px to prevent seams; background beyond remains exact.
 dist,inds=distance_transform_edt(~mask,return_indices=True);g=(~mask)&(dist<=5.1);out[g]=out[inds[0][g],inds[1][g]]
 return np.clip(np.round(out),0,255).astype('u1')
for role in ['sigma']:
 d=np.load(R/'work'/role/'bind.npz');O=R/'work'/role/'art';O.mkdir(exist_ok=True)
 for i,name in enumerate(d['materials']):
  img=np.asarray(Image.open(R/'work'/role/(name+'.png')).convert('RGB'));h,w=img.shape[:2];xyz,N,mask=projection(d,i,h,w);out=author(role,name,img,xyz,N,mask);Image.fromarray(out).save(O/(name+'.png'));print(role,name,'mapped',mask.sum(),'change',np.mean(abs(out.astype(float)-img)),flush=True)
