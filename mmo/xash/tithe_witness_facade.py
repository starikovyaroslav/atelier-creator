"""Original R2 east-bay witness/receiving facade, no external artwork.
Wall-mounted noncolliding detail only: lowered contrast, directional age,
functional layers, and a single regional illumination hierarchy.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageEnhance
from struct import pack
import numpy as np
import random,math
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def point(x,z,y):return tuple(round(v*36) for v in (x,-z,y))
def face(f,texture,offset='0 0 0 1 1'):
 return ' '.join('( %d %d %d )'%p for p in f)+f' {texture} {offset}'
def local(w,u,d,v):return point(u,24-d,v) if w=='south' else point(18-d,u,v)
def poly(w,outline,da,db,mat):
 # Native closed convex prism: each face plane is deliberately oriented inward.
 a=[local(w,u,da,v) for u,v in outline];b=[local(w,u,db,v) for u,v in outline];allp=np.array(a+b,float);center=allp.mean(0)
 fs=[a[:3],b[:3]]+[[a[i],a[(i+1)%len(a)],b[(i+1)%len(a)]] for i in range(len(a))]
 rows=[]
 for f in fs:
  n=np.cross(np.array(f[1])-f[0],np.array(f[2])-f[0]);assert np.linalg.norm(n)>0,(w,outline,da,db)
  if n@(center-f[0])<0:f=[f[0],f[2],f[1]]
  assert np.cross(np.array(f[1])-f[0],np.array(f[2])-f[0])@(center-f[0])>0
  rows.append(face(f,mat))
 return '{\n'+'\n'.join(rows)+'\n}'
def B(w,u0,u1,h0,h1,d0,d1,m):return poly(w,[(u0,h0),(u1,h0),(u1,h1),(u0,h1)],d0,d1,m)
def panel(w,u0,u1,h0,h1,d0,d1,m,dim=(256,256)):
 # Unique front face atlas. Native u world coordinate x(south) or -z(east);
 # engine texture basis for this wall is +x or +native y with vertical -z.
 s=B(w,u0,u1,h0,h1,d0,d1,'TT2_CAST').splitlines();sx=(u1-u0)*36/dim[0];sy=(h1-h0)*36/dim[1]
 # The second polygon cap is front (d1). For east, texture's positive y
 # points toward decreasing world z; use -sx to orient text upright.
 # South wall is viewed from the north: screen left is world +x.
 u=round(u1*36) if w=='south' else round(-u0*36);sx=-sx
 s[2]=s[2].split(' TT2_CAST')[0]+f' {m} {-u/sx:.6f} {round(h1*36)/sy:.6f} 0 {sx:.6f} {sy:.6f}'
 return '\n'.join(s)
def texture_base(md,name,size,tint,seed,amount=.72):
 rng=np.random.default_rng(seed);source=Image.open(md/(name+'.tga')).convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
 source=ImageEnhance.Color(source).enhance(.22)
 a=np.asarray(source,float)*(1-amount)+np.asarray(tint,float)*amount
 # Multiple scales, directional damp staining and fine worn grain.
 for grid,scale in ((5,10),(19,6),(71,3.8),(size,2.4)):
  n=rng.normal(127,25,(grid,grid)).clip(0,255).astype('uint8');v=np.asarray(Image.fromarray(n).resize((size,size),Image.Resampling.BICUBIC),float)
  a+=(v-127)[...,None]*scale/25
 streak=Image.new('L',(size,size),0);d=ImageDraw.Draw(streak);rr=random.Random(seed)
 for _ in range(75):
  x=rr.randrange(size);y=rr.randrange(size);length=rr.randrange(size//20,size//2);radius=rr.randrange(1,5)
  d.line((x,y,x+rr.choice([-1,0,1]),min(size-1,y+length)),rr.randrange(20,65),width=radius)
 a-=np.asarray(streak.filter(ImageFilter.GaussianBlur(2)),float)[...,None]*.33
 return Image.fromarray(np.uint8(a.clip(0,255)),'RGB')
def wear(im,seed,n=110):
 d=ImageDraw.Draw(im);r=random.Random(seed);w,h=im.size
 for i in range(n):
  x=r.randrange(4,w-4);y=r.randrange(4,h-4);l=r.randrange(2,15);d.line((x,y,min(w-2,x+l),y+r.choice([0,1,2])),fill=(74,70,53) if i%5==0 else (39,41,37),width=1)
 return im
def rivet(d,x,y):
 d.ellipse((x-4,y-4,x+4,y+4),fill=(24,25,23),outline=(115,98,61))
 d.arc((x-3,y-3,x+3,y+3),180,300,fill=(147,131,84),width=1)
def materials(md):
 md=Path(md);out={}
 out['TT2_CAST']=wear(texture_base(md,'AT_STEEL',256,(43,47,44),38),52)
 out['TT2_OXIDE']=wear(texture_base(md,'AT_BRASS',256,(91,70,40),41,.82),78,150)
 out['TT2_RECESS']=texture_base(md,'AT_STONE',256,(22,28,29),81,.87)
 out['TT2_STONE']=texture_base(md,'AT_STONE',256,(48,54,49),99,.78)
 out['TT2_PIPE']=wear(texture_base(md,'AT_STEEL',256,(52,65,58),103,.84),91)
 im=texture_base(md,'AT_STEEL',256,(36,45,43),115,.82);d=ImageDraw.Draw(im)
 d.rectangle((3,3,252,252),fill=(28,34,32),outline=(92,85,58),width=2)
 for y in range(12,245,18):
  d.rectangle((12,y,243,y+12),fill=(12,16,16));d.rectangle((12,y,243,y+4),fill=(58,67,61));d.line((13,y+4,242,y+4),fill=(103,108,88))
 for x in (9,246):
  for y in (16,125,240):rivet(d,x,y)
 out['TT2_VENT']=im
 im=texture_base(md,'AT_STEEL',512,(38,45,42),167,.83);d=ImageDraw.Draw(im);d.rectangle((5,5,506,506),outline=(30,31,27),width=4);d.rectangle((15,15,496,496),outline=(100,87,56),width=4)
 for i in range(5):d.line((40,322+i*26,472,322+i*26),fill=(51,57,51),width=2)
 for x in (23,488):
  for y in (24,126,256,384,487):rivet(d,x,y)
 # Original inventory inspection device, not a fictional interactive.
 d.rectangle((51,53,460,276),fill=(22,31,30),outline=(102,91,60),width=4)
 d.rectangle((65,66,447,95),fill=(45,70,64));d.text((256,141),'Б-04',font=ImageFont.truetype(SERIF,88),fill=(174,195,166),anchor='mm')
 d.text((256,205),'КОНТРОЛЬ МЕРЫ',font=ImageFont.truetype(FONT,24),fill=(160,158,121),anchor='mm')
 d.text((256,242),'ПЕЧАТЬ • СВЕРКА',font=ImageFont.truetype(FONT,22),fill=(116,145,132),anchor='mm')
 for x in (86,180,274,368):
  d.rounded_rectangle((x,357,x+56,436),radius=4,fill=(19,24,24),outline=(73,75,55),width=2)
  d.rectangle((x+10,369,x+45,378),fill=(85,124,111));d.line((x+12,410,x+43,410),fill=(99,88,60),width=4)
 out['TT2_INSPECT']=im
 im=texture_base(md,'AT_STEEL',256,(45,50,45),179,.8);d=ImageDraw.Draw(im)
 d.rectangle((7,7,248,248),outline=(89,78,50),width=3);d.rectangle((18,18,237,237),outline=(24,31,30),width=4)
 for x in range(25,243,30):d.line((x,25,x,230),fill=(25,32,31),width=3)
 for y in (20,235):
  for x in (19,126,236):rivet(d,x,y)
 out['TT2_PANEL']=im
 return out
def miptex(name,image):
 assert name.isascii() and len(name)<16 and image.width==image.height and image.width in (256,512)
 sz=image.width;pal=image.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);palette=bytes(pal.getpalette()[:768]).ljust(768,b'\0')
 levels=[pal.resize((sz>>i,sz>>i),Image.Resampling.NEAREST).tobytes() for i in range(4)]
 off=[];o=40
 for l in levels:off.append(o);o+=len(l)
 return pack('<16s6I',name.encode(),sz,sz,*off)+b''.join(levels)+pack('<H',256)+palette+b'\0\0'
def detail(out):
 def box(w,a,b,c,d,e,f,m):out.append(B(w,a,b,c,d,e,f,m))
 def art(w,a,b,c,d,e,f,m,dim=(256,256)):out.append(panel(w,a,b,c,d,e,f,m,dim))
 # Wall-backed alcoves: original, readable silhouettes. Chamfered ribs,
 # low dark inset, upper functional ventilation, bronze edges at only key seams.
 def bay(w,u,inspection=False):
  box(w,u-1.42,u+1.42,.15,9.78,.01,.10,'TT2_STONE')
  # Tall recess shaped by a visible pointed crown, not flat applied texture.
  outline=[(u-1.12,.83),(u+1.12,.83),(u+1.12,5.75),(u+.86,7.03),(u,8.30),(u-.86,7.03),(u-1.12,5.75)]
  out.append(poly(w,outline,.102,.15,'TT2_RECESS'))
  for side in (-1,1):
   x=u+side*1.24
   box(w,x-.125,x+.125,.30,6.12,.15,.39,'TT2_CAST')
   box(w,x-.075,x+.075,.75,5.98,.39,.45,'TT2_OXIDE')
   for y in (.32,1.05,4.92,5.84):
    box(w,x-.20,x+.20,y,y+.15,.14,.47,'TT2_CAST')
  # Ring segments across pointed head, visually structural; recess remains deep.
  inn=[(-1.10,5.76),(-.855,7.02),(0,8.30),(.855,7.02),(1.10,5.76)]
  outer=[(-1.36,5.75),(-1.11,7.17),(0,8.74),(1.11,7.17),(1.36,5.75)]
  for i in range(4):
   o=[(u+inn[i][0],inn[i][1]),(u+inn[i+1][0],inn[i+1][1]),(u+outer[i+1][0],outer[i+1][1]),(u+outer[i][0],outer[i][1])]
   out.append(poly(w,o,.145,.43,'TT2_CAST'))
   # Thin dark brass accent following actual architectural edge.
   mid=[((a[0]*2+b[0])/3,(a[1]*2+b[1])/3) for a,b in zip(inn,outer)]
   out.append(poly(w,[(u+inn[i][0],inn[i][1]),(u+inn[i+1][0],inn[i+1][1]),(u+mid[i+1][0],mid[i+1][1]),(u+mid[i][0],mid[i][1])],.431,.49,'TT2_OXIDE'))
  # Lower machinery box and upper louvers are different function and scale.
  box(w,u-1.00,u+1.00,.22,.76,.15,.42,'TT2_CAST')
  box(w,u-.96,u+.96,.71,.83,.43,.50,'TT2_OXIDE')
  if inspection:
   art(w,u-.88,u+.88,1.06,4.43,.16,.29,'TT2_INSPECT',(512,512))
   box(w,u-.93,u+.93,4.45,4.58,.27,.39,'TT2_OXIDE')
   art(w,u-.80,u+.80,4.74,5.57,.16,.25,'TT2_VENT')
  else:
   art(w,u-.92,u+.92,1.03,3.19,.16,.26,'TT2_VENT')
   art(w,u-.92,u+.92,3.42,5.61,.16,.26,'TT2_PANEL')
   for h in (1.19,2.13,3.04,3.59,4.54,5.48):box(w,u-.96,u+.96,h,h+.09,.26,.34,'TT2_CAST')
  # Small inlaid work-light, not excessive lamps on every inch.
  if inspection:
   for x in (u-1.02,u+1.02):
    box(w,x-.075,x+.075,2.26,4.06,.32,.49,'TT2_CAST')
    box(w,x-.036,x+.036,2.51,3.81,.49,.535,'AT_COOL')
   box(w,u-.34,u+.34,6.18,7.00,.19,.33,'TT2_OXIDE')
  else:
   box(w,u-.13,u+.13,6.20,7.07,.15,.32,'TT2_PIPE')
 # South witness wall visible behind Sari, central inspection rectangle.
 for u in (8.85,12.25,15.65):bay('south',u,u==12.25)
 for u in (9.5,13.2,16.9,20.6):bay('east',u,u==13.2)
 # Continuous service plinth and elevated trunk tie both walls into one system.
 for w,a,b in [('south',7.18,17.74),('east',7.68,23.44)]:
  box(w,a,b,.10,.26,.07,.45,'TT2_CAST');box(w,a,b,.27,.37,.45,.51,'TT2_OXIDE')
  box(w,a,b,9.04,9.55,.02,.28,'TT2_CAST')
  box(w,a,b,9.57,9.70,.22,.47,'TT2_OXIDE')
  box(w,a,b,9.03,9.12,.28,.50,'TT2_PIPE')
  box(w,a,b,10.48,10.72,.02,.24,'TT2_PIPE')
  for u in np.linspace(a+.3,b-.3,5):
   box(w,u-.11,u+.11,9.00,9.74,.19,.45,'TT2_OXIDE')
   box(w,u-.09,u+.09,10.40,10.78,.18,.38,'TT2_CAST')
 # Corner conduit join visually follows south/east services, no freestanding form.
 box('south',17.42,17.78,.81,10.69,.13,.39,'TT2_PIPE')
 for y in (1.10,3.35,6.90,9.35,10.40):box('south',17.36,17.82,y,y+.16,.17,.48,'TT2_OXIDE')
def ambient_lights():
 # Distant soft accent; other room lights unmodified.
 return [(12.25,21.88,4.35,'124 172 162',125),(16.25,13.2,4.28,'176 139 92',105)]
def spots():
 # Local coordinated lighting, grazing the surface and retaining dark recesses.
 return [((12.25,21.15,5.90),(12.25,23.40,3.45),'135 208 200',920),
         ((8.70,21.75,7.65),(8.85,23.49,4.45),'218 167 97',680),
         ((15.60,21.68,7.60),(15.65,23.51,4.42),'123 188 190',660),
         ((15.50,13.20,6.10),(17.43,13.20,3.65),'157 206 194',870),
         ((16.0,20.60,7.25),(17.45,20.60,4.50),'221 168 105',690)]
