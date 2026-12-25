#!/usr/bin/env python3
"""Original coherent desert water-harvesting compound material family.
Only pinned CC0 Poly Haven mineral photos and prior original project surfaces.
Blender retains albedo/normal/roughness maps; native Studio uses same albedo,
not a claim of native PBR shading."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('--photos',type=Path,required=True);p.add_argument('--prior',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'clay_plaster_diffuse.jpg':'82e43c68bddebb55a18577ae3cb0d01c02c23f086d342a854ff8a174d9f4fd73','worn_rock_natural_01_diffuse.jpg':'ef6c74732c61974c5df7f0f7185e7d6a97308198bf10aec7a0e95e953a617d9e','dry_ground_01_diffuse.jpg':'75222fc97a82b635a09cf8f2891dd58bc42e49599b9fda920b2c50193fe85e9f'}
for n,h in pins.items():assert sha(a.photos/n)==h
prior={'copper_patina.png':'e8947d21d1d05636d7d39e0d1cc948a65a696850bfda7b3d1d3d68b20b7f41ec'}
for n,h in prior.items():assert sha(a.prior/n)==h
src={n.split('_diffuse')[0]:np.array(Image.open(a.photos/n).convert('RGB')).astype('float32') for n in pins}
def sample(arr,u,v):
 h,w=arr.shape[:2];x=(u%1)*w;y=(v%1)*h;x0=np.floor(x).astype('int32')%w;y0=np.floor(y).astype('int32')%h;x1=(x0+1)%w;y1=(y0+1)%h;ax=x-np.floor(x);ay=y-np.floor(y);return (arr[y0,x0]*(1-ax)[...,None]+arr[y0,x1]*ax[...,None])*(1-ay)[...,None]+(arr[y1,x0]*(1-ax)[...,None]+arr[y1,x1]*ax[...,None])*ay[...,None]
def norm(rgb):
 l=rgb@np.array([.2126,.7152,.0722]);return np.clip((l-np.median(l))/max(9,np.quantile(l,.9)-np.quantile(l,.1)),-1.45,1.45)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
Y,X=np.mgrid[0:512,0:512];u=X/511;v=Y/511
cl=norm(sample(src['clay_plaster'],u*2.7+.13*np.sin(v*8),v*2.8+.07*np.sin(u*11)))
ro=norm(sample(src['worn_rock_natural_01'],u*1.6+.1*np.sin(v*9),v*1.8+.09*np.sin(u*7)))
dr=norm(sample(src['dry_ground_01'],u*4.2+.05*np.sin(v*15),v*4.3+.04*np.sin(u*14)))
# Distinct broad stone fields: cut sandstone with varied masonry course/joint,
# a waxy eroded pale plaster/tower surface, related but not identical to R9.
def stone(name,base,seed,course_count,contrast):
 rng=np.random.default_rng(seed);courses=np.r_[0,np.cumsum(rng.uniform(.8,1.2,course_count))];courses=courses/courses[-1];block=np.zeros_like(u);joint=np.zeros_like(u);rim=np.zeros_like(u)
 for i,(l,h) in enumerate(zip(courses[:-1],courses[1:])):
  mask=(v>=l)&(v<=h);edges=np.r_[0,np.cumsum(rng.uniform(.15,.31,5))];edges=edges/edges[-1]
  for j,(aa,bb) in enumerate(zip(edges[:-1],edges[1:])):block[mask&(u>=aa)&(u<=bb)]=rng.uniform(-13,10)
  for e in edges[1:-1]:
   d=u-e-.004*np.sin(v*39+i);joint=np.maximum(joint,np.exp(-(d/.0048)**2)*mask);rim=np.maximum(rim,np.exp(-((d-.006)/.0038)**2)*mask)
 for i,e in enumerate(courses[1:-1]):
  d=v-e-.003*np.sin(u*29+i);joint=np.maximum(joint,np.exp(-(d/.0052)**2));rim=np.maximum(rim,np.exp(-((d-.006)/.004)**2))
 wash=np.zeros_like(u)
 for k,w in [(0.23,.035),(.61,.055),(.82,.029)]:wash+=np.exp(-((u-k-.025*np.sin(v*6))/w)**2)*smooth(v)*15
 strata=5*np.sin(v*61+.2*np.sin(u*12))+3*np.cos(u*11+v*22);height=ro*22+cl*15+dr*7+block+strata-joint*29+rim*7-wash-12*v**3
 rgb=np.uint8(np.clip(np.array(base)+height[...,None]*np.array([1,.96,.85])*contrast,0,255));return rgb,height
maps={}
for name,base,seed,courses,c in [('stone_field',(178,148,114),66432,6,1.0),('stone_tower',(192,161,124),66433,4,.83)]:
 rgb,h=stone(name,base,seed,courses,c);maps[name]=(rgb,h,.86,.04)
# Original copper family: dark oxidized seams, direction-grain, worn warmer highlights.
old=np.array(Image.open(a.prior/'copper_patina.png').convert('RGB')).astype(float);grain=norm(old);pat=smooth((.53+.22*np.sin(2*np.pi*(2*u+v))+.2*np.sin(2*np.pi*(u-3*v))+.12*ro-.45)/.42)
metal=np.array([112,75,47])*(1-pat[...,None])+np.array([55,79,71])*pat[...,None];height=grain*17+ro*7+3*np.sin(v*280+.4*np.sin(u*52))
metal=np.uint8(np.clip(metal+height[...,None]*[1,.9,.75],0,255));maps['copper']=(metal,height,.58,.2)
# Original utility atlas: teal enamel, graphite gasket, cream ceramic, and
# original station service plate. No franchise marks or prior label pixels.
h=cl*15+ro*10+dr*4
rgb=np.zeros((512,512,3),np.uint8)
for iy,ix,base in [(0,0,(79,108,99)),(0,1,(70,75,70)),(1,0,(177,162,130)),(1,1,(81,102,92))]:
 q=h[iy*256:(iy+1)*256,ix*256:(ix+1)*256];rgb[iy*256:(iy+1)*256,ix*256:(ix+1)*256]=np.uint8(np.clip(np.array(base)+q[...,None]*[.9,1,.95],0,255))
im=Image.fromarray(rgb);d=ImageDraw.Draw(im);font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.rounded_rectangle((267,268,500,500),radius=15,fill=(57,80,74),outline=(166,172,140),width=5);d.rounded_rectangle((280,281,487,487),radius=10,outline=(31,46,43),width=3)
d.text((384,309),'КОЛЛЕКТОР',font=ImageFont.truetype(font,24),anchor='mm',fill=(214,211,183));d.text((384,344),'07  •  РЕЗЕРВ',font=ImageFont.truetype(font,16),anchor='mm',fill=(188,205,181))
for k in range(3):
 cy=383+30*k;d.rounded_rectangle((310,cy-7,458,cy+7),radius=6,outline=(164,184,160),width=2);d.rounded_rectangle((313,cy-4,350+k*24,cy+4),radius=3,fill=(132,168,146))
rgb=np.array(im);maps['utility']=(rgb,h,.74,.1)
records={}
for name,(rgb,height,rough,variance) in maps.items():
 al=a.out/(name+'.png');Image.fromarray(rgb).save(al)
 dx=(np.roll(height,-1,1)-np.roll(height,1,1))*.035;dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.035;nn=np.stack([-dx,-dy,np.ones_like(dx)],axis=2);nn/=np.linalg.norm(nn,axis=2,keepdims=True)
 no=a.out/(name+'_normal.png');Image.fromarray(np.uint8(np.clip((nn*.5+.5)*255,0,255))).save(no)
 rop=a.out/(name+'_rough.png');Image.fromarray(np.uint8(np.clip((rough+variance*np.sin(height*.15))*255,0,255))).save(rop)
 records[name]=dict(albedo=sha(al),normal=sha(no),roughness=sha(rop),size=[512,512])
proof=dict(status='original-blender-material-family',sourceCC0Photos=pins,priorOriginal=prior,materials=records,native='albedo only native Studio; Blender source retains normal and roughness for authored PBR material')
(a.out/'material-provenance.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
