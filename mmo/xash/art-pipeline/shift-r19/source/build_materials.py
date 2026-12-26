"""Original public records palette; preserves old texture UV scale/mip sizes.
All inputs are existing V58 art micrograin, original brush surface or generated
original graphics. No downloaded third party content."""
import json,hashlib,struct
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
R=Path(__file__).resolve().parents[1];O=R/'materials';K=R/'kit'
B=R.parent/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/materials'
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
S=512;Y,X=np.mgrid[0:S,0:S];u=X/4;v=Y/4;T=2*np.pi
sin=lambda q:np.sin(T*q);cos=lambda q:np.cos(T*q)
def dist(a,c,p):return abs((a-c+p/2)%p-p/2)
def groove(a,c,p,w):return np.exp(-(dist(a,c,p)/w)**2)
def oldgrain(name):
 p=B/(name+'.tga');a=np.asarray(Image.open(p).convert('RGB').resize((S,S),Image.Resampling.LANCZOS),float)
 lum=a@np.array([.2126,.7152,.0722]);micro=np.clip((lum-np.median(lum))/max(8,np.quantile(lum,.9)-np.quantile(lum,.1)),-1.6,1.6)
 fine=lum-gaussian_filter(lum,1.2,mode='wrap');fine=np.clip(fine/max(3,np.quantile(abs(fine),.9)),-2,2)
 return micro,fine,H(p)
def make(source,base,kind):
 m,f,pin=oldgrain(source);st=sin(u/128*3+.24*sin(v/128*2))*2.6+cos(v/128*3+.1*sin(u/128))*1.7;shade=m*13+f*3+st;h=m*.0013+f*.00035
 if kind in ('steel','iron','rail','brass'):
  span={'steel':64,'iron':32,'rail':32,'brass':64}[kind]
  seam=groove(u,0,span,.56);bevel=groove(u,1.6,span,.55);scuff=sin(v/128+.17*sin(u/64))**10*(.5+.5*cos(u/128*2))
  riv=np.exp(-((dist(u,span-4,span)/.85)**2+(dist(v,5,32)/.85)**2))
  shade+=-seam*12+bevel*9+scuff*5+riv*11;h+=-.002*seam+.0013*bevel+.002*riv
 elif kind=='stone':
  seam=np.maximum(groove(v,0,64,.6),groove(u+32*(np.floor(v/64)%2),0,64,.42));bevel=groove(v,1.1,64,.5)
  damp=sin(u/128*9+.14*sin(v/64))**10*(.5+.5*cos(v/128))
  shade+=-seam*14+bevel*7-damp*5;h+=-.003*seam+.0012*bevel
 elif kind=='floor':
  seam=np.maximum(groove(u,0,64,.55),groove(v,0,64,.55));rim=np.maximum(groove(u,1.1,64,.45),groove(v,1.1,64,.45));rub=cos(u/128*2+.24*sin(v/128))**12
  shade+=-seam*14+rim*6+rub*5;h+=-.003*seam+.0012*rim
 elif kind=='rack':
  # Existing BSP explicitly separates object/book faces from frame/shelf;
  # this is aged folio linen/leather, not a repeated false geometry drawer.
  fibers=sin(u/128*32)*sin(v/128*29);stain=sin(u/128*4+.4*sin(v/128))**6*cos(v/128*2)
  shade+=fibers*2.3+stain*4;h+=fibers*.00035
 elif kind=='enamel':
  chip=np.maximum(0,sin(u/128*19+.36*sin(v/128*23))*cos(v/128*17))**18
  shade+=chip*12;h-=chip*.001
 elif kind=='rib':
  grooveA=groove(u,0,32,.55);rolled=groove(u,8,32,1.1)
  shade+=-grooveA*14+rolled*12;h+=-.0025*grooveA+.0018*rolled
 rgb=np.uint8(np.clip(np.array(base)[None,None,:]+shade[...,None]+st[...,None]*np.array([.36,.10,-.26]),0,255));gx=(np.roll(h,-1,1)-np.roll(h,1,1))*68;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*68;norm=np.stack([-gx,-gy,np.ones_like(gx)],axis=-1);norm/=np.linalg.norm(norm,axis=2,keepdims=True);normal=np.uint8(np.clip((norm*.5+.5)*255,0,255))
 return Image.fromarray(rgb),Image.fromarray(normal),pin,float(norm[:,:,2].min())
