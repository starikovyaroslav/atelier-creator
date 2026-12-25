#!/usr/bin/env python3
'''Original seamless wind-scoured basin hardpan material. Native BSP texture index7 only.
Source CC0 photographs are pinned, original periodic composition and baked micro shading.
Native 512 mip fallback + 1024 HD albedo and normal. No geometry/light/texinfo edits.'''
import argparse,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--base-bsp',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);sha=lambda b:hashlib.sha256(b).hexdigest();file_sha=lambda p:sha(p.read_bytes());TAU=2*np.pi
proven={'sand_01_diffuse.jpg':'a73b90eaa6d675ef57e7d48a8cf23e1f412e353ab2e29cf73930b8ecd4e76875','dry_ground_01_diffuse.jpg':'75222fc97a82b635a09cf8f2891dd58bc42e49599b9fda920b2c50193fe85e9f','worn_rock_natural_01_diffuse.jpg':'ef6c74732c61974c5df7f0f7185e7d6a97308198bf10aec7a0e95e953a617d9e','sand_01_nor_gl.jpg':'73984aecdc35b1ffbc322d64b7f8d8165b06970d11f37dd47010609fcb532704','dry_ground_01_nor_gl.jpg':'8faf30f0656721f861dba573006c3f90e38fcda8dad481d2369145b114c6b45e','worn_rock_natural_01_nor_gl.jpg':'77a5d3f833aa9613581a5c6ef11422923c04b529f893a16d25704529be7386dc'}
for n,h in proven.items():assert file_sha(a.assets/n)==h
S=1024;y,x=np.mgrid[0:S,0:S];u=x/S;v=y/S

def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def sin(x):return np.sin(TAU*x)
def cos(x):return np.cos(TAU*x)
def sample(arr,u,v):
 h,w=arr.shape[:2];x=(u%1)*w;y=(v%1)*h;x0=np.floor(x).astype('int32')%w;y0=np.floor(y).astype('int32')%h;x1=(x0+1)%w;y1=(y0+1)%h;ax=x-np.floor(x);ay=y-np.floor(y);return (arr[y0,x0]*(1-ax)[...,None]+arr[y0,x1]*ax[...,None])*(1-ay)[...,None]+(arr[y1,x0]*(1-ax)[...,None]+arr[y1,x1]*ax[...,None])*ay[...,None]
def tex(id,kind='diffuse'):return np.array(Image.open(a.assets/(id+'_'+kind+'.jpg')).convert('RGB')).astype('float32')/255
def photo(id,freq,seed):
 # Periodic integer-frequency micro sampling with independent phase warp;
 # no hard square tiling of any source photograph.
 ru=freq*u+.22*sin(2*v+u+seed)+.11*sin(5*u-3*v-seed)+seed;rv=freq*v+.19*sin(2*u-v-seed)+.08*cos(4*v+3*u+seed)+seed*.41
 rr=freq*(-v)+.16*sin(u+2*v+seed)+.13*sin(3*u-v);rs=freq*u+.13*sin(3*v-u+seed)+.07*cos(u+4*v)
 blend=(.50+.30*sin(u+v+seed)+.15*cos(3*u-2*v+seed))[...,None];c=sample(tex(id),ru,rv)*(1-blend)+sample(tex(id),rr,rs)*blend
 n0=sample(tex(id,'nor_gl'),ru,rv)*2-1;n1=sample(tex(id,'nor_gl'),rr,rs)*2-1;n1=n1[..., [1,0,2]]*np.array([1,-1,1]);n=n0*(1-blend)+n1*blend;n/=np.maximum(1e-7,np.linalg.norm(n,axis=-1,keepdims=True));return c,n
c,n=photo('sand_01',17,.47);d,nd=photo('dry_ground_01',12,.73);r,nr=photo('worn_rock_natural_01',5,.29)
def luminance(c):return c@np.array([.2126,.7152,.0722])
def norm(c):
 l=luminance(c);return np.clip((l-np.median(l))/max(.05,np.quantile(l,.9)-np.quantile(l,.1)),-1.3,1.3)
