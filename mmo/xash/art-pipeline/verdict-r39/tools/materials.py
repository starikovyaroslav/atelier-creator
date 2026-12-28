"""R39 original procedural materials, no downloaded assets or borrowed textures."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,math
D=Path(__file__).resolve().parents[1]/'art';D.mkdir(exist_ok=True)
rng=np.random.default_rng(3907);font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def noise(w,h):
 return rng.normal(0,2.4,(h,w))+np.asarray(Image.fromarray(rng.normal(0,6,(max(3,h//16),max(3,w//16))).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def base(w,h,rgb,wear=1):
 y,x=np.mgrid[:h,:w];n=noise(w,h)*wear+1.6*np.sin(x*.17)+1.2*np.sin(y*.31);return Image.fromarray(np.clip(np.array(rgb)[None,None,:]+n[:,:,None],0,255).astype('uint8'))
def finish(im,name):im.save(D/(name+'.png'))
def text(d,xy,s,size,color='#e7d5a5',maxw=470):
 while size>=10:
  f=ImageFont.truetype(font,size)
  if d.textlength(s,font=f)<=maxw:break
  size-=1
 d.text(xy,s,font=f,fill=color,anchor='mm')
def panel(d,r,fill,edge='#a08c64',depth=4):
 x,y,X,Y=r;d.rectangle(r,fill=fill,outline='#202327',width=depth);d.line([(x+depth,y+depth),(X-depth,y+depth),(X-depth,Y-depth)],fill=edge,width=2);d.line([(x+depth,y+depth),(x+depth,Y-depth),(X-depth,Y-depth)],fill='#4c4a43',width=2)
 for a in (x+12,X-12):
  for b in (y+12,Y-12):d.ellipse((a-3,b-3,a+3,b+3),fill='#b7a379',outline='#393a37')
for name,rgb in {'steel':(81,93,99),'steel_light':(119,128,127),'brass':(159,132,88),'dark':(48,58,66),'bronze':(130,100,65),'stone':(111,116,112),'red':(128,70,53),'teal':(83,139,145),'amber':(225,172,80),'ice':(123,195,207),'copper':(169,110,66)}.items():
 im=base(128,128,rgb);d=ImageDraw.Draw(im);d.line((3,4,125,4),fill=tuple(min(255,v+21) for v in rgb),width=2);d.line((4,124,125,124),fill=tuple(max(0,v-21) for v in rgb),width=2)
 for i in range(13):
  x=int(rng.integers(10,118));y=int(rng.integers(9,113));d.line((x,y,x+int(rng.integers(-2,3)),min(125,y+int(rng.integers(3,18)))),fill=tuple(max(0,v-9) for v in rgb))
 finish(im,name)
# Tall moulded lower pilaster plates. Native plane only; relief above reach is true geometry.
im=base(256,512,(83,97,100));d=ImageDraw.Draw(im);panel(d,(4,4,251,507),'#5b6260','#b39b6d');d.rectangle((17,20,238,97),fill='#423f38',outline='#b9a16c',width=3)
text(d,(128,58),'VII',49,maxw=170)
for i in range(5):
 x=25+i*41;panel(d,(x,112,x+28,431),'#59686b','#a0a9a4');d.line((x+10,120,x+10,423),fill='#363f42',width=3)
d.rectangle((20,449,235,487),fill='#7f6a4b',outline='#b6a075',width=3);text(d,(128,467),'СЕКТОР',22,maxw=170);finish(im,'pilaster')
# Distinct sides: official metal record trays vs human ration/witness wall.
for side,col,accent,title,sub in [('west',(63,83,91),'#527f87','ВЕДОМСТВО','РЕЕСТР НАРЯДОВ'),('east',(103,77,64),'#8f5a43','ЖИТЕЛИ','СВИДЕТЕЛЬСТВА')]:
 im=base(512,512,col);d=ImageDraw.Draw(im);panel(d,(4,4,507,507),'#44505a' if side=='west' else '#5f5146','#b79b66');d.rectangle((20,22,491,96),fill=accent,outline='#af996d',width=3);text(d,(256,57),'АРХИВ / VII' if side=='west' else 'ПРОТОКОЛ / VII',29,maxw=448);text(d,(256,118),'КАТАЛОГ НАРЯДОВ' if side=='west' else 'ВХОДЯЩИЕ ЗАЯВЛЕНИЯ',20,maxw=455)
 for k in range(3):
  y=149+k*105;panel(d,(22,y,490,y+91),'#3f4950' if side=='west' else '#4e493e','#a6a18b');
  if side=='west':
   for j in range(6):
    xx=40+j*72;d.rectangle((xx,y+17,xx+55,y+70),fill='#252e34',outline='#7c8582',width=2);d.line((xx+11,y+42,xx+44,y+42),fill='#abb4a8',width=3);d.rectangle((xx+16,y+55,xx+39,y+63),fill='#8f825d')
  else:
   for j in range(3):
    xx=42+j*146;d.rectangle((xx,y+11,xx+124,y+75),fill='#b4a07c',outline='#615b46',width=2)
    for t in range(4):d.line((xx+10,y+23+t*11,xx+110-(t%2)*17,y+23+t*11),fill='#706956',width=2)
    d.ellipse((xx+93,y+48,xx+114,y+69),outline='#82352a',width=3)
 d.rectangle((15,474,496,493),fill=accent);finish(im,side+'_panel')
 im=base(512,256,col);d=ImageDraw.Draw(im);panel(d,(3,3,507,251),accent,'#d0b482');text(d,(256,84),title,66,maxw=454);text(d,(256,166),sub,33,maxw=460);finish(im,side+'_title')
# Subtle floor inlay, original direction marks rather than borrowed IP imagery.
im=base(256,128,(82,88,82));d=ImageDraw.Draw(im);d.rectangle((4,6,251,121),outline='#c2a474',width=5);d.rectangle((18,17,238,110),outline='#756747',width=3)
for x in [46,116,186]:d.line([(x-18,38),(x,64),(x-18,90)],fill='#c0a271',width=5)
finish(im,'inlay')
# Rear authority frame has original non-faction heraldic balance (ledger vs grain), not copied insignia.
im=base(512,256,(78,93,96));d=ImageDraw.Draw(im);panel(d,(3,3,508,252),'#4a5555','#ba9e6d');text(d,(256,86),'СОВЕТ VII',73,maxw=455);text(d,(256,171),'ЦЕНА ПОРЯДКА',34,maxw=460);finish(im,'tribunal')
for key,title,sub,color in [('pending','СОВЕТ VII','РЕШЕНИЕ НЕ ПРИНЯТО',(80,88,89)),('order','ПОРЯДОК ВЕДОМСТВА','РЕШЕНИЕ ПРИНЯТО',(119,62,47)),('compromise','ПРОЗРАЧНЫЙ КОМПРОМИСС','РЕШЕНИЕ ПРИНЯТО',(60,102,105)),('residents','КОНТРОЛЬ ЖИТЕЛЕЙ','РЕШЕНИЕ ПРИНЯТО',(88,118,87))]:
 im=base(512,128,color,.75);d=ImageDraw.Draw(im);panel(d,(1,1,510,126),color,'#e1c490');text(d,(256,44),title,45,maxw=476);text(d,(256,92),sub,24,maxw=474);finish(im,'seal_'+key)
print('original material count',len(list(D.glob('*.png'))))
