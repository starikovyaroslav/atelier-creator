#!/usr/bin/env python3
'''Arrakis R5: verified CC0 photographic micro-materials with original periodic macro authoring, deliberate native lighting, and original nonclip wall/overhead detail. No physical world, game state, role or worm edit.'''
import argparse,hashlib,json,math,subprocess,re
from pathlib import Path
from struct import pack
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from collections import Counter
from build_arrakis_r3 import point,box,entity,tri_prism,prism_xz,slanted_member,printed,details,original_world,material as old_material,label,skybox,ROOT,FONT,TAU

NATIVE={'AR_SAND':512,'AR_FLOOR':512,'AR_ROCK':512,'AR_PLASTER':512,'AR_COPPER':256,'AR_DARK':256,'AR_TRIM':256,'AR_FABRIC':256,'AR_GRATE':128,'AR_LAMP':128,'SKY':128,'AR_CERAMIC':256,'AR_FABRIC_O':256,'AR_SERVICE':256,'AR_CARVE':256,'AR_BOLT':128}

def sample(arr,u,v):
 h,w=arr.shape[:2];x=(u%1)*w;y=(v%1)*h;x0=np.floor(x).astype('int32')%w;y0=np.floor(y).astype('int32')%h;x1=(x0+1)%w;y1=(y0+1)%h;ax=x-np.floor(x);ay=y-np.floor(y)
 return (arr[y0,x0]*(1-ax)[...,None]+arr[y0,x1]*ax[...,None])*(1-ay)[...,None]+(arr[y1,x0]*(1-ax)[...,None]+arr[y1,x1]*ax[...,None])*ay[...,None]
def tex(src,asset,kind='diffuse'):
 return np.array(Image.open(src/(asset+'_'+kind+'.jpg')).convert('RGB')).astype('float32')/255

def periodic_fields(src,asset,u,v,freq,seed):
 # Integer tile frequencies and periodic phase distortion: edge continuity,
 # preserve natural source grain without a repeated straight wallpaper stripe.
 rng=np.random.default_rng(seed);a=rng.uniform(0,1,6);fx=u*freq+.16*np.sin(TAU*(2*v+u+a[0]))+.09*np.sin(TAU*(3*u-2*v+a[1]))+a[2];fy=v*freq+.17*np.sin(TAU*(2*u-v+a[3]))+.06*np.sin(TAU*(5*v+u+a[4]))+a[5]
 arr=tex(src,asset);c1=sample(arr,fx,fy);c2=sample(arr,-fy+.37,fx+.13);blend=(.5+.25*np.sin(TAU*(u+v+a[0]))+.18*np.sin(TAU*(3*v-2*u+a[1])))[...,None];c=c1*(1-blend)+c2*blend
 # Use source normals for ancillary texture and restrained directional micro-relief
 # baked into diffuse, NOT claim native PBR/normal mapping.
 normals=tex(src,asset,'nor_gl');n1=sample(normals,fx,fy)*2-1;n2=sample(normals,-fy+.37,fx+.13)*2-1;n2=n2[..., [1,0,2]]*np.array([1,-1,1]);n=(n1*(1-blend)+n2*blend);n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6)
 return c,n

