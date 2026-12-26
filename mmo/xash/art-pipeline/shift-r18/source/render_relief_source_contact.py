"""Offline source projection (not in-game screenshot): actual Blender
triangle soup orthographic contact on exact native wall UV. Sample authored
albedos with simple source-only shading; native studio light unknown."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
R=Path('hive-r18');W,H=400,720
z0=13.8; y0=-z0; hmin=.15;hmax=5.55; ymin=y0-1.5;ymax=y0+1.5
# Camera on inward side of left wall, along -x; draw source texture at
# actual wall x=-245/36, native y=-z and v=-height axis.
def render(d,matdir,relief):
 Y,X=np.mgrid[0:H,0:W];y=ymin+X/(W-1)*(ymax-ymin);h=hmax-Y/(H-1)*(hmax-hmin)
 tex=np.array(Image.open(matdir/(relief+'.tga')).convert('RGB'),float);native=256 if 'LANCET' in relief else 128
 tx=np.floor(((y*36)%native)/native*tex.shape[1]).astype(int);ty=np.floor(((-h*36)%native)/native*tex.shape[0]).astype(int);image=tex[ty,tx].copy();depth=np.full((H,W),-245/36)
 q=np.load(d/'authority_plaza.npz');P=q['positions'];N=q['normals'];U=q['uv'];M=q['materials'];names=['graphite','bronze','inset','ceramic']+(['low_iron','low_bronze','low_recess'] if len(set(M))>4 else []);textures=[np.array(Image.open(d/(n+'.png')).convert('RGB'),float) for n in names]
 use=(P[:,:,0].max(1)<-6.4)&(P[:,:,1].max(1)>ymin)&(P[:,:,1].min(1)<ymax)&(P[:,:,2].min(1)<hmax)&(P[:,:,2].max(1)>hmin)
 for p,n,u,m in zip(P[use],N[use],U[use],M[use]):
  px=(p[:,1]-ymin)/(ymax-ymin)*(W-1);py=(hmax-p[:,2])/(hmax-hmin)*(H-1);xy=np.column_stack([px,py]);mn=np.maximum(np.floor(xy.min(0)).astype(int),[0,0]);mx=np.minimum(np.ceil(xy.max(0)).astype(int),[W-1,H-1])
  if (mn>mx).any():continue
  den=(xy[1,1]-xy[2,1])*(xy[0,0]-xy[2,0])+(xy[2,0]-xy[1,0])*(xy[0,1]-xy[2,1])
  if abs(den)<1e-8:continue
  yy,xx=np.mgrid[mn[1]:mx[1]+1,mn[0]:mx[0]+1];a=((xy[1,1]-xy[2,1])*(xx-xy[2,0])+(xy[2,0]-xy[1,0])*(yy-xy[2,1]))/den;b=((xy[2,1]-xy[0,1])*(xx-xy[2,0])+(xy[0,0]-xy[2,0])*(yy-xy[2,1]))/den;c=1-a-b;D=a*p[0,0]+b*p[1,0]+c*p[2,0];old=depth[yy,xx];ok=(a>=-1e-6)&(b>=-1e-6)&(c>=-1e-6)&(D>=old)
  if not ok.any():continue
  uv=a[...,None]*u[0]+b[...,None]*u[1]+c[...,None]*u[2];tex=textures[m];ix=np.clip(np.floor(uv[...,0]*tex.shape[1]).astype(int),0,tex.shape[1]-1);iy=np.clip(np.floor((1-uv[...,1])*tex.shape[0]).astype(int),0,tex.shape[0]-1);col=tex[iy,ix]
  normal=a[...,None]*n[0]+b[...,None]*n[1]+c[...,None]*n[2];light=np.clip(.72+.32*np.abs(normal[...,0])+.16*normal[...,2],.4,1.2);col=col*light[...,None]
  image[yy[ok],xx[ok]]=col[ok];depth[yy[ok],xx[ok]]=D[ok]
 return Image.fromarray(np.uint8(np.clip(image,0,255)))
out=Image.new('RGB',(2*W,H+52),(24,27,30));d=ImageDraw.Draw(out);d.text((12,8),'OFFLINE SOURCE CONTACT, V2 held',fill='white');d.text((W+12,8),'OFFLINE SOURCE CONTACT, V3',fill='white');d.text((12,28),'Not actual native rendering or light',fill=(180,180,180));d.text((W+12,28),'Native wall UV + Blender source geometry',fill=(180,180,180))
out.paste(render(R/'kit-v2-art-hold',R/'materials-v2-art-hold','R18_MASON'),(0,52));out.paste(render(R/'kit',R/'materials','R18_LANCET_B'),(W,52));out.save(R/'source-relief-contact-v2-v3.png')
