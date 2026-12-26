"""Offline CPU texture projection, NOT gameplay or renderer. V58 exact BSP
surfaces and Blender-evaluated geometry with actual decoded native model
palette. Old non-BSP models, real game lighting/actors intentionally omitted.
Matched cameras, same diagnostic light. Used only to review material/shape."""
from pathlib import Path
import numpy as np,struct,json,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];B=(R.parent/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp').read_bytes()
L=[B[q[0]:q[0]+q[1]] for q in [struct.unpack_from('<ii',B,4+8*i) for i in range(15)]];T=L[2];n=struct.unpack_from('<i',T)[0];offs=struct.unpack_from('<'+'i'*n,T,4)
P0=R.parent/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/materials';faces=json.load(open(R/'archive-source.json'))['faces'];newFaces={a['face']:a['new'] for rows in json.load(open(R/'archive-visible-faces.json'))['groups'].values() for a in rows}
oldTex={}
for o in offs:
 if o<0:continue
 nm,w,h,*os=struct.unpack_from('<16s6I',T,o);name=nm.split(b'\0')[0].decode()
 p=P0/(name+'.tga')
 if p.exists():im=np.asarray(Image.open(p).convert('RGB'))
 else:
  end=o+os[3]+(w//8)*(h//8);count=struct.unpack_from('<H',T,end)[0];pals=np.frombuffer(T[end+2:end+2+count*3],np.uint8).reshape(-1,3);idx=np.frombuffer(T[o+os[0]:o+os[0]+w*h],np.uint8).reshape(h,w);im=pals[idx]
 oldTex[name]=(im,w,h)
newTex={p.stem:(np.asarray(Image.open(p).convert('RGB')),128,128) for p in (R/'materials').glob('R19_*.tga') if not p.stem.endswith('_normal')}
kit=json.load(open(R/'kit/archive-kit-blender.proof.json'));native=json.load(open(R/'kit/archive-kit-native.proof.json'))['models'];models=[]
kitTextures={}
for e,g in zip(kit['groups'],native):
 raw=(R/'kit/native'/g['file']).read_bytes();nt,ti=struct.unpack_from('<2i',raw,180);assert nt==len(g['materialIds'])
 textures={}
 for i in range(nt):
  w,h,o=struct.unpack_from('<3i',raw,ti+i*80+68);a=np.frombuffer(raw[o:o+w*h],np.uint8).reshape(h,w);pal=np.frombuffer(raw[o+w*h:o+w*h+768],np.uint8).reshape(256,3);textures[kit['materials'].index(g['materialIds'][i])]=pal[a];kitTextures[g['materialIds'][i]]=pal[a]
 a=np.load(R/'kit'/(e['id']+'.npz'));models.append((a['positions'],a['normals'],a['uv'],a['materials'],textures))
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
   p=np.array(a['vertices'],float)/36;n=np.array(a['normal']);t=a['texture'];tex,w,h=newTex[newFaces[a['face']]] if new and a['face'] in newFaces else oldTex[t];axis=np.array(a['uv'][:8]).reshape(2,4);uv=(p*36@axis[:,:3].T+axis[:,3])/np.array([w,h])
   for k in range(1,len(p)-1):self.triangle(p[[0,k,k+1]],uv[[0,k,k+1]],n,tex)
  if new:
   for pos,norm,uv,mat,tex in models:
    for i,p in enumerate(pos):
     n=norm[i].mean(0);uv1=uv[i].copy();uv1[:,1]=1-uv1[:,1];self.triangle(p,uv1,n,tex[int(mat[i])],False,False)
  return Image.fromarray(self.color)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def title(draw,p,s,size=23,fill=(222,211,190),bold=False):draw.text(p,s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=fill)
stations=[
 ('01 • LOWER RECORDS APPROACH',[-13.6,-13.1,1.78],[-17.9,-13.50,2.10]),
 ('02 • STAIR WAYFINDING',[-14.8,-7,2.53],[-17.92,-6.82,2.85]),
 ('03 • UPPER ARCHIVE RACK WALL',[-12,1.1,4.78],[-12.5,7.05,4.85])]
sheet=Image.new('RGB',(1480,1535),(24,28,29));d=ImageDraw.Draw(sheet)
title(d,(20,10),'R19   |   PUBLIC RECORDS      /      source material + form diagnostic',29,bold=True)
title(d,(20,50),'OFFLINE PROJECTION, NOT GAMEPLAY  •  exact BSP and Blender geometry; actual indexed native studio textures',18,(195,162,105))
title(d,(20,78),'No actual lightmaps/fog/actors/old decorative models in these matched source-only views. Actual in-game validation pending.',16,(164,171,167))
for i,(name,eye,target) in enumerate(stations):
 y=110+i*443;title(d,(20,y),name,19,bold=True);title(d,(444,y),'V58 BSP backing',17);title(d,(1152,y),'R19 proposed overlays',17)
 for col,new in enumerate([False,True]):
  im=Raster(eye,target).draw(new);x=20+col*730;sheet.paste(im,(x,y+25));d.rectangle((x,y+25,x+W-1,y+25+H-1),outline=(76,87,84),width=1)
# Actual decoded indexed studio palettes, not procedural mockups.
y=1440;title(d,(20,y),'Decoded MDL texture swatches:',16)
x=20
for name in ['blackened','antiqued','archiveGreen','burgundy','recordsSign','stairsSign','archiveSeal']:
 im=Image.fromarray(kitTextures[name]).resize((72,54),Image.Resampling.LANCZOS);sheet.paste(im,(x,y+24));title(d,(x+79,y+37),name,13);x+=207
sheet.save(R/'R19-source-diagnostic.png');print(R/'R19-source-diagnostic.png')
# Cabinet-only source asset detail (not gameplay); exact authored MDL palette.
contact=Image.new('RGB',(1480,575),(24,28,29));dd=ImageDraw.Draw(contact)
title(dd,(25,12),'R19 V6   |   Original sealed records cabinet assets',27,bold=True)
title(dd,(25,48),'OFFLINE CPU SOURCE ASSET VIEW (NOT GAMEPLAY) • all geometry inside measured stock footprints + prior h1/h3 hulls',17,(199,168,116))
# Reconfigure just this CPU diagnostic target size, not a real game camera.
W,H=470,440;f=W/2/math.tan(math.radians(50/2))
for i,(entry,model,rec) in enumerate(zip(kit['groups'],models,kit['cabinetFootprints'])):
 a=np.load(R/'kit'/(entry['id']+'.npz'));ix=np.flatnonzero(a['cabinetIDs']==rec['id']);p,n,uv,mat,tex=model
 mn=np.array(rec['newWorldMin']);mx=np.array(rec['newWorldMax']);c=(mn+mx)/2;span=mx-mn;eye=c+np.array([2.8,-1.65,.50])*max(1.,span[2]/1.55);ras=Raster(eye,c)
 for j in ix:
  nn=n[j].mean(0);u=uv[j].copy();u[:,1]=1-u[:,1];ras.triangle(p[j],u,nn,tex[int(mat[j])],False,False)
 x=25+i*485;contact.paste(Image.fromarray(ras.color),(x,84));dd.rectangle((x,84,x+W-1,84+H-1),outline=(73,82,80))
 title(dd,(x,529),['36 • lower dossier drawers','18 • upper green sealed records','17 • upper burgundy sealed records'][i],17,bold=True)
contact.save(R/'R19-v6-cabinet-assets-diagnostic.png')
