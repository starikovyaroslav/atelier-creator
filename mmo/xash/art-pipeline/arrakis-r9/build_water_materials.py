#!/usr/bin/env python3
'''Original sandstone civic water-depot cladding and utility materials.
Uses only verified existing CC0 source photos and project's original materials.'''
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True);p.add_argument('--materials',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proven={'clay_plaster_diffuse.jpg':'82e43c68bddebb55a18577ae3cb0d01c02c23f086d342a854ff8a174d9f4fd73','worn_rock_natural_01_diffuse.jpg':'ef6c74732c61974c5df7f0f7185e7d6a97308198bf10aec7a0e95e953a617d9e','dry_ground_01_diffuse.jpg':'75222fc97a82b635a09cf8f2891dd58bc42e49599b9fda920b2c50193fe85e9f'}
existing={'AR_PLASTER.tga':'91b754c069180ee572ad791efbabefcf89eb59d12986839c88f7f2c5e6a814eb','AR_COPPER.tga':'5282785d8176f2aec030b256f4dd3614acdab3968b4ffbdd56c357e3fa501947','AR_CERAMIC.tga':'1b7fd3c9ead73ab8457b689430258e15820f84d6466498368f62aefae7911179','AR_DARK.tga':'6ee870751bba31ec9ee4ac918c71274c2c4b6b0743842d8cfb9111a1cbd1d369'}
for n,h in proven.items():assert sha(a.assets/n)==h
for n,h in existing.items():assert sha(a.materials/n)==h
src={n.split('_diffuse')[0]:np.array(Image.open(a.assets/n).convert('RGB')).astype('float32') for n in proven}
def sample(arr,u,v):
 h,w=arr.shape[:2];x=(u%1)*w;y=(v%1)*h;x0=np.floor(x).astype('int32')%w;y0=np.floor(y).astype('int32')%h;x1=(x0+1)%w;y1=(y0+1)%h;ax=x-np.floor(x);ay=y-np.floor(y);return (arr[y0,x0]*(1-ax)[...,None]+arr[y0,x1]*ax[...,None])*(1-ay)[...,None]+(arr[y1,x0]*(1-ax)[...,None]+arr[y1,x1]*ax[...,None])*ay[...,None]
def norm(a):
 l=a@np.array([.2126,.7152,.0722]);return np.clip((l-np.median(l))/max(9,np.quantile(l,.9)-np.quantile(l,.1)),-1.45,1.45)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
# Unique authored cladding elevation: two 512x512 atlas halves with shared
# exact seam. Full stone face width8.84m, height4.86m; weathered blocks have
# intentionally varying course heights, offset joints, mineral banding.
y,x=np.mgrid[0:512,0:1023];u=x/1022;v=y/511;mx=u*8.84;my=(1-v)*4.86
cl=norm(sample(src['clay_plaster'],mx*.81+.18*np.sin(my*1.6),my*.86+.09*np.sin(mx*2.7)))
ro=norm(sample(src['worn_rock_natural_01'],mx*.58+.14*np.sin(my*1.31),my*.62+.11*np.sin(mx*1.8)))
dr=norm(sample(src['dry_ground_01'],mx*.89+.12*np.sin(my*1.4),my*.92+.15*np.sin(mx*2.2)))
# Distinctively weathered local blocks, not one uniform yellow wall.
courses=[0,.58,1.28,2.01,2.87,3.54,4.23,4.86];rng=np.random.default_rng(90731);block=np.zeros_like(mx);joint=np.zeros_like(mx);rim=np.zeros_like(mx)
for i in range(len(courses)-1):
 lo,hi=courses[i:i+2];mask=(my>=lo)&(my<hi if i<len(courses)-2 else my<=hi)
 edges=[0];
 while edges[-1]<8.5:edges.append(min(8.84,edges[-1]+float(rng.uniform(1.05,2.2))))
 if edges[-1]<8.84:edges[-1]=8.84
 for j,(aa,bb) in enumerate(zip(edges,edges[1:])):
  m=mask&(mx>=aa)&(mx<=bb);block[m]=rng.uniform(-13,10)
 for e in edges[1:-1]:
  wobble=.015*np.sin(my*14.1+i+e)+.008*np.sin(my*37+e*5);dist=mx-e-wobble;dark=np.exp(-(dist/(.023+.008*np.sin(my*13+e)**2))**2)*mask;highlight=np.exp(-((dist-.026)/.016)**2)*mask;joint=np.maximum(joint,dark);rim=np.maximum(rim,highlight)
for i,e in enumerate(courses[1:-1]):
 wobble=.012*np.sin(mx*4.2+i)+.009*np.sin(mx*16.8+i*2);dist=my-e-wobble;dark=np.exp(-(dist/.021)**2);highlight=np.exp(-((dist-.028)/.015)**2);joint=np.maximum(joint,dark);rim=np.maximum(rim,highlight)
strata=6*np.sin(my*9.4+.22*np.sin(mx*2.1))+3*np.sin(my*18.6+mx*.91)+4*np.cos(mx*.86+my*.42);base=np.array([173,145,111]);bottom=np.exp(-my*.92)*(8+4*np.sin(mx*1.8)**2);top=np.exp(-(4.86-my)*2.5)*7
# Wind scours one edge; local dark mineral wash down from eventual utility
# mounting points, intentionally restrained.
wash=np.zeros_like(mx)
for z0,w,amount in [(2.1,.19,8),(5.5,.16,10),(7.7,.24,7)]:wash+=np.exp(-((mx-z0-.07*np.sin(my*3.2)) / w)**2)*smooth((4.3-my)/2.0)*amount
m=cl*15+ro*22+dr*7+block+strata-bottom-top-wash-joint*28+rim*9
rgb=np.uint8(np.clip(base+m[...,None]*np.array([1,.96,.89]),0,255));stone=Image.fromarray(rgb);stone.save(a.out/'water_wall_source.png');pal=stone.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);rgb=np.array(pal.convert('RGB'));Image.fromarray(rgb[:,:512]).save(a.out/'stone_westhalf.png');Image.fromarray(rgb[:,511:]).save(a.out/'stone_easthalf.png')
# Weathered bronze/copper utility plate and tubing. Existing original project
# material is the source; added patina and directional brush grain.
y,x=np.mgrid[0:512,0:512];u=x/511;v=y/511;old=np.array(Image.open(a.materials/'AR_COPPER.tga').convert('RGB').resize((512,512))).astype(float);grain=norm(old);rock=norm(sample(src['worn_rock_natural_01'],u*3+.07*np.sin(v*8),v*3+.05*np.sin(u*11)));pat=smooth((.5+.26*np.sin(2*np.pi*(2*u+v))+.19*np.sin(2*np.pi*(u-3*v))+.12*rock-.45)/.42);base=np.array([112,79,52]);oxid=np.array([63,90,79]);metal=base*(1-pat[...,None])+oxid*pat[...,None];metal+=(grain*17+rock*9+3*np.sin(v*220+.4*np.sin(u*30)))[...,None]*np.array([1,.91,.78]);metal=np.uint8(np.clip(metal,0,255));Image.fromarray(metal).save(a.out/'copper_patina.png')
# Ceramic/dark utility atlas. Lower left/upper left quadrants generic enamel;
# right upper quadrant is original water measure panel, lower right dark
# gasket/vent texture. UV subrects selected per fixture, no repeated lettering.
old=np.array(Image.open(a.materials/'AR_CERAMIC.tga').convert('RGB').resize((512,512))).astype(float);cl=norm(old);rough=norm(sample(src['clay_plaster'],u*4,v*4));iv=np.uint8(np.clip(np.array([91,113,102])+(cl*13+rough*12)[...,None]*np.array([.9,1,.95]),0,255));im=Image.fromarray(iv);d=ImageDraw.Draw(im);font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';small=ImageFont.truetype(font,14);large=ImageFont.truetype(font,25)
# Dark gasket field (right bottom quarter); brushed graphite detail.
dark=np.array(Image.open(a.materials/'AR_DARK.tga').convert('RGB').resize((256,256)));im.paste(Image.fromarray(dark),(256,256));d=ImageDraw.Draw(im)
d.rounded_rectangle((267,11,500,244),radius=17,fill=(61,87,81),outline=(150,167,140),width=5);d.rounded_rectangle((281,25,486,229),radius=11,outline=(31,46,43),width=3)
d.text((384,49),'РЕЗЕРВ',font=large,anchor='mm',fill=(202,211,183));# original water measure icon, no franchise mark
for cx,k in ((334,0),(384,1),(434,2)):
 cy=112;pts=[(cx,cy-26),(cx-15,cy-3),(cx-15,cy+10),(cx,cy+22),(cx+15,cy+10),(cx+15,cy-3)];d.polygon(pts,fill=(134,172,154));d.line(pts+[pts[0]],fill=(28,50,45),width=2)
 for j in range(3):d.line((cx-13,cy+41+j*12,cx+13,cy+41+j*12),fill=(160,182,156) if j==k else (99,129,117),width=3)
d.text((384,205),'МЕРЫ  •  УЧЁТ',font=small,anchor='mm',fill=(186,204,182));im.save(a.out/'ceramic_utility_atlas.png')
# Material records for native export; no third-party unverified asset.
files=['stone_westhalf.png','stone_easthalf.png','copper_patina.png','ceramic_utility_atlas.png'];out=dict(status='original-water-facade-materials',sourcePhotos=proven,existingOriginalMaterials=existing,materials={n:sha(a.out/n) for n in files},stoneDecodedSourceSeamMax=int(np.abs(np.array(Image.open(a.out/'stone_westhalf.png'))[:,-1].astype(int)-np.array(Image.open(a.out/'stone_easthalf.png'))[:,0].astype(int)).max()),scope='Original contextual cladding/utility art with derived CC0 mineral photos and existing project materials; no copied franchise asset or audio. Actual art pending.');(a.out/'material-provenance.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