def natural(src,name,size):
 y,x=np.mgrid[0:size,0:size];u=x/size;v=y/size
 # Material palette: cooler mineral terrace and walls rather than a single orange universe.
 if name=='AR_FLOOR':
  c,n=periodic_fields(src,'sand_01',u,v,10,9041);d,nd=periodic_fields(src,'dry_ground_01',u,v,3,7621);base=np.array([173,151,121]);mix=.22;macro=9*np.sin(TAU*(u+.55*np.sin(TAU*v)))+5*np.sin(TAU*(2*v-u))+3*np.cos(TAU*(3*u+v));detail_scale=35
 elif name=='AR_SAND':
  c,n=periodic_fields(src,'aerial_beach_01',u,v,4,383);d,nd=periodic_fields(src,'sand_01',u,v,11,931);base=np.array([190,155,113]);mix=.22;macro=8*np.sin(TAU*(u+2*v+.17*np.sin(TAU*2*u)))+5*np.sin(TAU*(3*v-u));detail_scale=31
 elif name=='AR_ROCK':
  c,n=periodic_fields(src,'worn_rock_natural_01',u,v,4,132);d,nd=periodic_fields(src,'dry_ground_01',u,v,7,526);base=np.array([155,126,97]);mix=.12;macro=9*np.sin(TAU*(2*v+.13*np.sin(TAU*3*u)))+6*np.cos(TAU*(u+v));detail_scale=40
 else:
  c,n=periodic_fields(src,'clay_plaster',u,v,4,852);d,nd=periodic_fields(src,'worn_rock_natural_01',u,v,8,177);base=np.array([179,157,126]);mix=.13;macro=5*np.sin(TAU*(u+v))+3*np.sin(TAU*(3*u-2*v));detail_scale=33
 # All variations derive from verified CC0 albedo, with independent macro grading.
 def lr(a):
  l=a@np.array([.2126,.7152,.0722]);p10,p90=np.quantile(l,[.1,.9]);z=(l-np.median(l))/max(.05,p90-p10);return np.clip(z,-1.7,1.7)
 m=lr(c)*(1-mix)+lr(d)*mix;n=n*(1-mix)+nd*mix;n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6)
 light=np.array([-.28,.34,.90]);light/=np.linalg.norm(light);micro=np.clip(n@light-.90,-.35,.20)*14
 # Tiny retained source chroma after grading. No modern track/footprint decals inserted.
 ch=c-(c@np.array([.2126,.7152,.0722]))[...,None];ch=ch-np.median(ch,axis=(0,1));rgb=np.clip(base+(m*detail_scale+macro+micro)[...,None]*np.array([1,.96,.90])+ch*12,0,255).astype('uint8')
 return Image.fromarray(rgb),Image.fromarray(np.uint8(np.clip((n*.5+.5)*255,0,255)))

def supplemental(name,size):
 y,x=np.mgrid[0:size,0:size];u=x/size*TAU;v=y/size*TAU;rng=np.random.default_rng(sum(ord(c) for c in name)*33);grain=rng.normal(0,1,(size,size));n=4*np.sin(3*u+2*v)+2*np.sin(5*u-7*v)+2*grain
 bases={'AR_CERAMIC':(130,113,87),'AR_FABRIC_O':(123,97,65),'AR_SERVICE':(69,81,76),'AR_CARVE':(143,118,92),'AR_BOLT':(86,78,61)};base=np.array(bases[name]);
 if name=='AR_CERAMIC':m=n+5*np.sin(14*v+.2*np.sin(3*u))-5*np.exp(-((np.sin(v*.5))/.06)**2)
 elif name=='AR_FABRIC_O':m=n+4*np.sin(70*u)+3*np.sin(64*v)+8*np.sin(v+2*u)
 elif name=='AR_SERVICE':m=n+10*np.sign(np.sin(8*v))*np.sign(np.sin(12*u))
 elif name=='AR_CARVE':m=n+8*np.sin(6*v)+3*np.sin(12*u+4*v)
 else:m=n+4*np.sin(27*u)+3*np.sin(11*v)
 rgb=np.clip(base+m[...,None]*np.array([1,.94,.88]),0,255).astype('uint8');h=m/55;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.35;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.35;norm=np.stack([-dx,-dy,np.ones_like(h)],2);norm/=np.linalg.norm(norm,axis=2,keepdims=True);return Image.fromarray(rgb),Image.fromarray(np.uint8((norm*.5+.5)*255))

