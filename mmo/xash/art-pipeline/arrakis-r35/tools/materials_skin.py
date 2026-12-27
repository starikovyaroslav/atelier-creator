"""Original continuous world-coordinate sand atlas, derived from native terrain material regions. No borrowed imagery."""
from pathlib import Path
import json,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
src=json.load(open('work/native-skin-source.json'))
# Global x/y atlas; all five export tiles sampled from this exact world-space surface.
W,H=2048,768;xmin,xmax=-45,45;ymin,ymax=30,62
xx,yy=np.meshgrid(xmin+(np.arange(W)+.5)/W*(xmax-xmin),ymax-(np.arange(H)+.5)/H*(ymax-ymin))
mask=Image.new('L',(W,H));d=ImageDraw.Draw(mask)
for region,rows in src.items():
 if region=='weir':continue
 for r in rows:
  if r['nativeTexture']!='AR_ROCK':continue
  p=r['original'];d.polygon([((v[0]-xmin)/(xmax-xmin)*W,(ymax-v[1])/(ymax-ymin)*H) for v in p],fill=255)
rock=np.asarray(mask.filter(ImageFilter.GaussianBlur(radius=10)),dtype=float)/255
# Fine coherent sand ripples, cross-wind drift bands and subtle salt veining.
# All frequencies tied to world metres, not each face; no hard triangle material breaks.
macro=.52*np.sin(xx*.19+yy*.43)+.28*np.sin(xx*.61-yy*.22)+.20*np.cos(xx*.91+yy*.84)
wind=np.sin(yy*6.8+xx*.41+1.6*np.sin(xx*.31)+.54*np.sin(xx*1.1+yy*.4))
secondary=np.sin(yy*12.4+xx*.72+.85*np.sin(xx*.93+yy*.25))
vein=np.sin(xx*.14+yy*.72+.7*np.sin(xx*.39))*np.sin(xx*.33-yy*.12)
rng=np.random.default_rng(3512);fine=rng.normal(0,1,(H,W));grain=np.asarray(Image.fromarray(rng.normal(0,1,(H//4,W//4)).astype('float32')).resize((W,H),Image.Resampling.BICUBIC))
val=14*macro+5.0*wind+2*secondary+4*vein+2.6*fine+2.4*grain
sand=np.array([210,164,108]);stone=np.array([166,115,78]);base=sand+(stone-sand)*rock[...,None]*.72
# Warm sunlit crest / muted amber trough. Strong enough to read at native eye, not exaggerated banding.
rgb=np.clip(base+val[...,None]*np.array([1,.84,.64]),0,255).astype('uint8');master=Image.fromarray(rgb)
regions={'erg_w':(-45,0,30,40),'erg_e':(0,45,30,40),'west':(-45,0,40,55),'east':(0,45,40,55),'divide':(-45,45,55,61.99)}
for region,(x0,x1,y0,y1) in regions.items():
 a=(x0-xmin)/(xmax-xmin)*W;b=(ymax-y1)/(ymax-ymin)*H;c=(x1-xmin)/(xmax-xmin)*W;d=(ymax-y0)/(ymax-ymin)*H
 im=master.transform((512,512),Image.Transform.EXTENT,(a,b,c,d),Image.Resampling.BICUBIC);im.save('art/field_'+region+'.png')
