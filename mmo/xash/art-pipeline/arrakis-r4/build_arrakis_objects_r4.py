#!/usr/bin/env python3
'''Original native water/condensate mechanisms and real branch marker fixtures.
Uses the project-owned R2 Studio v10 static writer; no third-party art/audio.
'''
import argparse,sys,math,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--writer',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.writer));from build_worm_r2 import native,smooth_mesh
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
MODES={'water':['sealed','open','filled'],'condenser':['idle','inspected','recovered','community','expedition'],'shade':['marker'],'direct':['marker']}
ANCHORS={'water':[-13,1.47,24.55],'condenser':[18,1.47,-13.5],'shade':[-28,0,-1],'direct':[-4,0,3]}

def material(rgb,seed):
 rng=np.random.default_rng(seed);y,x=np.mgrid[0:128,0:128];v=3*np.sin(x/128*math.tau*9)+2*np.cos(y/128*math.tau*12)+rng.normal(0,1.5,(128,128));return np.uint8(np.clip(np.array(rgb)+v[...,None],0,255))
def panel(kind,mode):
 w,h=512,256;im=Image.new('RGB',(w,h),(36,48,46));d=ImageDraw.Draw(im);d.rectangle((6,6,w-7,h-7),outline=(164,143,98),width=5);d.rectangle((17,17,w-18,h-18),outline=(90,112,102),width=2)
 for x in (10,w-11):
  for y in (10,h-11):d.ellipse((x-3,y-3,x+3,y+3),fill=(191,168,120))
 if kind=='water':title='ДОЗАТОР ВОДЫ';sub={'sealed':'ПЛОМБА · ЗАКРЫТО','open':'КЛАПАН · ОТКРЫТ','filled':'2 МЕРЫ · ВЫДАНО'}[mode];accent=(114,203,182) if mode=='filled' else (224,180,102)
 elif kind=='condenser':title='РЕЗЕРВ КОНДЕНСАТОРА';sub={'idle':'ПРОВЕРКА · 01','inspected':'РЕЗЕРВ 1 · ДОСТУПЕН','recovered':'1 МЕРА · СОБРАНО','community':'ОБЩИНЕ · ПЕРЕДАНО','expedition':'ЭКСПЕДИЦИИ · СОХРАНЕНО'}[mode];accent=(119,204,182) if mode in ('recovered','community') else (225,179,103)
 else:title='ТЕНЬ' if kind=='shade' else 'ПРЯМОЙ ПУТЬ';sub='МЕТКА · КАМЕНЬ' if kind=='shade' else 'МЕТКА · ТЕРРАСА';accent=(125,204,188) if kind=='shade' else (229,174,90)
 d.rectangle((19,19,w-20,30),fill=accent);d.text((w/2,104),title,font=ImageFont.truetype(FONT,35),fill=(231,213,173),anchor='mm');d.line((50,151,w-50,151),fill=(132,142,117),width=2);d.text((w/2,193),sub,font=ImageFont.truetype(FONT,22),fill=accent,anchor='mm');return np.array(im)

def mesh(name,p,t,uv,mat):return smooth_mesh(p,uv,t,mat,name)
def box(x0,x1,y0,y1,z0,z1,mat,name='box'):
 faces=[[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]];p=[];t=[];uv=[]
 for f in faces:i=len(p);p+=f;uv.extend([(0,0),(1,0),(1,1),(0,1)]);t.extend([(i,i+1,i+2),(i,i+2,i+3)])
 return mesh(name,p,t,uv,mat)
def quad(x0,x1,y,z0,z1,mat,name='front label'):
 return mesh(name,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2),(0,2,3)],[(0,0),(1,0),(1,1),(0,1)],mat)
def disk(cx,cz,y,r,mat,n=24,name='indicator'):
 p=[(cx,y,cz)]+[(cx+r*math.cos(j/n*math.tau),y,cz+r*math.sin(j/n*math.tau)) for j in range(n)];uv=[(.5,.5)]+[(.5+.5*math.cos(j/n*math.tau),.5+.5*math.sin(j/n*math.tau)) for j in range(n)];t=[(0,j+1,(j+1)%n+1) for j in range(n)];return mesh(name,p,t,uv,mat)
