"""Original seeded materials; no external textures or references reproduced."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=Path(__file__).resolve().parents[1];D=R/'maps';D.mkdir(exist_ok=True)
N=256;y,x=np.mgrid[:N,:N];rng=np.random.default_rng(7633)
coarse=np.array(Image.fromarray(rng.integers(0,256,(32,32),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
noise=rng.normal(0,2,(N,N))+coarse*13
spec={'steel':((49,57,58),False),'bronze':((111,80,40),False),'ceramic':((92,91,77),False),'inset':((21,35,38),False),'copper':((134,82,42),False),'teal':((58,159,159),True),'amber':((215,147,61),True),'sign':((45,49,43),False)}
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for n,(base,glow) in spec.items():
 grain=noise.copy();grain+=2*np.sin(x*.11)+1.2*np.sin(y*.57)
 if n in ['steel','bronze','copper']:grain+=np.sin(y*.91)*1.3
 if n=='ceramic':grain+=3*np.sin(x*.05)*np.sin(y*.04)
 if n=='inset':grain-=4*(np.sin(y*.13)>.75)
 z=np.clip(np.array(base)[None,None,:]+grain[:,:,None],0,255).astype('uint8');im=Image.fromarray(z);d=ImageDraw.Draw(im)
 if n=='steel':
  d.rounded_rectangle((4,4,251,251),radius=6,outline=(76,83,82),width=2);d.line((7,249,249,249),fill=(28,34,35),width=3)
 if n=='bronze':
  d.rounded_rectangle((2,2,253,253),radius=6,outline=(152,117,63),width=2)
 if glow:
  d.rounded_rectangle((6,6,249,249),radius=10,outline=tuple(max(0,int(v*.55)) for v in base),width=5)
  for t in (64,128,192):d.line((t,8,t,247),fill=tuple(max(0,int(v*.68)) for v in base),width=2)
 if n=='sign':
  d.rounded_rectangle((5,5,251,251),radius=8,outline=(155,121,67),width=4)
  d.rectangle((15,18,240,64),fill=(110,88,45));d.text((128,40),'СЕКТОР VII',font=ImageFont.truetype(font,24),anchor='mm',fill=(239,220,170))
  d.text((128,100),'ВОКС',font=ImageFont.truetype(font,40),anchor='mm',fill=(224,212,176))
  d.text((128,145),'ЛИНИЯ СВЯЗИ',font=ImageFont.truetype(font,19),anchor='mm',fill=(204,194,163))
  for i in range(7):d.rectangle((26+i*30,192,42+i*30,228),fill=(144,113,62) if i%2==0 else (27,29,25))
 im.save(D/(n+'.png'));Image.fromarray(np.clip(128+4*grain,0,255).astype('uint8')).save(D/(n+'_height.png'))