def miptex(name,image):
 w,h=(256,128) if name.startswith('AR_SIGN') else (NATIVE[name],NATIVE[name]);im=image.resize((w,h),Image.Resampling.LANCZOS);pal=im.quantize(colors=256,dither=Image.Dither.NONE);p=bytes(pal.getpalette()[:768]).ljust(768,b'\0');levels=[im.resize((w>>i,h>>i),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE).tobytes() for i in range(4)];o=[];n=40
 for l in levels:o.append(n);n+=len(l)
 raw=pack('<16s6I',name.encode(),w,h,*o)+b''.join(levels)+pack('<H',256)+p+b'\0\0';assert len(raw)<=348972,(name,len(raw));return raw

def extra_details():
 out=[];counts=Counter();descriptions=Counter()
 def B(x,z,y,m,scope):out.append(box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),m));counts[m]+=1;descriptions[scope]+=1
 def S(x0,y0,x1,y1,z,w,d,m,scope):out.append(slanted_member((x0,y0,z),(x1,y1,z),w,d,m));counts[m]+=1;descriptions[scope]+=1
 def P(x,z,y,name,scope):out.append(printed(x,z,y,name));counts[name]+=1;descriptions[scope]+=1
 def C(x,z,r,y0,y1,mat,scope,n=8):out.append(prism_xz([(x+r*math.cos(i*TAU/n),z+r*math.sin(i*TAU/n)) for i in range(n)],y0,y1,mat,.8));counts[mat]+=1;descriptions[scope]+=1
 # Water service bay: side-mounted ceramic reservoir/filter cylinders on existing original walls,
 # paired support collars, overhead feed line suspended from roof, no central path object.
 for x in (-19.02,-6.98):
  side=1 if x< -13 else -1;cx=x+side*.18
  for z in (24.2,25.25,26.30):
   C(cx,z,.24,1.74,3.54,'AR_CERAMIC','water ceramic cartridges')
   C(cx,z,.28,1.74,1.86,'AR_DARK','water ceramic collars');C(cx,z,.28,3.42,3.56,'AR_COPPER','water ceramic collars')
   C(cx,z,.082,3.55,4.36,'AR_TRIM','water roof pipes')
   B([min(x,cx)-.08,max(x,cx)+.08],[z-.10,z+.10],[2.0,2.14],'AR_BOLT','water wall anchor')
  B([min(x,cx)-.08,max(x,cx)+.08],[23.6,27.0],[3.88,4.02],'AR_SERVICE','water roof circuit')
  for z in (23.8,26.8):B([min(x,cx)-.11,max(x,cx)+.11],[z-.09,z+.09],[4.0,4.73],'AR_TRIM','water ceiling suspension')
 # Recessed label and small carved trim fixed to existing side supports, visible at chest height.
 for x in (-19.06,-6.94):
  B([x-.08,x+.08],[28.1,29.4],[2.0,2.8],'AR_CARVE','water station panel')
  for z in (28.2,29.25):B([x-.10,x+.10],[z-.045,z+.045],[2.03,2.77],'AR_COPPER','water panel edge')
 # Shade sanctuary: sagged textile strips actually suspended beneath old roof; keep min lower edge >3m.
 for za,zb in ((5.28,6.95),(7.48,9.12),(9.68,11.02)):
  z=(za+zb)/2;profile=[(-23.75,3.90),(-22.0,3.71),(-19.9,3.47),(-17.95,3.38),(-16.0,3.48),(-14.0,3.72),(-12.25,3.90)]
  for a,b in zip(profile,profile[1:]):S(*a,*b,z,.075,zb-za,'AR_FABRIC_O','shade textile sag')
  for x in (-23.75,-12.25):
   B([x-.085,x+.085],[za-.045,zb+.045],[3.85,4.09],'AR_TRIM','shade tie anchor')
   for z0 in (za+.12,zb-.12):C(x,z0,.085,3.78,4.14,'AR_COPPER','shade cord collar',6)
  for a,b in zip(profile,profile[1:]):S(*a,*b,za+.035,.10,.045,'AR_TRIM','shade hem seam');S(*a,*b,zb-.035,.10,.045,'AR_TRIM','shade hem seam')
 # Condenser: distinctive side-wall cooling fins mounted above operator path and physically attached.
 for x in (16.03,24.97):
  side=1 if x<20 else -1;cx=x+side*.16
  B([min(x,cx)-.06,max(x,cx)+.06],[-16.1,-13.1],[2.28,4.12],'AR_SERVICE','condenser fin backing')
  for z in np.linspace(-15.9,-13.3,9):
   B([min(x,cx)-.07,max(x,cx)+.21],[z-.052,z+.052],[2.41,3.94],'AR_COPPER','condenser cool fins')
  for y in (2.37,3.97):B([min(x,cx)-.05,max(x,cx)+.23],[-16.03,-13.17],[y,y+.08],'AR_TRIM','condenser fin frame')
  for z in (-15.7,-13.5):C(cx,z,.095,4.10,4.44,'AR_DARK','condenser upper hose')
 # Departure stone relief: locked into original pillar face; no changes to open gate center.
 for xa,xb in ((-39,-34),(-26,-21)):
  B([xa+.58,xb-.58],[-25.71,-25.63],[1.00,1.24],'AR_CARVE','departure carved stone band')
  for x in np.linspace(xa+.72,xb-.72,5):
   B([x-.069,x+.069],[-25.70,-25.57],[1.24,2.02],'AR_CERAMIC','departure carved glyph relief')
   S(x-.13,2.02,x+.13,2.28,-25.64,.10,.12,'AR_CARVE','departure carved chevrons')
  B([xa+.82,xb-.82],[-25.62,-25.56],[5.03,5.31],'AR_CARVE','departure carved header')
  for x in np.linspace(xa+1,xb-1,4):B([x-.06,x+.06],[-25.60,-25.50],[5.12,5.23],'AR_BOLT','departure visible stone fastener')
 return out,dict(counts),dict(descriptions)

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--tools',type=Path);a=p.parse_args();out=a.output;out.mkdir(parents=True,exist_ok=True);mats=out/'materials';mats.mkdir(exist_ok=True);sky=out/'sky';sky.mkdir(exist_ok=True);layout=json.loads((ROOT/'view/arrakis-layout.json').read_text());manifest=[];chunks=[];entries=[];pos=12
 provenance=json.loads((a.assets/'source-provenance.json').read_text());assert len(provenance['assets'])==5
 for q in provenance['assets']:
  for f in q['files']:assert hashlib.sha256((a.assets/f['file']).read_bytes()).hexdigest()==f['sha256']
 im={n:(natural(a.assets,n,1024) if n in ('AR_SAND','AR_FLOOR','AR_ROCK','AR_PLASTER') else supplemental(n,512) if n in ('AR_CERAMIC','AR_FABRIC_O','AR_SERVICE','AR_CARVE','AR_BOLT') else old_material(n,512 if n!='SKY' else 256)) for n in NATIVE}
 for key,title,sub,accent in [('AR_SIGN_WATER','ВОДНЫЙ ПУНКТ','РЕЗЕРВ / 01',(113,177,167)),('AR_SIGN_SHADE','УКРЫТИЕ','КАМЕНЬ / 02',(222,178,107)),('AR_SIGN_STATION','КОНДЕНСАТОР','РАСПРЕДЕЛЕНИЕ / 03',(113,177,167)),('AR_SIGN_EXIT','ВЫХОД','ТЕРРАСА / 04',(222,178,107))]:im[key]=label(title,sub,accent)
 for name,(diff,norm) in im.items():
  for suffix,image in [('',diff),('_normal',norm)]:
   q=mats/(name+suffix+'.tga');image.save(q);manifest.append({'file':q.name,'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size})
  tex=miptex(name,diff);chunks.append(tex);entries.append(pack('<iiiBBH16s',pos,len(tex),len(tex),67,0,0,name.encode()));pos+=len(tex)
 (out/'arrakis.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries));(mats/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');skybox(sky)
 old=original_world(layout);(out/'baseline-world.map').write_text('\n'.join(old)+'\n',encoding='ascii');world=list(old)
 floor=box(point(-45,46,-.05),point(45,-29,0),'AR_ROCK').replace('AR_ROCK 0 0 0 1 1','AR_ROCK 0 0 0 4 4');assert world.count(floor)==1;world[world.index(floor)]=floor.replace('AR_ROCK 0 0 0 4 4','AR_FLOOR 0 0 0 1.75 1.75')
 # Exact physical brushes unchanged, only texture coordinate scale. Native texel scale tied to actual 512 mip textures.
 world=[s.replace('AR_SAND 0 0 0 4 4','AR_SAND 0 0 0 1.65 1.65').replace('AR_ROCK 0 0 0 3 3','AR_ROCK 0 0 0 .70 .70').replace('AR_PLASTER 0 0 0 1 1','AR_PLASTER 0 0 0 .62 .62') for s in world]
 detail,counts=details();added,extra_counts,by_scope=extra_details();world.extend(['{','"classname" "func_detail"','"zhlt_detaillevel" "1"','"zhlt_noclip" "1"',*detail,*added,'}'])
 x,y,z=layout['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
 # Native VHLT light_environment explicitly supports separate _diffuse_light.
 # Warm directional sun, cool sky/ambient, contrast at shadowed service bays.
 world.append(entity('light_environment',origin='0 0 1000',angle=132,pitch=-25,_light='255 239 207 245',_diffuse_light='133 160 185 92'))
 for x,z,y,c,power in [(0,35,10,'223 213 193',130),(-13,25,3.9,'136 190 190',190),(13,21,5,'202 191 172',110),(-18,8,3.4,'118 160 192',180),(0,-7,7,'226 210 180',145),(18,-12,4.0,'129 188 193',205),(0,-45,18,'244 212 174',330),(-30,-25,6.5,'241 193 130',230)]:world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {power}'))
 for k,(x,z,y,tx,tz,ty,c,power) in enumerate([(-13,30.75,4.7,-13,26,1,'135 205 201',320),(-18,11.8,4.1,-18,8,1,'120 171 211',275),(20.5,-11.15,4.4,18,-12,.8,'130 198 201',350),(-30,-25.8,7.2,-30,-24,1.5,'247 196 132',300)]):
  tag='arrakis_r3_spot_'+str(k);world.append(entity('info_target',targetname=tag,origin=' '.join(map(str,point(tx,tz,ty)))));world.append(entity('light_spot',origin=' '.join(map(str,point(x,z,y))),target=tag,_light=f'{c} {power}',_cone=28,_cone2=50))
 (out/'arrakis_basin.map').write_text('\n'.join(world)+'\n',encoding='ascii');(out/'source-counts.json').write_text(json.dumps({'detailBrushes':len(detail)+len(added),'priorDetailBrushes':len(detail),'newDetailBrushes':len(added),'newDetailByMaterial':extra_counts,'newDetailByScope':by_scope,'exactOriginalWorldPhysicalBrushes':len([s for s in old if s.startswith('{\n')]),'lights':8,'spots':4,'nativeTextureDimensions':{**NATIVE,**{n:[256,128] for n in im if n.startswith('AR_SIGN')}},'sourceAssetsSHA256':hashlib.sha256((a.assets/'source-provenance.json').read_bytes()).hexdigest(),'scope':'original authoring + CC0 source materials, native lightmaps only; no native PBR claim'},indent=2)+'\n');print('ARRAKIS R5 SOURCE',len(detail),len(added),by_scope)
 if a.tools:
  for tool,args in [('hlcsg',['-wadinclude','arrakis.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
   with (out/(tool+'.out')).open('wb') as log:subprocess.run([str((a.tools/tool).resolve()),'-threads','2',*args,'arrakis_basin.map'],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':main()
