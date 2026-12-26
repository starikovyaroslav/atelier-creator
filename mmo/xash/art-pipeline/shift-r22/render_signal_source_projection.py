"""Matched CPU source projection; NOT actual gameplay. Exact old/new evaluated meshes, actual native palettes and native BSP material surfaces; omitted other native models/lighting/actors. No game renderer."""
from pathlib import Path
import numpy as np,struct,json,math,zipfile,io,hashlib
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;parent=R.parent/'hive-r20/hive-shift-v61-r20-authority-lighting-checked-dist';B=(parent/'xash/shift/hive_shift_vii_art.bsp').read_bytes();assert hashlib.sha256(B).hexdigest()=='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121'
L=[B[q[0]:q[0]+q[1]] for q in [struct.unpack_from('<ii',B,4+8*i) for i in range(15)]];T=L[2];nt=struct.unpack_from('<i',T)[0];offs=struct.unpack_from('<'+'i'*nt,T,4);texnames=[T[o:o+16].split(b'\0')[0].decode() if o>=0 else '' for o in offs];vv=np.frombuffer(L[3],'<f4').reshape(-1,3);edges=np.frombuffer(L[12],'<u2').reshape(-1,2);se=np.frombuffer(L[13],'<i4');ti=list(struct.iter_unpack('<8f2i',L[6]));planes=np.array(list(struct.iter_unpack('<4fi',L[1])),float)
profile=json.load(open(parent/'xash/transport/material-packs.json'));rawTex={}
for g in profile['groups']:
 if g['id'].startswith('shift-'):
  with zipfile.ZipFile(parent/g['archive']) as z:
   for m in g['members']:
    if not m['name'].endswith('_normal.tga') and not m['name'].endswith('_luma.tga'):rawTex[m['name'][:-4]]=z.read(m['name'])
