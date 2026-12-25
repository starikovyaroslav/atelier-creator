#!/usr/bin/env python3
'''Original deterministic dune and sandstone tile authoring. Changes only BSP texture/luxel data; no geometry/entities/clipping.''' 
import argparse,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image

def sand(w,h):
 rng=np.random.default_rng(81471);y,x=np.mgrid[0:h,0:w];u=x/w*math.tau;v=y/h*math.tau
 # Periodic wind-scoured ripples and fine sparkling grains, translated into native mip palette.
 phase=6*v+2*u+.65*np.sin(2*u-v)+.23*np.sin(4*u+2*v);r=np.sin(phase);s=np.exp(-((r-.7)/.24)**2);shadow=np.exp(-((r+.82)/.28)**2)
 m=9*s-14*shadow+10*np.cos(v+2*u)+5*np.sin(4*u-3*v)+2.5*rng.normal(0,1,(h,w))
 return np.clip(np.array([193,148,103])+m[...,None]*np.array([1,.87,.62]),0,255).astype('uint8')
def rock(w,h):
 rng=np.random.default_rng(84219);y,x=np.mgrid[0:h,0:w];u=x/w*math.tau;v=y/h*math.tau
 # Layered sandstone sediment; dark fissures fracture across strata.
 layer=9*v+.65*np.sin(u*2)+.32*np.sin(u*5+v);seam=np.exp(-(np.sin(layer)/.20)**2);fissure=np.exp(-(np.sin(3*u+2*v+.53*np.sin(v*4)+.27*np.cos(u*6))/.12)**2)
 m=13*np.sin(layer)-21*seam-24*fissure+12*np.cos(u*2+v)+5*np.cos(11*u-3*v)+4*rng.normal(0,1,(h,w))
 return np.clip(np.array([166,120,83])+m[...,None]*np.array([1,.86,.72]),0,255).astype('uint8')
def digest(x):return hashlib.sha256(x).hexdigest()
def normal(im):
 rgb=np.array(im,dtype=float);h=rgb.mean(2)/255;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*2.4;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*2.4;v=np.stack([-dx,-dy,np.ones_like(h)],2);v/=np.linalg.norm(v,axis=2,keepdims=True);return Image.fromarray(np.uint8((v*.5+.5)*255))
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);data=a.base.read_bytes();b=bytearray(data);L=[struct.unpack_from('<ii',b,4+i*8) for i in range(15)];o,n=L[2];count=struct.unpack_from('<i',b,o)[0];changes=[]
 for i in range(count):
  loc=o+struct.unpack_from('<i',b,o+4+i*4)[0];nm,w,h,*off=struct.unpack_from('<16s6I',b,loc);nm=nm.rstrip(b'\0').decode();fn={'AR_SAND':sand,'AR_ROCK':rock}.get(nm)
  if not fn:continue
  source=Image.fromarray(fn(*( (512,512) if nm=='AR_SAND' else (1024,1024))));im=source.resize((w,h),Image.Resampling.LANCZOS);pal=im.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);colors=pal.getpalette();colors=bytes(colors+[0]*(768-len(colors)));end=loc+off[-1]+w*h//64
  assert struct.unpack_from('<H',b,end)[0]==256
  for l,x in enumerate(off):
   mip=im.resize((w>>l,h>>l),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE).tobytes();b[loc+x:loc+x+len(mip)]=mip
  b[end+2:end+2+768]=colors;source.save(a.out/(nm+'.tga'));normal(source).save(a.out/(nm+'_normal.tga'));changes.append(nm)
 assert len(changes)==2 and len(data)==len(b)
 for i,(loc,n) in enumerate(L):
  if i!=2:assert data[loc:loc+n]==b[loc:loc+n]
 (a.out/'arrakis_basin.bsp').write_bytes(b);proof={'oldSha256':digest(data),'newSha256':digest(b),'changedLumps':[2],'unchangedLumps':[i for i in range(15) if i!=2],'changedTextures':changes,'exactCollisionAndLightmaps':True};(a.out/'materials-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
if __name__=='__main__':main()