# Broad connected sediment/compact crust bands from several low-frequency
# harmonics, interrupted smaller patches, no hard outlines or isolated stamps.
flow=2*u+v+.19*sin(2*v-u+.31)+.11*cos(3*u+v-.5)
strata=.64*sin(flow+.14)+.31*cos(3*v-u+.18)+.21*sin(4*u+2*v+.42)+.12*sin(7*u-4*v+.23)
crust=smooth((strata+.23)/1.07)*(.74+.26*cos(2*u+3*v+.28)**2)
# Meandering wind ripple ridges, largely aligned in one physical wind direction,
# phase bent by broad bands, weakened in exposed stone. Two close frequencies
# create local beat/spacing variation rather than repetitive equal parallel bars.
phase=9*u+28*v+.65*sin(2*u+v+.37)+.33*sin(3*u-2*v-.14)+.17*cos(5*u+3*v+.31)
phase2=7*u+24*v+.47*sin(2*u-2*v+.17)+.29*cos(3*u+v+.61)
w=(.78*sin(phase)+.22*sin(phase2));asym=.64*w+.19*(w*w-.25)
windBreak=smooth((.62*sin(2*u-3*v+.29)+.42*cos(3*u+2*v+.47)+.17*sin(5*u-2*v+.14)+.49)/1.08)
wind=(1-.90*crust)*(.30+.70*windBreak);rip=asym*wind
# Practical source detail for wind hardpan: mixed photo grain, exposed mineral
# flecks, subtle coherent slope highlights. Color held around older native floor
# so baked lights remain correctly balanced; no global dark or orange wash.
ls,ld,lr=norm(c),norm(d),norm(r);micro=(ls*17*(1-.46*crust)+ld*15*crust+lr*19*crust);macro=8*sin(flow-.09)+5*cos(3*v-u+.24)-crust*22
ripShade=rip*18-7*np.exp(-((w+.68)/.19)**2)*wind+4*np.exp(-((w-.65)/.29)**2)*wind
# Distinct mineral chroma before source grade; normal relief retained in baked
# diffuse and separately authored native HD normal. Not a PBR runtime claim.
normal=n*(1-crust[...,None])+nd*(crust[...,None]*.55)+nr*(crust[...,None]*.45);normal/=np.maximum(1e-7,np.linalg.norm(normal,axis=-1,keepdims=True))
# Small embedded irregular mineral clasts in the exposed hardpan. Periodic
# seeded feature cells, sparse irregular radii and orientation, no copied
# stone silhouette. At physical scale most clasts are 6–18cm wide; only
# albedo/normal micro-detail, not separate geometry or collisions.
G=86;ix=np.floor(u*G).astype('int32');iy=np.floor(v*G).astype('int32');clast=np.zeros_like(u);clastShade=np.zeros_like(u)
def hsh(cx,cy,k):return np.mod(np.sin((cx%G)*127.1+(cy%G)*311.7+k*74.73)*43758.5453,1)
for dy in (-1,0,1):
 for dx in (-1,0,1):
  cx=ix+dx;cy=iy+dy;p0=hsh(cx,cy,1);p1=hsh(cx,cy,2);p2=hsh(cx,cy,3);p3=hsh(cx,cy,4);p4=hsh(cx,cy,5);rad=.105+.24*p2*p2
  xx=u*G-(cx+.14+.72*p0);yy=v*G-(cy+.14+.72*p1);angle=TAU*p3;rx=xx*np.cos(angle)+yy*np.sin(angle);ry=-xx*np.sin(angle)+yy*np.cos(angle);theta=np.arctan2(ry,rx);rr=np.sqrt((rx/rad)**2+(ry/(rad*(.56+.38*p4)))**2);edge=1+.13*np.sin(3*theta+angle)+.09*np.cos(5*theta-angle)
  visible=(hsh(cx,cy,6)<(.07+.37*crust));mask=smooth((edge-rr)/.23)*visible;relief=mask*(.46+.54*p2);clast=np.maximum(clast,relief);clastShade+=mask*((p4-.45)*26+12*np.clip((-xx+yy)/rad,-1,1)-6)
height=(rip*.83+crust*.11+lr*crust*.13)*.045+clast*.017;gx=(np.roll(height,-1,1)-np.roll(height,1,1))*.5*S/24.8889;gy=(np.roll(height,-1,0)-np.roll(height,1,0))*.5*S/24.8889
normal+=np.stack([-gx,-gy,np.zeros_like(gx)],axis=-1)*.92;normal/=np.maximum(1e-7,np.linalg.norm(normal,axis=-1,keepdims=True));light=np.array([-.28,.34,.90]);light/=np.linalg.norm(light);microLight=np.clip(normal@light-.90,-.4,.15)*12
rgb=np.array([178,154,121])+(micro+macro+ripShade+microLight+clastShade)[...,None]*np.array([1,.96,.90])+crust[...,None]*np.array([-2,0,3]);rgb=np.uint8(np.clip(rgb,0,255));normalRGB=np.uint8(np.clip((normal*.5+.5)*255,0,255))
Image.fromarray(rgb).save(a.out/'AR_FLOOR.tga');Image.fromarray(normalRGB).save(a.out/'AR_FLOOR_normal.tga');Image.fromarray(rgb).save(a.out/'floor-source-diagnostic.png')
# Native mip 512 with wrapped filtering, each 256/128/64 level generated
# from the same analytic field; share native palette. Exact original header and
# texture dimensions maintained, so original BSP/lightmap offsets remain exact.
def down(img,n):
 factor=img.shape[0]//n;f=gaussian_filter(img.astype('float32'),sigma=(factor*.48,factor*.48,0),mode='wrap');return np.uint8(np.clip(f[::factor,::factor],0,255))
