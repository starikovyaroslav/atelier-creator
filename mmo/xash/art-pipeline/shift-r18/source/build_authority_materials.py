"""Original high-detail cast steel/stone/bronze material variations. All
input microstructure from exact previously approved V58 material textures.
No source franchise assets, no painted perspective or baked fake shadows."""
from pathlib import Path
import numpy as np,struct,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter
R=Path('hive-r18');O=R/'materials';O.mkdir(exist_ok=True);B=Path('hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/materials');H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=512;Y,X=np.mgrid[0:S,0:S];u=X/4;v=Y/4;T=2*np.pi;sin=lambda q:np.sin(T*q);cos=lambda q:np.cos(T*q)
def ring(x,c,p):return np.abs((x-c+p/2)%p-p/2)
def groove(x,c,p,w):return np.exp(-(ring(x,c,p)/w)**2)
def source(name):
 f=B/(name+'.tga');a=np.array(Image.open(f).convert('RGB').resize((S,S),Image.Resampling.LANCZOS),float);lum=a@np.array([.2126,.7152,.0722]);micro=np.clip((lum-np.median(lum))/max(10,np.quantile(lum,.9)-np.quantile(lum,.1)),-1.5,1.5)
 # Separate actual source microtexture from broad luminance so the new
 # deliberate graphite/stone/bronze tone does not erase real grain.
 fine=lum-gaussian_filter(lum,2,mode='wrap');fine=np.clip(fine/max(4,np.quantile(abs(fine),.9)),-2,2)
 return a,micro,fine,H(f)
def write(name,sourceName,base,kind):
 old,micro,fine,pin=source(sourceName); shade=micro*11+fine*3
 stains=(sin(u/128*3+.2*sin(v/128))+cos(v/128*2+.15*sin(u/128)))*2.2
 h=.0012*micro+.0003*fine
 if kind=='mason':
  # Large dressed block planes: thin staggered joint, subtle edge erosion
  # and nonuniform damp streaks. No repeated fake window/ornament.
  row=np.floor(v/42.6667);seamV=groove(v,0,128/3,.6);uu=u+(row%2)*32;seamU=groove(uu,0,64,.36)
  joint=np.maximum(seamV,seamU);edge=np.maximum(groove(v,1.2,128/3,.5),groove(uu,1.2,64,.4))
  seep=sin(u/128*11+.2*sin(v/128*2))**8*(.5+.5*sin(v/128+.18))
  shade+=stains*1.1-joint*15+edge*6-seep*6;h+=-.0038*joint+.0012*edge
 elif kind=='vault':
  seam=np.maximum(groove(u,0,64,.8),groove(v,0,64,.65));lip=np.maximum(groove(u,2.2,64,.55),groove(v,1.9,64,.55));rib=groove(u,32,64,1.7)
  shade+=stains-seam*15+lip*9+rib*4;h+=-.0035*seam+.002*lip+.0013*rib
 elif kind in ['steel','iron','rib']:
  span=64 if kind=='steel' else 32 if kind=='iron' else 16
  seam=groove(u,0,span,.45);lip=groove(u,1.35,span,.4);edge=groove(v,0,64,.7)
  riv=np.exp(-((ring(u,span-3,span)/.85)**2+(ring(v,5,32)/.85)**2));scratch=np.maximum(0,cos(u*.43+.014*sin(v*.05)))**20*np.maximum(0,sin(v*.032+.11))
  # Restrained edge highlights and occasional rubbed scratches.
  shade+=stains-seam*13+lip*8-edge*7+riv*17+scratch*3
  h+=-.0025*seam+.0018*lip-.002*edge+.002*riv
  if kind=='rib':
   rolled=groove(u,6,16,1.3);shade+=rolled*7;h+=.0016*rolled
 elif kind=='brass':
  # Oxidized construction bronze, reduced yellow wall dominance; subtle
  # cast bevel bands, fine scored wear, no gold coating across the beam.
  bands=groove(v,2,32,.75)+groove(v,30,32,.6);edge=groove(u,0,64,.7)
  shade+=stains*1.5+bands*7-edge*8;h+=.0014*bands-.002*edge
 elif kind=='grate':
  # Retain the real old grating pattern with worn directional ribs and
  # nonuniform grime, maintain clear existing route/inlay.
  slits=groove(u,0,8,.52);lip=groove(u,1.1,8,.43);scuff=np.maximum(0,cos(v*.19+.02*sin(u*.17)))**14
  shade+=micro*8+stains-slits*11+lip*10+scuff*3;h+=-.0026*slits+.002*lip
 elif kind=='floor':
  joints=np.maximum(groove(u,0,64,.5),groove(v,0,64,.5));rub=(.5+.5*sin(u/128*2+.11*sin(v/128)))**3
  shade+=stains-joints*14+rub*4;h+=-.003*joints
 rgb=np.uint8(np.clip(np.array(base)[None,None,:]+shade[...,None]+(.4*stains)[...,None]*np.array([.6,.15,-.5]),0,255))
 # Native UV unchanged: 4 HD texels/engine unit. Gentle physical height
 # variation, independently normalized normals.
 gx=(np.roll(h,-1,1)-np.roll(h,1,1))*72;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*72;n=np.stack([-gx,-gy,np.ones_like(gx)],axis=2);n/=np.linalg.norm(n,axis=2,keepdims=True);normal=np.uint8(np.clip((n*.5+.5)*255,0,255));im=Image.fromarray(rgb);im.save(O/(name+'.tga'));Image.fromarray(normal).save(O/(name+'_normal.tga'))
 levels=[im.resize((128//(2**i),128//(2**i)),Image.Resampling.LANCZOS) for i in range(4)];palette=levels[0].quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=bytes(palette.getpalette()[:768]).ljust(768,b'\0');pix=[im.quantize(palette=palette,dither=Image.Dither.NONE).tobytes() for im in levels];offs=[];pos=40
 for q in pix:offs.append(pos);pos+=len(q)
 (O/(name+'.miptex')).write_bytes(struct.pack('<16s6I',name.encode(),128,128,*offs)+b''.join(pix)+struct.pack('<H',256)+pal+b'\0\0')
 return dict(name=name,source=sourceName,sourceSha256=pin,kind=kind,median=np.median(rgb,axis=(0,1)).tolist(),normalMinZ=float(n[:,:,2].min()),nativeSize=[128,128],hdSize=[S,S],hashes={s:H(O/(name+s)) for s in ['.tga','_normal.tga','.miptex']})
rows=[write(*x) for x in [
 ('R18_MASON','AT_STONE',[48,52,54],'mason'),('R18_VAULT','AT_STEEL',[43,49,53],'vault'),('R18_GRATE','AT_GRATE',[49,53,54],'grate'),('R18_FLOOR','AT_FLOOR',[49,51,50],'floor'),('R18_STEEL','AT_STEEL',[48,54,57],'steel'),('R18_IRON','AT_IRON',[43,46,48],'iron'),('R18_RIB','AT_RIB',[48,53,55],'rib'),('R18_BRASS','AT_BRASS',[67,58,43],'brass')]]
(O/'authority-materials.proof.json').write_text(json.dumps({'status':'original-authority-materials-derived-existing-licensed-V58-microtexture','materials':rows},indent=2)+'\n')
print([(x['name'],x['median'],x['normalMinZ']) for x in rows])