def bar(cx,cz,y,angle,length,width,mat,name='lever'):
 dx=math.cos(angle)*length;dz=math.sin(angle)*length;px=-math.sin(angle)*width/2;pz=math.cos(angle)*width/2;p=[(cx-px,y,cz-pz),(cx+dx-px,y,cz+dz-pz),(cx+dx+px,y,cz+dz+pz),(cx+px,y,cz+pz)];return mesh(name,p,[(0,1,2),(0,2,3)],[(0,0),(1,0),(1,1),(0,1)],mat)
def fixtures(kind,mode):
 # Materials: dark chassis, warm frame, teal indicator, amber indicator, sign.
 m=[]
 if kind in ('water','condenser'):
  # Existing native BSP foundation remains physical. Fascia replaces the old
  # thin hero MDL at exactly its verified anchor and never projects across route.
  m.append(box(-1.43,1.43,-.86,-.72,-1.34,-.16,0,'body'))
  for x in (-1.38,1.38):m.append(box(x-.045,x+.045,-.93,-.84,-1.30,-.20,1,'frame'))
  for z in (-1.29,-.21):m.append(box(-1.4,1.4,-.92,-.84,z-.04,z+.04,1,'frame'))
  m.append(quad(-1.31,1.31,-.935,-.58,-.26,4,'native readable state'))
  if kind=='water':
   # Physical quantity pair and visible rotary valve position.
   for i,x in enumerate((-.90,-.43)):
    m.append(box(x-.18,x+.18,-.97,-.90,-1.16,-.70,1,'reservoir housing'))
    m.append(box(x-.135,x+.135,-1.0,-.96,-1.10,-.77,2 if mode=='filled' else 0,'physical measure indicator'))
   cx,cz=.75,-.91;m.append(disk(cx,cz,-.99,.30,1));m.append(disk(cx,cz,-1.005,.235,0));ang={'sealed':-math.pi/2,'open':0,'filled':math.pi/2}[mode];m.append(bar(cx,cz,-1.016,ang,.215,.055,2 if mode=='filled' else 3));m.append(disk(cx,cz,-1.02,.045,1))
  else:
   # Reserve gauge and actual visible diverter selection.
   cx,cz=-.78,-.91;m.append(disk(cx,cz,-.99,.30,1));m.append(disk(cx,cz,-1.005,.235,0));ang={'idle':-2.2,'inspected':-.9,'recovered':.9,'community':.9,'expedition':.9}[mode];m.append(bar(cx,cz,-1.016,ang,.215,.055,2 if mode!='idle' else 3));m.append(disk(cx,cz,-1.02,.045,1));
   for x,selected in ((.37,mode=='community'),(.94,mode=='expedition')):
    m.append(box(x-.20,x+.20,-.98,-.89,-1.13,-.73,1,'allocation socket'));m.append(box(x-.145,x+.145,-1.01,-.97,-1.07,-.80,2 if selected else 0,'allocation lamp'))
   a={'idle':math.pi/2,'inspected':math.pi/2,'recovered':math.pi/2,'community':2.7,'expedition':.3}[mode];m.append(bar(.66,-1.20,-1.025,a,.19,.05,3,'diverter lever'))
 else:
  m.append(box(-.36,.36,-.22,.22,0,.12,0,'marker foot'))
  m.append(box(-.09,.09,-.09,.09,.12,1.39,1,'marker upright'))
  m.append(box(-.49,.49,-.13,.13,1.10,1.58,0,'marker sign'))
  m.append(quad(-.45,.45,-.145,1.14,1.54,4,'branch marker sign'))
  m.append(box(-.08,.08,-.15,-.11,1.58,1.68,2 if kind=='shade' else 3,'marker light'))
 return m

a.out.mkdir(parents=True,exist_ok=True);entries=[]
for kind,modes in MODES.items():
 for mode in modes:
  name=f'hive_arrakis_r4_{kind}_{mode}';imgs=[material((44,57,54),1),material((151,120,75),2),material((108,210,177),3),material((225,176,91),4),panel(kind,mode)];raw,stats=native(name,fixtures(kind,mode),imgs);path=a.out/(name+'.mdl');path.write_bytes(raw);entries.append({'kind':kind,'mode':mode,'id':name,'file':path.name,'anchor':ANCHORS[kind],'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),**stats})
(a.out/'manifest.json').write_text(json.dumps({'version':1,'zone':'basin','protocol':2,'entries':entries},indent=2)+'\n');print('original native props',len(entries),'bytes',sum(e['bytes'] for e in entries))
