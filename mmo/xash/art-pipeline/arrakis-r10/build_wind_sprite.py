#!/usr/bin/env python3
"""Original native SPR_INDEXALPHA wind streaks; palette color, alpha indices."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
import argparse,math,struct,hashlib,json
W,H=128,32
PALETTE=(210,195,170)
def sha(b):return hashlib.sha256(b).hexdigest()
def frame(seed):
 r=np.random.default_rng(seed);x=np.arange(W)[None,:]/(W-1);y=np.arange(H)[:,None]/(H-1)
 def n(w,h):
  im=Image.fromarray(np.uint8(r.random((h,w))*255));return np.asarray(im.resize((W,H),Image.Resampling.BICUBIC),float)/255
 envelope=np.sin(np.pi*x)**1.35*np.sin(np.pi*y)**1.5
 broad=.32+.67*n(11,5)+.25*n(53,12)
 for j in range(5):
  c=r.uniform(.2,.8)+r.uniform(.02,.07)*np.sin(x*math.pi*r.uniform(1,2.4)+r.uniform(-1,1))
  broad+=r.uniform(.12,.34)*np.exp(-((y-c)/r.uniform(.045,.1))**2)*(.2+.8*n(13,2))
 a=np.uint8(np.round(np.clip(broad,0,1.3)*envelope*215).clip(0,240))
 a[:2]=a[-2:]=0;a[:,:5]=a[:,-5:]=0
 return a
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 frames=[frame(6781+i*31) for i in range(3)]
 raw=struct.pack('<4siiifiiifi',b'IDSP',2,2,2,math.hypot(W,H)/2,W,H,len(frames),0.,0)+struct.pack('<H',256)+bytes(PALETTE)*256
 for i,f in enumerate(frames):
  raw+=struct.pack('<iiiii',0,-W//2,H//2,W,H)+f.tobytes()
  rgba=np.zeros((H,W,4),dtype=np.uint8);rgba[:,:,:3]=PALETTE;rgba[:,:,3]=f;Image.fromarray(rgba).save(a.out/f'alpha-{i}.png')
 file=a.out/'arrakis_wind.spr';file.write_bytes(raw)
 m=dict(version=1,source='original deterministic native index-alpha wind streaks',file=file.name,bytes=len(raw),sha256=sha(raw),size=[W,H],frames=len(frames),palette=list(PALETTE),alphaMax=[int(f.max()) for f in frames])
 (a.out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');print(m)
if __name__=='__main__':main()
