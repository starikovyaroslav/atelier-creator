#!/usr/bin/env python3
"""Original continuous rear-basin geology strip. Pinned CC0 mineral photos,
world-scale UVs and independent deterministic albedo/normal/roughness. Every
adjacent native model shares the exact strip-edge texels, not repeated blocks."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
p=argparse.ArgumentParser();p.add_argument('--photos',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'clay_plaster_diffuse.jpg':'82e43c68bddebb55a18577ae3cb0d01c02c23f086d342a854ff8a174d9f4fd73','worn_rock_natural_01_diffuse.jpg':'ef6c74732c61974c5df7f0f7185e7d6a97308198bf10aec7a0e95e953a617d9e','dry_ground_01_diffuse.jpg':'75222fc97a82b635a09cf8f2891dd58bc42e49599b9fda920b2c50193fe85e9f'}
for n,h in pins.items():assert sha(a.photos/n)==h
src={n.split('_diffuse')[0]:np.array(Image.open(a.photos/n).convert('RGB')).astype('float32') for n in pins}
def sample(arr,u,v):
 h,w=arr.shape[:2];x=(u%1)*w;y=(v%1)*h;x0=np.floor(x).astype('int32')%w;y0=np.floor(y).astype('int32')%h;x1=(x0+1)%w;y1=(y0+1)%h;ax=x-np.floor(x);ay=y-np.floor(y);return (arr[y0,x0]*(1-ax)[...,None]+arr[y0,x1]*ax[...,None])*(1-ay)[...,None]+(arr[y1,x0]*(1-ax)[...,None]+arr[y1,x1]*ax[...,None])*ay[...,None]
def norm(rgb):
 l=rgb@np.array([.2126,.7152,.0722]);return np.clip((l-np.median(l))/max(9,np.quantile(l,.9)-np.quantile(l,.1)),-1.45,1.45)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
# Eight adjoining 512-pixel strips; shared texels at their borders. In-world
# x −45..45m, v represents 0..7m height with continuous strata/erosion.
N=8;W=N*511+1;H=512;Y,X=np.mgrid[0:H,0:W];x=X/(W-1)*90-45;z=(1-Y/(H-1))*7
r=norm(sample(src['worn_rock_natural_01'],x*.44+.04*np.sin(z*1.6)+.03*np.cos(x*.5),z*.63+.04*np.sin(x*.45)))
c=norm(sample(src['clay_plaster'],x*.27+.02*np.sin(z*2.6),z*.44+.06*np.cos(x*.33)))
d=norm(sample(src['dry_ground_01'],x*.53+.08*np.sin(z*.92),z*.81+.02*np.sin(x*.43)))
# Distinct mineral layers obliquely weathered, not repeated horizontal bars.
strata=z + .16*np.sin(x*.32)+.10*np.cos(x*.73)+.08*np.sin(x*1.4+z*.6)
layer=.064*np.sin(strata*10.8)+.055*np.cos(strata*20.3+.45*np.sin(x*.26))+.035*np.sin(strata*36.2+.67*np.cos(x*.4))
cleft=np.maximum(0,np.cos(x*1.7+.7*np.sin(z*1.4)+.48*np.cos(x*.62)))**14
weather=.42+.31*np.sin(x*.17+.48*np.cos(z*.7))+.13*np.cos(x*.51+z*.92)
# Ground sand accumulates at the foot and naturally transitions to rock.
foot=1-smooth(z/.9);roughness=.45*r+.27*c+.18*d
base=np.stack([169+13*weather,139+9*weather,96+7*weather],axis=-1)
rock=base*(1+layer[...,None]+roughness[...,None]*.16-cleft[...,None]*.075)+np.array([8,3,-2])*r[...,None]
sand=np.array([183,155,113])*(1+d[...,None]*.09);rgb=np.clip(rock*(1-foot[...,None])+sand*foot[...,None],0,255)
height=(.38*r+.27*c+.22*d+layer*2-cleft*.12)*(1-.60*foot);dy,dx=np.gradient(height);n=np.stack([-dx*2.1,dy*2.1,np.ones_like(dx)],axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
rough=np.clip(0.79+roughness*.065+foot*.12,0,1);normal=np.uint8(np.clip((n*.5+.5)*255,0,255));rgb=np.uint8(rgb);rough=np.uint8(rough*255)
proof={'status':'pass-original-continuous-geology-material-strip','pinnedCC0':pins,'stripWidth':W,'height':H,'segments':N,'sharedEdgesExact':True,'nativeAlbedoOnly':True,'segmentsHashes':[]}
for i in range(N):
 sl=slice(i*511,i*511+512);name=f'rear_geology_{i:02}';files={}
 for suffix,arr in [('',rgb),('_normal',normal),('_rough',rough)]:
  pth=a.out/(name+suffix+'.png');Image.fromarray(arr[:,sl]).save(pth);files[suffix or 'albedo']=sha(pth)
 proof['segmentsHashes'].append({'segment':i,**files})
 if i>0:
  for suffix in ('','_normal','_rough'):
   x0=np.array(Image.open(a.out/(f'rear_geology_{i-1:02}'+suffix+'.png')));x1=np.array(Image.open(a.out/(name+suffix+'.png')));assert np.array_equal(x0[:,-1],x1[:,0])
(a.out/'rear-material-provenance.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
