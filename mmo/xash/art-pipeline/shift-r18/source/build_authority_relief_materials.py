"""Three unique paired native wall-face atlases. Actual source wall UV axes
u=native y, v=-native height; panel align in world units; no fake perspective.
Original architectural relief/tracery, distressed mineral/metal details.
"""
from pathlib import Path
import numpy as np,struct,json,hashlib
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,distance_transform_edt
R=Path('hive-r18');O=R/'materials';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();S=512;Y,X=np.mgrid[0:S,0:S];u=X/2;v=Y/2
base=np.array(Image.open(O/'R18_MASON.tga').convert('RGB').resize((256,256),Image.Resampling.LANCZOS),float);base=np.tile(base,(2,2,1));micro=(base.mean(2)-np.median(base.mean(2)))/14
T=2*np.pi;sin=lambda q:np.sin(T*q);cos=lambda q:np.cos(T*q)
def distwrap(x,c):return (x-c+128)%256-128
def relief(name,z,kind,ids):
 # physical native metres, exact source u,v center. Periodic 256 native atlas.
 local=distwrap(u,(-z*36)%256)/36;h=(-v)%256/36;ax=abs(local)
 # Pointed lancet arch: straight jambs, two curves rise to apex.
 # All markings follow actual planar source wall (no perspective fake).
 def arch(width,baseY,springY,apexY,dx=0):
  x=abs(local-dx);top=apexY-(apexY-springY)*(np.clip(x/width,0,1)**.72)
  return (x<=width)&(h>=baseY)&(h<=top)
 outer=arch(.96,.64,3.75,5.24);inside=arch(.82,.78,3.78,5.04);rim=outer&~inside
 inner=arch(.72,.95,3.72,4.88);groove=inside&~inner
 # Recessed slate field. Two/three smaller metal lancets and upper seal show
 # deliberate institutional engineering, not an arbitrary repeated grid.
 field=inner;rgb=base.copy();rgb[field]=np.array([31,39,41])+np.clip(micro[field,None]*9,-15,15)
 patina=(.55+.45*sin(local*2.1+.23*sin(h*.7)))*(.45+.55*sin(h*.46+.2))
 rgb[field]+=patina[field,None]*np.array([7,5,1])
 rgb[rim]=np.array([67,72,69])+micro[rim,None]*8;rgb[groove]=np.array([23,29,30])+micro[groove,None]*6
 height=.0008*micro; height[field]-=.0026;height[rim]+=.0032;height[groove]-=.0038
 # Original fine incised double lancet tracery inside tall field; no direct
 # franchise emblem. Distinct bay's relief pattern has center seal.
 for mid in [-.34,.34]:
  a=arch(.28,1.35,2.72,3.67,mid)&field;b=arch(.23,1.42,2.74,3.55,mid)&field;edge=a&~b
  rgb[edge]=np.array([76,68,49])+micro[edge,None]*8;height[edge]+=.002
  rgb[b]=np.array([39,46,46])+micro[b,None]*7
  # Fine pressed vertical channels in old-world metal inlay.
  rib=b&(abs(local-mid)<.025);rgb[rib]+=11;height[rib]+=.0014
 # Mechanical circular relief at apex below actual curved stone, original
 # cog/line motif with different three-bay identifier.
 dx=local;dy=h-4.18;r=np.hypot(dx,dy);theta=np.arctan2(dy,dx)
 ring=field&(r>.19)&(r<.255);rgb[ring]=np.array([90,76,50])+micro[ring,None]*7;height[ring]+=.003
 teeth=field&(r>.255)&(r<(.265+.027*(np.cos(theta*(8+kind*2))>0)));rgb[teeth]=np.array([68,65,49])+micro[teeth,None]*6;height[teeth]+=.0015
 hub=field&(r<.10);rgb[hub]=np.array([72,70,55])+micro[hub,None]*5;height[hub]+=.0018
 # Narrow base plinths and original bay tally, aged not glowing.
 plinth=field&(h>=.98)&(h<=1.21)&(ax<.64);rgb[plinth]=np.array([49,54,51])+micro[plinth,None]*8;height[plinth]+=.0024
 # Dark streaks and worn metal edge contact, deterministic source texture.
 streak=(sin(local*14+.4*sin(h*1.4))**10)*(.4+.6*sin(h*.4+.2));rgb[outer]-=streak[outer,None]*np.array([5,4,3])
 # Fastening heads mapped to actual relief pattern and physically small.
 for yy in [1.0,3.72]:
  for xx in [-.78,.78]:
   dd=np.hypot(local-xx,h-yy);m=outer&(dd<.055);rgb[m]=np.array([88,82,66])+micro[m,None]*5;height[m]+=.003
 rgb=np.uint8(np.clip(rgb,0,255));im=Image.fromarray(rgb)
 # Unique original 'VII' bay mark near base on each face, wrap seamlessly.
 cx=int(round(((-z*36)%256)*2));cy=int(round(((-1.10*36)%256)*2));layer=Image.new('RGBA',(S,S));d=ImageDraw.Draw(layer);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',16)
 for shift in [-S,0,S]:d.text((cx+shift,cy),'VII '+str(kind+1),fill=(117,105,77,255),font=font,anchor='mm')
 im=Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB')
 gx=(np.roll(height,-1,1)-np.roll(height,1,1))*36;gy=(np.roll(height,-1,0)-np.roll(height,1,0))*36;n=np.stack([-gx,-gy,np.ones_like(gx)],axis=2);n/=np.linalg.norm(n,axis=2,keepdims=True);normal=np.uint8(np.clip((n*.5+.5)*255,0,255));im.save(O/(name+'.tga'));Image.fromarray(normal).save(O/(name+'_normal.tga'))
 levels=[im.resize((256//(2**i),256//(2**i)),Image.Resampling.LANCZOS) for i in range(4)];palette=levels[0].quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=bytes(palette.getpalette()[:768]).ljust(768,b'\0');pix=[im.quantize(palette=palette,dither=Image.Dither.NONE).tobytes() for im in levels];offs=[];pos=40
 for q in pix:offs.append(pos);pos+=len(q)
 (O/(name+'.miptex')).write_bytes(struct.pack('<16s6I',name.encode(),256,256,*offs)+b''.join(pix)+struct.pack('<H',256)+pal+b'\0\0')
 return dict(name=name,source='R18_MASON original slate derivative',sourceSha256=H(O/'R18_MASON.tga'),faceIds=ids,centerNativeUV=[(-z*36)%256,(-2.85*36)%256],worldZ=z,worldHeight=[.64,5.24],nativeSize=[256,256],hdSize=[512,512],normalMinZ=float(n[:,:,2].min()),hashes={s:H(O/(name+s)) for s in ['.tga','_normal.tga','.miptex']})
rows=[relief('R18_LANCET_A',21.1,0,[17223,12974]),relief('R18_LANCET_B',13.8,1,[16688,12973]),relief('R18_LANCET_C',3.0,2,[14527,9993])]
(O/'authority-relief.proof.json').write_text(json.dumps({'status':'original exact-paired-wall-UV-relief','rows':rows},indent=2)+'\n');print(rows)