base=a.base_bsp.read_bytes();assert sha(base)=='1ae5162fb16172cabbc39d19071ad5d2832e5db07dcaa2ac5df2a8f7d657c043';lumps=[struct.unpack_from('<ii',base,4+j*8) for j in range(15)];of,size=lumps[2];data=base[of:of+size];count=struct.unpack_from('<i',data)[0];offsets=struct.unpack_from('<'+'i'*count,data,4);pos=offsets[7];end=offsets[8];old=data[pos:end];name,w0,h0,*mo=struct.unpack_from('<16s6I',old);assert name.strip(b'\0')==b'AR_FLOOR' and w0==h0==512 and len(old)==348972 and mo==[40,262184,327720,344104]
levels=[Image.fromarray(down(rgb,k)) for k in (512,256,128,64)];palette=levels[0].quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);lev=[i.quantize(palette=palette,dither=Image.Dither.NONE).tobytes() for i in levels];pal=bytes(palette.getpalette()[:768]).ljust(768,b'\0');native=old[:40]+b''.join(lev)+struct.pack('<H',256)+pal+old[-2:];assert len(native)==len(old);result=base[:of+pos]+native+base[of+end:];assert len(result)==len(base);(a.out/'arrakis_basin.bsp').write_bytes(result)
# Exact bytes outside the selected embedded texture. Every other lump,
# all other miptex blocks, texinfo, faces, lightmaps, entity and hull bytes.
assert result[:of+pos+40]==base[:of+pos+40] and result[of+end:]==base[of+end:];assert all(result[o:o+l]==base[o:o+l] for j,(o,l) in enumerate(lumps) if j!=2)
info=list(struct.iter_unpack('<8f2i',base[lumps[6][0]:sum(lumps[6])]));plane=list(struct.iter_unpack('<4fi',base[lumps[1][0]:sum(lumps[1])]));faces=list(struct.iter_unpack('<Hhihh4Bi',base[lumps[7][0]:sum(lumps[7])]));assert [j for j,t in enumerate(info) if t[8]==7]==[17];floor=[f for f in faces if f[4]==17];assert len(floor)==155 and all(f[1]==0 and plane[f[0]][:4]==(0.,0.,1.,0.) for f in floor)
# Period edge discontinuity must be no greater than interior gradients at
# each mip resolution; native decoded index palette as actually stored.
def seams(im):
 q=im.astype(float);xx=np.abs(np.diff(q,axis=1));yy=np.abs(np.diff(q,axis=0));return dict(wrapXMean=float(np.mean(np.abs(q[:,0]-q[:,-1]))),wrapYMean=float(np.mean(np.abs(q[0]-q[-1]))),interiorX95=float(np.quantile(xx,.95)),interiorY95=float(np.quantile(yy,.95)))
seam=[];pa=np.frombuffer(pal,np.uint8).reshape(256,3)
for n,t in zip((512,256,128,64),lev):
 d=pa[np.frombuffer(t,np.uint8).reshape(n,n)];r=seams(d);assert r['wrapXMean']<r['interiorX95'] and r['wrapYMean']<r['interiorY95'];seam.append(dict(size=n,**r))
hd=seams(rgb);assert hd['wrapXMean']<hd['interiorX95'] and hd['wrapYMean']<hd['interiorY95']
proof=dict(status='native-floor-material-only-exact-pass',oldBspSha256=sha(base),newBspSha256=sha(result),nativeBspBytes=len(result),lumpByteEquality={str(j):result[o:o+l]==base[o:o+l] for j,(o,l) in enumerate(lumps)},textureIndex=7,texinfoIndex=17,upwardZ0FloorFaces=len(floor),allOtherTextureBytesExact=True,textureHeaderExact=True,allFaceBytesExact=True,allLightmapBytesExact=True,allGeometryCollisionBytesExact=True,hdAlbedoSha256=file_sha(a.out/'AR_FLOOR.tga'),hdNormalSha256=file_sha(a.out/'AR_FLOOR_normal.tga'),hdMaterialBytes=(a.out/'AR_FLOOR.tga').stat().st_size,materialMean=np.mean(rgb,axis=(0,1)).tolist(),materialStd=np.std(rgb,axis=(0,1)).tolist(),nativeMipSeamChecks=seam,hdSeamCheck=hd,sourcePhotos=proven,scope='Only embedded AR_FLOOR mip data and palette; original native physical BSP geometric/light/entity/texinfo bytes unchanged. No overlay models. HD material mount candidate later. Actual art pending.');(a.out/'floor-material.proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
