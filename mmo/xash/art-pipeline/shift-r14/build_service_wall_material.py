"""Original local industrial-gothic masonry texture, CC0 mineral photos.
Periodic 3.555m tile; native fallback 128x128 + HD albedo/normal 1024.
No copyrighted design, generated texture only; Blender kit adds geometry."""
import argparse,hashlib,json,struct
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
p=argparse.ArgumentParser();p.add_argument('--photos',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'clay_plaster_diffuse.jpg':'82e43c68bddebb55a18577ae3cb0d01c02c23f086d342a854ff8a174d9f4fd73','worn_rock_natural_01_diffuse.jpg':'ef6c74732c61974c5df7f0f7185e7d6a97308198bf10aec7a0e95e953a617d9e'}
for n,h in pins.items():assert sha(a.photos/n)==h
S=1024;Y,X=np.mgrid[0:S,0:S];u=X/S;v=Y/S;T=2*np.pi
sin=lambda x:np.sin(T*x);cos=lambda x:np.cos(T*x)
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def sample(img,u,v):
 H,W=img.shape[:2];x=(u%1)*W;y=(v%1)*H;x0=np.floor(x).astype(int)%W;y0=np.floor(y).astype(int)%H;dx=x-np.floor(x);dy=y-np.floor(y)
 return (img[y0,x0]*(1-dx)[...,None]+img[y0,(x0+1)%W]*dx[...,None])*(1-dy)[...,None]+(img[(y0+1)%H,x0]*(1-dx)[...,None]+img[(y0+1)%H,(x0+1)%W]*dx[...,None])*dy[...,None]
def photo(n,f,seed):
 im=np.array(Image.open(a.photos/n).convert('RGB')).astype(float)
 a0=sample(im,f*u+.10*sin(v*2+u+seed),f*v+.10*cos(u*2-v+seed))
 a1=sample(im,-f*v+.09*sin(u+2*v-seed),f*u+.09*cos(u+3*v-seed))
 w=(.5+.33*sin(u-v+seed))[...,None];l=((a0*w+a1*(1-w))@np.array([.2126,.7152,.0722]))
 return np.clip((l-np.median(l))/max(12,np.quantile(l,.9)-np.quantile(l,.1)),-1.6,1.6)
clay=photo('clay_plaster_diffuse.jpg',3,.19);rock=photo('worn_rock_natural_01_diffuse.jpg',5,.71)
# Three courses per native tile, slightly staggered seams. Wide masonry
# blocks with restrained uneven bevel; relief at true 3.55m tile scale.
yq=v*3+.009*sin(2*u+v)+.006*cos(5*u-v);row=np.floor(yq).astype(int)%3
xq=u*2+np.choose(row,[0,.46,.08])+.007*sin(3*v+u)+.004*cos(6*v-u)
dy=np.minimum(yq%1,1-yq%1);dx=np.minimum(xq%1,1-xq%1)
joint=np.maximum(1-smooth((dy-.011)/.028),1-smooth((dx-.006)/.018))
bevel=np.minimum(smooth((dy-.012)/.038),smooth((dx-.007)/.028))
# Vertical runoffs and fine mineral flecks, period-preserving: no fake
# baked hard directional cast shadow from an arbitrary source.
streak=(.5+.5*sin(9*u+.10*sin(v)+.06*cos(3*v)))**5*(.35+.65*(.5+.5*cos(v+.26)))
macro=5*sin(2*u-v+.21)+4*cos(u+2*v+.11)+2*sin(4*u+3*v)
micro=clay*11+rock*8
base=np.array([112.,113.,106.])
shade=macro+micro-(joint*22)+bevel*5-streak*11
rgb=base+shade[...,None]*np.array([1.0,1.0,.95])+streak[...,None]*np.array([3.,0.,-5.])
rgb=np.uint8(np.clip(rgb,0,255))
height=(bevel*.009-joint*.004+clay*.0014+rock*.0012)
gx=(np.roll(height,-1,1)-np.roll(height,1,1))*.5*S/3.5556;gy=(np.roll(height,-1,0)-np.roll(height,1,0))*.5*S/3.5556
normal=np.stack([-gx,-gy,np.ones_like(gx)],axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True);norm=np.uint8(np.clip((normal*.5+.5)*255,0,255))
Image.fromarray(rgb).save(a.out/'R14_WALL.tga');Image.fromarray(norm).save(a.out/'R14_WALL_normal.tga')
# Native fallback same original texture dimensions and UV world scale.
def down(img,n):
 f=S//n;q=gaussian_filter(img.astype('float32'),sigma=(f*.48,f*.48,0),mode='wrap');return np.uint8(np.clip(q[::f,::f],0,255))
levels=[Image.fromarray(down(rgb,n)) for n in (128,64,32,16)];palette=levels[0].quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
pal=bytes(palette.getpalette()[:768]).ljust(768,b'\0');pix=[im.quantize(palette=palette,dither=Image.Dither.NONE).tobytes() for im in levels]
native=struct.pack('<16s6I',b'R14_WALL',128,128,40,16424,20520,21544)+b''.join(pix)+struct.pack('<H',256)+pal+b'\0\0';assert len(native)==22572
(a.out/'R14_WALL.miptex').write_bytes(native)
def seam(a):
 v=a.astype(float);return {'edgeXMean':float(np.mean(abs(v[:,0]-v[:,-1]))),'edgeYMean':float(np.mean(abs(v[0]-v[-1]))),'insideX95':float(np.quantile(abs(np.diff(v,axis=1)),.95)),'insideY95':float(np.quantile(abs(np.diff(v,axis=0)),.95))}
proof={'status':'pass-original-CC0-industrial-masonry','pinnedPhotos':pins,'nativeTileWorldMetres':3.5556,'nativeTextureSize':128,'HDTextureSize':1024,'nativeMipBytes':len(native),'files':{n:sha(a.out/n) for n in ['R14_WALL.tga','R14_WALL_normal.tga','R14_WALL.miptex']},'albedoSeams':seam(rgb),'normalSeams':seam(norm),'meanRGB':rgb.mean((0,1)).tolist(),'normalMinZ':float(normal[:,:,2].min()),'note':'original source geometry/masks, no new lighting baked into BSP; native normal map supported by old renderer when materials enabled'}
(a.out/'service-wall-material.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
