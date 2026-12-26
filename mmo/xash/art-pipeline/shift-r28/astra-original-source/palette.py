"""Painted and cast sheet stock. All motifs authored here, shared seed for the whole hall."""
from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np
rng=np.random.default_rng(741)
for k,(name,col) in enumerate([('gunmetal',(61,69,70)),('brass',(147,106,64)),('patina',(48,85,79)),('oxblood',(110,31,25)),('amber',(255,196,105)),('ice',(150,220,219)),('pennant',(105,32,26)),('lacquer',(25,32,33))]):
 w=128 if k in [4,5,7] else 256;h=512 if k==6 else w
 pic=Image.new('RGB',(w,h),col);d=ImageDraw.Draw(pic)
 if k==6:
  # Weighed grain, seven tally marks, two intact brass selvages
  for i in [7,15,27,229,241,249]:d.line((i,0,i,h),fill='#cf9250',width=3 if i%2 else 1)
  for i in range(7):d.line((53+i*25,15,53+i*25,52),fill='#dca956',width=7)
  for j in range(3):
   y=376+42*j;d.line([(29,y-40),(128,y),(227,y-40)],fill='#cb8d4f',width=6)
  d.polygon([(128,74),(218,212),(128,344),(38,212)],outline='#ebb665',width=5)
  d.ellipse((76,156,180,260),fill='#431c20',outline='#c6944b',width=5)
  d.line((128,124,128,294),fill='#edcf82',width=8)
  for j in range(4):
   y=172+26*j
   for s in (-1,1):d.polygon([(128,y+28),(128+35*s,y+2),(128+37*s,y-18),(128,y+12)],fill='#dfaa61')
 if k<4:
  d.rectangle((3,3,w-4,h-4),outline=tuple(int(c*.5) for c in col),width=4)
  d.rectangle((8,8,w-9,h-9),outline=tuple(min(255,int(c*1.45)) for c in col),width=2)
  if k!=1:
   for x in (19,w-20):
    for y in (19,h-20):
     d.ellipse((x-6,y-5,x+6,y+7),fill='#191917');d.ellipse((x-4,y-5,x+4,y+3),fill='#947654')
  for j in range(100):
   x,y=rng.integers(1,w,2);d.line((x,y,x+rng.integers(-2,3),y+rng.integers(2,19)),fill=tuple(int(c*1.38) for c in col),width=1)
 y,x=np.indices((h,w));noise=rng.normal(0,4,(h,w))
 for n,g in [(3,3),(14,6),(48,7)]:noise+=np.array(Image.fromarray(rng.normal(0,g,(h//n,w//n)).astype('f')).resize((w,h),3))
 a=np.asarray(pic,float)
 if k in [4,5]:
  a*= (.79+.22*np.sin(np.pi*y/h)+.055*np.cos(x*.79))[...,None];noise*=.22
 elif k==6:a*= (.89+.124*np.sin(.12*x+.003*y)+.04*np.sin(x*2.8))[...,None]
 else:
  a*= (.89+.21*np.cos(x*.031)**4+.09*np.sin(y*.067))[...,None]
  a[(noise>19)&(rng.random((h,w))<.67)]=[160,114,71]
  if k==1:a[(noise<-13)]=[45,94,79]
 Image.fromarray(np.clip(a+noise[...,None]*.66,0,255).astype('uint8')).save('maps/'+name+'.png')
