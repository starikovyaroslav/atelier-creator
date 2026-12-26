"""Original queue materials on exact source bench and alcove UV bounds.
Native UV scale remains one texture texel per engine world unit; old source
approved mineral/steel microtexture only, original steel ribs/sign geometry
encoded as material and normal detail (no collision or new ghost objects)."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,struct,hashlib,json
from scipy.ndimage import gaussian_filter
P=Path('.').resolve();O=P/'queue-materials';O.mkdir(exist_ok=True);B=P/'../hive-r16/hive-shift-v57-r16-registration-traffic-checked-dist/xash/shift/materials';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();out=[]
fonts='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def make(name,w,h,kind,src):
 W,H=w*4,h*4;Y,X=np.mgrid[0:H,0:W];u=X/4;v=Y/4;im=np.array(Image.open(B/(src+'.tga')).convert('RGB').resize((W,H))).astype(float);lum=im.mean(2);micro=(lum-np.median(lum))/max(8,np.quantile(lum,.9)-np.quantile(lum,.1));wave=2*np.sin(u*.32+v*.41)+1.5*np.sin(u*.77-v*.35);base=np.array([62,65,61],float);height=np.zeros_like(u);rgb=np.zeros((H,W,3))+base+((micro*9+wave)[...,None]);
 if kind=='seat':
  # Exact seat top x texture u36..58; dark non-slip ribbed stamped metal along seat width.
  edge=np.minimum(abs(u-36),abs(u-58));rib=np.exp(-((u%4-2)/.55)**2);rub=(1-np.clip(edge/3,0,1));rgb+=((rib*11+rub*9)[...,None]);height=.0008*micro+.0016*rib+.0012*rub
  # Wear near transverse front and rear corners, no cast shadows.
  fleck=np.maximum(0,np.sin(v*.455+u*.096))**12*3;rgb+=fleck[...,None]
 elif kind=='bench':
  # Exact front/ends z0..20 map v108..128. Pressed panel bevel and grouped rivets.
  vv=(v+20)%128;frame=np.exp(-((vv-1.7)/.45)**2)+np.exp(-((vv-18.3)/.45)**2);panel=np.exp(-((u%32-.85)/.48)**2);riv=np.zeros_like(u)
  for z0 in [2.8,17.2]:
   dd=np.minimum(abs(u%32-3),abs(u%32-29));riv+=np.exp(-((dd/.8)**2+((vv-z0)/.8)**2))
  rgb+=((frame*25-panel*18+riv*35)[...,None])*np.array([1.1,.99,.82]);height=.0008*micro+.0025*frame-.0018*panel+.002*riv
 elif kind=='queue':
  # Actual adjacent wall 15428 x−245, u4..44, v26..256; tall unique 256-unit atlas.
  rgb=np.zeros((H,W,3))+np.array([58,65,62])+((micro*12+wave*1.5)[...,None]);rib=np.exp(-((u%16-1.5)/.6)**2);horizontal=np.exp(-((v%64-1.0)/.8)**2);rgb+=((rib*18-horizontal*16)[...,None]);height=.0015*micro+.004*rib-.003*horizontal
  # Original purposeful quiet queue sign at source actual world height 1.55m,
  # one sign on this wall only; native texture height 256 means no repeating sign.
  panel=(u>=6)&(u<=42)&(v>=191)&(v<=211);rim=panel&((u<7)|(u>41)|(v<192)|(v>210));rgb[panel]=np.array([35,42,38])+micro[panel,None]*3;rgb[rim]=np.array([128,105,62])+micro[rim,None]*3;height[panel]+=.0015;height[rim]+=.002
 elif kind=='brass':
  rgb=np.zeros((H,W,3))+np.array([102,82,48])+((micro*15+wave)[...,None])*np.array([1,.9,.7]);height=.0012*micro
 rgb=np.uint8(np.clip(rgb,0,255));image=Image.fromarray(rgb)
 if kind=='queue':
  d=ImageDraw.Draw(image);f=ImageFont.truetype(fonts,18);f2=ImageFont.truetype(fonts,10);d.text((24*4,196*4),'ОЖИДАНИЕ',fill=(192,174,128),font=f,anchor='mm');d.text((24*4,205*4),'СЕКТОР VII',fill=(139,143,120),font=f2,anchor='mm');rgb=np.array(image)
 # Height derivatives at 4 texels per engine unit (1/36m), physically small.
 gx=(np.roll(height,-1,1)-np.roll(height,1,1))*72;gy=(np.roll(height,-1,0)-np.roll(height,1,0))*72;normal=np.stack([-gx,-gy,np.ones_like(gx)],axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True);nm=np.uint8(np.clip((normal*.5+.5)*255,0,255));image.save(O/(name+'.tga'));Image.fromarray(nm).save(O/(name+'_normal.tga'))
 levels=[image.resize((w//(2**i),h//(2**i)),Image.Resampling.LANCZOS) for i in range(4)];palette=levels[0].quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=bytes(palette.getpalette()[:768]).ljust(768,b'\0');pix=[im.quantize(palette=palette,dither=Image.Dither.NONE).tobytes() for im in levels];offs=[];pos=40
 for data in pix:offs.append(pos);pos+=len(data)
 native=struct.pack('<16s6I',name.encode(),w,h,*offs)+b''.join(pix)+struct.pack('<H',256)+pal+b'\0\0';(O/(name+'.miptex')).write_bytes(native);out.append(dict(name=name,source=src,sourceSHA=sha(B/(src+'.tga')),nativeSize=[w,h],HDsize=[W,H],sha={k:sha(O/(name+k)) for k in ['.tga','_normal.tga','.miptex']},normalMinZ=float(normal[:,:,2].min())))
make('R17_SEAT',128,128,'seat','AT_STEEL');make('R17_BENCH',128,128,'bench','AT_PAINT');make('R17_QUEUE',128,256,'queue','AT_STONE');make('R17_BRASS',128,128,'brass','AT_BRASS');(O/'queue-materials.proof.json').write_text(json.dumps(out,indent=2));print(out)
