"""Four original kit materials, referenced CC0 mineral source and authored patina."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--photos',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins={'clay_plaster_diffuse.jpg':'82e43c68bddebb55a18577ae3cb0d01c02c23f086d342a854ff8a174d9f4fd73','worn_rock_natural_01_diffuse.jpg':'ef6c74732c61974c5df7f0f7185e7d6a97308198bf10aec7a0e95e953a617d9e'}
for n,h in pins.items():assert sha(a.photos/n)==h
S=512;y,x=np.mgrid[0:S,0:S];u=x/S;v=y/S;T=2*np.pi
sin=lambda x:np.sin(T*x);cos=lambda x:np.cos(T*x)
def tex(n,phase):
 im=np.array(Image.open(a.photos/n).convert('RGB').resize((S,S),Image.Resampling.LANCZOS),dtype=float);l=im@np.array([.2126,.7152,.0722]);l=np.roll(np.roll(l,phase,0),phase//2,1);return np.clip((l-np.median(l))/max(15,np.quantile(l,.9)-np.quantile(l,.1)),-1.5,1.5)
stone=tex('worn_rock_natural_01_diffuse.jpg',71);clay=tex('clay_plaster_diffuse.jpg',181);rust=(.5+.5*sin(4*u+.2*sin(v*2)))*(.5+.5*cos(v+.14));scrapes=(.5+.5*cos(32*u+.2*sin(5*v)))**8
rows=[]
for id,base,detail,tint,rough in [('iron',[112,117,109],12,np.array([10,-2,-8]),.78),('bronze',[149,111,70],15,np.array([17,4,-5]),.67),('ceramic',[99,121,112],9,np.array([2,4,-3]),.66),('lamp',[212,221,190],2,np.array([0,1,1]),.40)]:
 h=(stone*.55+clay*.45)*.016+(scrapes-.3)*.003
 shade=detail*(stone*.55+clay*.45)+4*sin(2*u+v)+2*cos(v*4-u)-4*scrapes
 if id=='lamp':shade=shade*.18
 rgb=np.uint8(np.clip(np.array(base)[None,None,:]+shade[...,None]+rust[...,None]*tint*.6,0,255))
 gx=(np.roll(h,-1,1)-np.roll(h,1,1))*5;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*5;norm=np.stack([-gx,-gy,np.ones_like(gx)],axis=-1);norm/=np.linalg.norm(norm,axis=-1,keepdims=True);n=np.uint8((norm*.5+.5)*255)
 q=np.uint8(np.clip(rough+(stone*.04+clay*.02),0,1)*255)
 for suffix,img in [('',rgb),('_normal',n),('_rough',q)]:Image.fromarray(img).save(a.out/(id+suffix+'.png'))
 rows.append(dict(id=id,albedo=sha(a.out/(id+'.png')),normal=sha(a.out/(id+'_normal.png')),rough=sha(a.out/(id+'_rough.png'))))
(a.out/'kit-material.proof.json').write_text(json.dumps({'status':'original-CC0-derived-kit-materials','pinnedPhotos':pins,'materials':rows,'nativeStudioAlbedoOnly':True},indent=2)+'\n')
