"""R35 original sand, fracture and station surfaces. No downloaded source textures."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(3511)
def grid(w,h):
 y,x=np.mgrid[0:h,0:w]
 return (x+.5)/w,(y+.5)/h
def noise(nx,ny):
 ar=rng.standard_normal((ny,nx)).astype('float32')
 return np.asarray(Image.fromarray(ar).resize((W,H),Image.Resampling.BICUBIC))
def save(n,rgb):
 Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).save('art/'+n+'.png')
for n,c in [('umber',[145,87,57]),('sun',[207,146,93]),('slate',[102,66,52]),('far',[182,131,95]),('loess',[229,183,125]),('ochre',[204,138,80]),('chalk',[199,165,123]),('bronze',[154,88,46]),('black',[51,48,43]),('oxide',[49,100,100]),('light',[148,236,222]),('saffron',[216,89,32])]:
 W,H=(512,512) if n in ('umber','sun','far','loess','ochre') else (256,256)
 u,v=grid(W,H);fine=noise(W,H);grain=noise(W//4,H//4);a=noise(8,8);b=noise(36,22)
 if n in ('umber','sun','slate','far'):
  # Uneven thin salt beds punctuated by broad bands of aeolian sediment and deep fluting.
  z=v+.011*noise(5,4)+.004*noise(24,7)+.0008*grain
  val=4.6*fine+3.4*grain+5*b+6*a+8*noise(6,40)+4*noise(3,150)
  for p,w,s in [(.11,.032,-13),(.32,.012,14),(.39,.003,-24),(.43,.04,-21),(.56,.004,14),(.75,.012,-19),(.8,.009,16),(.89,.003,18)]:
   val+=s*np.exp(-((z-p)/w)**2)
  val-=np.maximum(noise(61,5)-1,0)*23
  val-=23*np.exp(-((v-.978)/.044)**2)
  if n=='far':val*=.56
 elif n in ('loess','ochre'):
  wind=2*np.pi*(v*27+1.7*np.sin(u*5+v*4)+.35*a+.032*b)
  val=3*fine+2*grain+3*a+6*np.sin(wind)+3.1*np.sin(wind*2)+4*noise(6,28)
 else:
  val=5*fine+3*grain+4*a+4*b+5*noise(51,5)
  val-=26*(v>.91)*(v-.91)/.09
  val+=12*(v<.045)
  val+=(np.maximum(.05-u,0)+np.maximum(u-.95,0))*200
  val+=15*(grain+fine>2.4)
  if n=='light':val*=.25
 save(n,np.array(c)+val[...,None]*[1,.88,.67])
# Hand-drawn meter face with cut brass notches, drop and wavy collectors' mark.
im=Image.new('RGB',(256,512),(26,57,61));d=ImageDraw.Draw(im)
for z,k in [(3,6),(16,2)]:d.rectangle((z,z,255-z,511-z),outline=(203,157,93),width=k)
d.polygon([(128,51),(192,173),(64,173)],fill=(229,191,128));d.ellipse((64,108,192,236),fill=(229,191,128))
for i in range(3):
 d.line([(47+xx,264+i*18+7*np.sin(xx*.068)) for xx in range(160)],fill=(105,201,194),width=6)
for i in range(5):
 x=51+i*36;d.rectangle((x,352,x+10,451),fill=(226,187,118))
save('mark',np.array(im)+rng.normal(0,4,(512,256,1)))