def mip(name,im):
 levels=[im.resize((128//(2**i),128//(2**i)),Image.Resampling.LANCZOS) for i in range(4)];palim=levels[0].quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=bytes(palim.getpalette()[:768]).ljust(768,b'\0');pix=[a.quantize(palette=palim,dither=Image.Dither.NONE).tobytes() for a in levels];offs=[];pos=40
 for q in pix:offs.append(pos);pos+=len(q)
 (O/(name+'.miptex')).write_bytes(struct.pack('<16s6I',name.encode(),128,128,*offs)+b''.join(pix)+struct.pack('<H',256)+pal+b'\0\0')
rows=[]
for name,source,base,kind in [
 ('R19_STONE','AT_STONE',[66,65,57],'stone'),('R19_FLOOR','AT_FLOOR',[55,55,48],'floor'),
 ('R19_STEEL','AT_STEEL',[56,62,62],'steel'),('R19_IRON','AT_IRON',[40,46,46],'iron'),
 ('R19_RIB','AT_RIB',[63,65,57],'rib'),('R19_BRASS','AT_BRASS',[96,76,48],'brass'),
 ('R19_FOLIO','AT_ARCHIVE',[64,71,65],'rack'),('R19_PAINT','AT_PAINT',[91,60,51],'enamel'),
 ('R19_RAIL','AT_RAIL',[57,66,60],'rail'),('R19_ARCH','AT_MEDIEVAL',[83,73,54],'stone')]:
 im,n,pin,nmin=make(source,base,kind);im.save(O/(name+'.tga'));n.save(O/(name+'_normal.tga'));mip(name,im)
 rows.append(dict(name=name,source=source,sourceSha256=pin,median=np.median(np.asarray(im),axis=(0,1)).tolist(),normalMinZ=nmin,nativeSize=[128,128],hdSize=[S,S],hashes={x:H(O/(name+x)) for x in ['.tga','_normal.tga','.miptex']}))
# MDL materials in fixed order; repeat maps 512x512, graphics 512 square to keep old native cost bounded.
kit=[]
for name,source,base,kind in [
 ('blackened','AT_IRON',[64,70,68],'iron'),('antiqued','AT_BRASS',[111,83,46],'brass'),
 ('burgundy','AT_PAINT',[80,39,31],'enamel'),('archiveGreen','AT_ARCHIVE',[49,76,65],'rack')]:
 im,n,pin,nmin=make(source,base,kind);im.save(K/(name+'.png'));n.save(K/(name+'_normal.png'))
 kit.append(dict(id=name,source=source,sourceSha256=pin,albedo=H(K/(name+'.png')),normal=H(K/(name+'_normal.png'))))
# Custom authored records plaque graphic, Cyrillic labels not borrowed logos.
# 512-square image deliberately arranged as a tall readable enamel sign,
# UV assignment for plaque front uses full image without mirroring.
font='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
sans='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
assert Path(font).exists(),font
for name,title,subtitle,lines in [
 ('recordsSign','УЧЁТ','ПУБЛИЧНЫЙ АРХИВ',['СЕКТОР VII','СВЕРКА НАРЯДОВ','ДОПУСК ПО ЗАПИСИ','АРХИВ  +3 М  →']),
 ('stairsSign','АРХИВ','УРОВЕНЬ +3 М',['КНИГА СМЕНЫ','ДЕЛА И КОПИИ','СВЕРКА ЗАПИСЕЙ','ПРОХОД  ↑']),
 ('archiveSeal','VII','ПУБЛИЧНАЯ ОПИСЬ',['ОПИСЬ  •  НАРЯДЫ','ХРАНИТЬ В ПОРЯДКЕ','ПРОВЕРЕНО ПЕЧАТЬЮ','УЧЁТ НЕ ПРЕРЫВАТЬ'])]:
 im,n,pin,nmin=make('AT_PAINT',[34,58,51],'enamel');d=ImageDraw.Draw(im)
 d.rounded_rectangle((9,9,502,502),radius=11,outline=(178,139,79),width=5);d.rectangle((26,26,485,485),outline=(115,98,69),width=2)
 d.line([(30,114),(482,114)],fill=(173,130,72),width=3);d.line([(35,236),(477,236)],fill=(164,130,74),width=2)
 def center(t,y,maxsize,col,fp=font):
  fs=maxsize;f=ImageFont.truetype(fp,fs)
  while d.textlength(t,font=f)>428:fs-=1;f=ImageFont.truetype(fp,fs)
  d.text((256,y),t,font=f,anchor='mm',fill=col)
 center('МУНИЦИПАЛЬНЫЙ ОТДЕЛ',69,27,(192,160,99))
 center(title,171,90,(220,195,136));center(subtitle,218,32,(192,169,110))
 for i,t in enumerate(lines):center(t,274+i*53,30,(194,188,156) if i<3 else (222,174,91),sans if i<3 else font)
 for x in (19,493):
  for y in (19,493):d.ellipse((x-4,y-4,x+4,y+4),fill=(199,154,80),outline=(30,28,20),width=1)
 im.save(K/(name+'.png'));n.save(K/(name+'_normal.png'))
 kit.append(dict(id=name,source='original graphic + AT_PAINT',sourceSha256=pin,albedo=H(K/(name+'.png')),normal=H(K/(name+'_normal.png')),text=[title,subtitle,*lines]))
 proof={'status':'original-records-palette-and-Cyrillic-graphics-from-pinned-V58-grain','materials':rows,'kit':kit}
 (R/'material.proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
print([(a['name'],a['median']) for a in rows]);print([k['id'] for k in kit])
