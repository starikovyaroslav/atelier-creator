"""R36. Procedural plates, signs and six synchronized slices of one optical display."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
from math import *
import random,numpy as np,json
out=Path('art');out.mkdir(exist_ok=True)
rng=np.random.default_rng(3603);r=random.Random(860);ri=r.randint
def noise(w,h,u,v):
 return np.asarray(Image.fromarray(rng.standard_normal((v,u)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def image(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def paint(im,n,wear=1):
 w,h=im.size
 f=noise(w,h,w,h)*4+noise(w,h,w//4,h//4)*3+noise(w,h,22,18)*5+noise(w,h,80,4)*2
 image(np.array(im)+f[...,None]*wear).save(out/(n+'.png'))
def letters(d,xy,txt,h,c='#ffe2a1',w=999):
 while True:
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',h)
  if d.textlength(txt,font=font)<w:break
  h-=1
 d.text(xy,txt,font=font,fill=c,anchor='mm')
def bolted(d,x,y,w,h,c):
 d.rectangle((x,y,x+w,y+h),fill=c,outline='#100f13',width=4)
 d.line([(x+4,y+h-5),(x+4,y+4),(x+w-5,y+4)],fill='#b49869',width=2)
 for i in (x+12,x+w-12):
  for j in (y+13,y+h-13):
   d.ellipse((i-4,j-4,i+4,j+4),fill='#443f39',outline='#bfa074')
for n,c in [('basalt',(58,61,66)),('brass',(186,132,65)),('ochre',(139,76,43)),('oxide',(55,100,101)),('claret',(117,38,39)),('umber',(134,101,73)),('black',(28,31,39)),('ivory',(204,176,126)),('amber',(254,188,89)),('ice',(113,209,214))]:
 w=h=128;y,x=np.mgrid[:h,:w];f=5*noise(w,h,5,13)+2*noise(w,h,49,2)
 f+=22*(y<4)+12*(x<4)-18*(y>115)-9*(x>124)
 paint(image(np.array(c)+f[...,None]),n,.32 if n in ('ice','amber') else 1)
roles=['ПРАЧЕЧНАЯ','КУХНЯ','СПАЛЬНЫЙ БЛОК','МАСТЕРСКАЯ','МЕДПУНКТ','ВОДОСБОР','ЯСЛИ','ТЕПЛОУЗЕЛ']
for j,role in enumerate(roles):
 col=['#446561','#763630','#435260','#706249','#79554d','#325a62','#546357','#764431'][j]
 im=Image.new('RGB',(768,512),'#21222a');d=ImageDraw.Draw(im)
 for a in range(6):
  x=a*128
  bolted(d,x,2,127,427,'#605c55' if a%3 else '#524d49')
  bolted(d,x,327,127,103,col)
  for l in range(7):d.line((x+19,345+10*l,x+109,345+10*l),fill='#191e24',width=6)
  for l in range(9):
   u=x+ri(15,108);y=ri(25,427);d.line((u,y,u+ri(-2,2),y+ri(3,25)),fill='#454447')
  bolted(d,x,431,127,79,'#333538')
 shift=0 if j%2 else 375
 x=shift+24
 bolted(d,x,41,342,247,col)
 letters(d,(x+171,125),'0'+str(j+1),137)
 letters(d,(x+171,219),role,37,w=300)
 d.line((x+31,254,x+311,254),fill='#d7a655',width=4)
 other=403-shift
 for k in range(2):
  xx=other+k*171;bolted(d,xx,46,162,242,'#313139')
  for i in range(12):
   d.rectangle((xx+15,70+i*14,xx+146,78+i*14),fill='#12171e')
   d.line((xx+15,69+i*14,xx+146,69+i*14),fill='#898175',width=2)
  d.rectangle((xx+47,248,xx+115,261),fill='#c89a59')
 for x in [9,381,751]:d.line((x,0,x,510),fill='#262427',width=7)
 paint(im.resize((512,512),Image.Resampling.LANCZOS),'sector'+str(j),1.18)
for key,txt,col in [('order','ВЕДОМСТВО  ·  УЧЁТ','#5f2429'),('compromise','ВЕДОМСТВО  /  ЖИТЕЛИ','#303747'),('residents','ОБЩИНА  ·  СВОБОДНЫЙ ЗАПАС','#184d52')]:
 im=Image.new('RGB',(1024,128),col);d=ImageDraw.Draw(im);bolted(d,1,1,1021,125,col)
 letters(d,(512,59),txt,86,w=974);paint(im,key,.59)
# Continuous 32 m focal plane. Layer depth, furnace smoke and lit streets live in one RGB atlas.
W,H=3328,1024
def skyline():
 y,x=np.mgrid[0:H,0:W];z=np.clip(y/H+.08*noise(W,H,7,10)+.022*noise(W,H,32,36),0,1)
 pixels=np.stack([39+145*z,73+102*z,91+58*z],-1)
 for u in (970,1800,2220,2880):
  pixels+=np.exp(-(((x-u)/395)**2+((y-600)/300)**2))[...,None]*[79,25,-6]
 im=image(pixels);d=ImageDraw.Draw(im)
 def tower(x,y,w,c,detail,spiral=0):
  top=y;d.rectangle((x-w,y,x+w,H+3),fill=c)
  hi=tuple(min(255,i+18) for i in c);sh=tuple(max(6,i-14) for i in c)
  d.rectangle((x-w,y,x-w*.68,H),fill=hi);d.rectangle((x+w*.43,y,x+w,H),fill=sh)
  for k in range(-2,3):
   a=x+k*w*.38;z=y-ri(9,45)
   d.rectangle((a-3,z,a+5,H),fill=sh)
   if k%2==0:d.polygon([(a-4,z),(a,z-ri(28,68)),(a+5,z)],fill=sh)
  if spiral:
   for k in range(-1,2):
    a=x+k*w*.53;z=y-ri(42,81);v=w*.18
    d.rectangle((a-v,z,a+v,y+5),fill=sh)
    d.polygon([(a-v,z),(a,z-(100 if not k else 52)),(a+v,z)],fill=c)
    d.line((a,z,a,z-(126 if not k else 64)),fill=hi,width=2)
    d.ellipse((a-3,z-3,a+3,z+3),fill='#ffb255')
  for b in range(y,H+18,ri(32,64)):
   d.rectangle((x-w-4,b,x+w+4,b+6),fill=sh);d.line((x-w-3,b,x+w,b),fill=hi,width=2)
   if detail:
    for k in range(int(x-w+7),int(x+w-4),9):
     col=r.choice(['#ffbe62','#ffe6a2','#e98741','#a5d9dc']) if r.random()<detail else sh
     d.rectangle((k,b+11,k+3,b+ri(15,25)),fill=col)
 for dep,co in enumerate([(111,137,141),(83,108,116),(53,75,87),(31,45,55)]):
  x=-20
  while x<W+100:
   w=ri(15,37)+10*dep;t=ri(245+dep*175,513+dep*145)+int(54*sin(x/200))
   tower(x,t,w,co,[0,.11,.24,.44][dep],dep>0 and ri(0,5)==1);x+=ri(w,2*w+23)
  if dep==1:
   for X,Y,R in [(380,270,78),(1200,302,83),(1950,226,88),(2080,373,48),(2690,281,64)]:tower(X,Y,R,(51,70,82),.54,1)
  if dep>0:
   for b in range(2):
    yy=280+dep*165+ri(-32,38);a=ri(-160,32);e=W+15
    d.rectangle((a,yy,e,yy+8+dep*3),fill=co)
    for k in range(a,e,71):
     d.line([(k,yy),(k+36,yy+41),(k+71,yy)],fill=co,width=4)
     if k%3:d.rectangle((k,yy-8,k+6,yy-4),fill='#ffd08a')
    d.line((a,yy+40,e,yy+40),fill=co,width=4)
  if dep<2:
   im=im.filter(ImageFilter.GaussianBlur(1.4));d=ImageDraw.Draw(im)
 for x,y,w in [(689,474,42),(1451,583,62),(2408,412,55),(3031,449,46)]:
  tower(x,y,w,(29,39,48),.64,1)
  for k in [-1,1]:
   for j in (0,15,25):
    d.line([(x+k*i,y-62+j+int(195*sin(i/550*pi)+i*.15)) for i in range(520)],fill='#232c36',width=3)
 for u in range(0,W,116):
  top=ri(886,982)
  d.rectangle((u,top,u+124,H),fill='#161f2b')
  for k in range(8):d.rectangle((u+14*k,top+7,u+14*k+6,top+14),fill='#ffac58' if k%4 else '#89bdcf')
 glare=im.point(lambda a:max(0,(a-164)*2)).filter(ImageFilter.GaussianBlur(8))
 return image(np.asarray(im,dtype=float)+np.asarray(glare)*.39+noise(W,H,W,H)[...,None]*2)
im=skyline();im.save('kit/panorama.png')
faces=json.load(open('base/epilogue-native-faces.json'))
panels=sorted({(round(f['min'][0]*36),round(f['max'][0]*36)) for f in faces if f['texture']=='AT_COOL' and f['normal'][2]>.99 and abs(f['min'][2]+833/36)<.001})
assert len(panels)==6
for j,(a,b) in enumerate(panels):
 im.crop((round((a/36+16)*104),0,round((b/36+16)*104),H)).resize((128 if b-a<100 else 512,1024),Image.Resampling.LANCZOS).save(out/('lens%d.png'%j))
Path('kit/panels.json').write_text(json.dumps(panels))