oldTex={}
for o in offs:
 if o<0:continue
 nm,w,h,*os=struct.unpack_from('<16s6I',T,o);name=nm.split(b'\0')[0].decode()
 if name in rawTex:im=np.asarray(Image.open(io.BytesIO(rawTex[name])).convert('RGB'))
 elif os[0]>0 and os[3]>0:
  end=o+os[3]+(w//8)*(h//8);count=struct.unpack_from('<H',T,end)[0];pals=np.frombuffer(T[end+2:end+2+count*3],np.uint8).reshape(-1,3);idx=np.frombuffer(T[o+os[0]:o+os[0]+w*h],np.uint8).reshape(h,w);im=pals[idx]
 else:im=np.full((16,16,3),20,np.uint8)
 oldTex[name]=(im,w,h)
faces=[]
for i,row in enumerate(struct.iter_unpack('<Hhihh4Bi',L[7])):
 pl,side,first,num,tx,*_=row;ids=[edges[abs(q),0 if q>=0 else 1] for q in se[first:first+num]];a=vv[ids];mn=a.min(0);mx=a.max(0);name=texnames[ti[tx][8]]
 if mn[0]>665 or mx[0]<238 or mn[1]>286 or mx[1]<-405 or name not in oldTex:continue
 faces.append(dict(face=i,vertices=a.tolist(),normal=(planes[pl,:3]*(-1 if side else 1)).tolist(),texture=name,uv=list(ti[tx])))
print('source faces',len(faces),flush=True)
kit=json.load(open(R/'kit/signal-kit-blender.proof.json'));native=json.load(open(R/'kit/signal-kit-native.proof.json'))['models'];models=[];oldModels=[];kitTextures={}
for e,g in zip(kit['groups'],native):
 raw=(R/'kit/native'/g['file']).read_bytes();nt,ix=struct.unpack_from('<2i',raw,180);textures={}
 for i in range(nt):
  w,h,o=struct.unpack_from('<3i',raw,ix+i*80+68);a=np.frombuffer(raw[o:o+w*h],np.uint8).reshape(h,w);pal=np.frombuffer(raw[o+w*h:o+w*h+768],np.uint8).reshape(256,3);textures[kit['materials'].index(g['materialIds'][i])]=pal[a];kitTextures[g['materialIds'][i]]=pal[a]
 a=np.load(R/'kit'/(e['id']+'.npz'));models.append((a['positions'],a['normals'],a['uv'],a['materials'],textures))
 raw=(parent/'xash/shift/service-kit'/g['file']).read_bytes();nt,ix=struct.unpack_from('<2i',raw,180);tex={}
 for i in range(nt):
  w,h,o=struct.unpack_from('<3i',raw,ix+i*80+68);a=np.frombuffer(raw[o:o+w*h],np.uint8).reshape(h,w);pal=np.frombuffer(raw[o+w*h:o+w*h+768],np.uint8).reshape(256,3);tex[i]=pal[a]
 a=np.load(R.parent/'hive-r14/assets/kit'/(e['id']+'.npz'));oldModels.append((a['positions'],a['normals'],a['uv'],a['materials'],tex))
W,H=720,410;HFOV=90;f=W/2/math.tan(math.radians(HFOV/2));light=np.array([.68,-.52,.52]);light/=np.linalg.norm(light)
class Raster:
 def __init__(self,eye,target):
  self.eye=np.array(eye,float);fwd=np.array(target,float)-self.eye;fwd/=np.linalg.norm(fwd);right=np.cross(fwd,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,fwd);self.mat=np.stack([right,up,fwd],axis=1);self.color=np.ones((H,W,3),np.uint8)*17;self.depth=np.full((H,W),1e9)
 def triangle(self,p,uv,n,tex,wrap=True,source=True):
  p=np.asarray(p,float);c=p.mean(0);n=np.array(n,float)
  if np.dot(self.eye-c,n)<1e-6:return
  a=(p-self.eye)@self.mat;verts=np.c_[a,uv]
  # Clip near z plane before projection.
  Q=[];near=.075
  for t,u in zip(verts,np.roll(verts,-1,axis=0)):
   ain=t[2]>=near;bin=u[2]>=near
   if ain:Q.append(t)
   if ain!=bin:Q.append(t+(u-t)*((near-t[2])/(u[2]-t[2])))
  if len(Q)<3:return
  # Deliberately neutralized same diagnostic light for all source geometry;
  # not a claim about actual baked game light or fog.
  shade=.95+.18*max(0,float(np.dot(n,light)))+.10*max(0,float(np.dot(n,[0,0,1])))
  for k in range(1,len(Q)-1):self.raster(np.array([Q[0],Q[k],Q[k+1]]),tex,wrap,shade)
 def raster(self,v,tex,wrap,shade):
  z=v[:,2];s=np.c_[W/2+f*v[:,0]/z,H/2-f*v[:,1]/z]
  mn=np.maximum(0,np.floor(s.min(0)).astype(int));mx=np.minimum([W-1,H-1],np.ceil(s.max(0)).astype(int))
  if (mx<mn).any():return
  x0,y0=mn;x1,y1=mx;Y,X=np.mgrid[y0:y1+1,x0:x1+1];X=X+.5;Y=Y+.5;a,b,c=s
  den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-8:return
  w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den;w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den;w2=1-w0-w1
  inv=w0/z[0]+w1/z[1]+w2/z[2];zz=np.divide(1,inv,out=np.full_like(inv,1e9),where=inv>0);depth=self.depth[y0:y1+1,x0:x1+1];valid=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(zz<depth-1e-5)
  if not valid.any():return
  weights=np.stack([w0[valid]/z[0],w1[valid]/z[1],w2[valid]/z[2]],axis=1);weights/=weights.sum(1,keepdims=True);uv=weights@v[:,3:5]
  if wrap:uv=uv%1
  else:uv=np.clip(uv,0,.9999)
  h,w=tex.shape[:2];rgb=tex[np.minimum(h-1,(uv[:,1]*h).astype(int)),np.minimum(w-1,(uv[:,0]*w).astype(int))]
  out=np.uint8(np.clip(rgb.astype(float)*shade,0,255));self.color[y0:y1+1,x0:x1+1][valid]=out;depth[valid]=zz[valid]
 def draw(self,new):
  for a in faces:
   p=np.array(a['vertices'],float)/36;n=np.array(a['normal']);t=a['texture'];tex,w,h=oldTex[t];axis=np.array(a['uv'][:8]).reshape(2,4);uv=(p*36@axis[:,:3].T+axis[:,3])/np.array([w,h])
   for k in range(1,len(p)-1):self.triangle(p[[0,k,k+1]],uv[[0,k,k+1]],n,tex)
  for pos,norm,uv,mat,tex in (models if new else oldModels):
   for i,p in enumerate(pos):
    n=norm[i].mean(0);uv1=uv[i].copy();uv1[:,1]=1-uv1[:,1];self.triangle(p,uv1,n,tex[int(mat[i])],False,False)
  return Image.fromarray(self.color)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def title(d,p,s,size=20,fill=(223,211,190),bold=False):d.text(p,s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=fill)
stations=[('01 / service long axis (actual predecessor pose)',[409.75/36,-317.88/36,64.03/36],[14,3.9,64.03/36]),('02 / service mid, outer equipment',[425.84/36,-102.09/36,64.03/36],[17.9,-1.0,2.5]),('03 / opposite supported wall',[12.2,0,64.03/36],[7.3,-.5,2.3]),('04 / terminal approach',[14,1.5,64.03/36],[14,7.2,3.2])]
sheet=Image.new('RGB',(1480,1955),(24,28,29));d=ImageDraw.Draw(sheet);title(d,(20,9),'R22  /  SIGNAL CATHEDRAL  —  SOURCE GEOMETRY DIAGNOSTIC',28,bold=True);title(d,(20,45),'OFFLINE CPU PROJECTION, NOT GAMEPLAY — same neutral diagnostic light; old/new real native indexed palettes.',17,(195,162,105));title(d,(20,70),'Other native props, actual lightmaps, actors and terminal intentionally absent; actual mobile/desktop game check pending.',16)
for i,(name,eye,target) in enumerate(stations):
 y=104+i*443;title(d,(20,y),name,18,bold=True);title(d,(520,y),'CURRENT R14',16);title(d,(1170,y),'R22 CANDIDATE',16)
 for col,new in enumerate([False,True]):
  a=Raster(eye,target).draw(new);x=20+col*730;sheet.paste(a,(x,y+25));d.rectangle((x,y+25,x+W-1,y+25+H-1),outline=(76,87,84))
 title(d,(20,1880),'Decoded native material palette:',16)
 x=20
 for name in kit['materials']:
  if name not in kitTextures:continue
  a=Image.fromarray(kitTextures[name]).resize((62,43));sheet.paste(a,(x,1907));title(d,(x+67,1911),name,12);x+=181
sheet.save(R/'R22-signal-source-diagnostic.png');print('source diagnostic saved',flush=True)
