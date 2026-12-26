"""Original industrial finish samples and signage, no external art copied."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,json,hashlib
r=Path(__file__).resolve().parent;o=r/'kit';o.mkdir(exist_ok=True);N=256;rng=np.random.default_rng(22771);Y,X=np.mgrid[0:N,0:N];H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def noise(k):return np.array(Image.fromarray(np.uint8(rng.uniform(0,255,(k,k)))).resize((N,N),Image.Resampling.BICUBIC)).astype(float)/255-.5
broad=noise(8);fine=noise(48);grain=rng.normal(0,1,(N,N));rows=[]
mat=[('castIron',(59,67,65),32,.73),('oxidizedBrass',(119,94,55),40,.61),('blueEnamel',(45,68,67),26,.58),('redOxide',(84,52,43),30,.72),('porcelain',(109,113,92),25,.69),('lamp',(162,199,163),13,.46),('signAtlas',(35,42,39),12,.75),('blackRubber',(27,32,30),17,.85),('dialFace',(146,147,115),13,.64)]
for name,base,amt,rough in mat:
 height=(broad*.72+fine*.28);f=(broad*.72+fine*.28)*amt+grain*2.5
 if name!='lamp':
  # Directional casting marks and localized scratches (not giant uniform tile noise).
  for i in range(85):
   x,y=rng.integers(0,N,2);length=int(rng.integers(4,25));f[y,min(N-1,x):min(N,x+length)] += rng.uniform(-9,12)
  edge=np.minimum(np.minimum(X,N-1-X),np.minimum(Y,N-1-Y));f += np.maximum(0,3-edge)*1.1
  if name in ('blueEnamel','redOxide'):f+=(np.maximum(0,broad-.19)*60)
 arr=np.stack([np.clip(c+f,0,255) for c in base],2).astype(np.uint8);img=Image.fromarray(arr)
 if name=='signAtlas':
  d=ImageDraw.Draw(img);font='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';bold=ImageFont.truetype(font,15);small=ImageFont.truetype(font,10)
  labels=[('01','ПРИТОК','ВОЗДУХ · VII'),('02','РЕГУЛЯТОР','ДАВЛЕНИЕ · VII'),('03','СЕКЦИЯ','НЕ ОТКРЫВАТЬ'),('04','РАСПРЕДЕЛИТЕЛЬ','ЛИНИЯ · VII')]
  for i,(num,title,sub) in enumerate(labels):
   y=i*64;d.rounded_rectangle((3,y+3,252,y+60),radius=5,fill=(37,45,39),outline=(150,119,65),width=2);d.rectangle((8,y+8,38,y+55),fill=(99,72,38));d.text((12,y+21),num,font=bold,fill=(224,208,157));d.text((48,y+10),title,font=bold,fill=(209,192,146));d.text((48,y+34),sub,font=small,fill=(163,163,124));d.line((48,y+49,241,y+49),fill=(91,102,74),width=1)
  height*=.1
 if name=='dialFace':
  import math
  d=ImageDraw.Draw(img);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',19);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',12);d.ellipse((4,4,252,252),outline=(45,49,41),width=7)
  for j in range(31):
   ang=math.radians(135+270*j/30);r0=93 if j%5==0 else 101;p0=(128+int(r0*math.cos(ang)),128+int(r0*math.sin(ang)));p1=(128+int(113*math.cos(ang)),128+int(113*math.sin(ang)));d.line((*p0,*p1),fill=(40,44,37),width=3 if j%5==0 else 1)
   if j%5==0:d.text((128+int(77*math.cos(ang))-8,128+int(77*math.sin(ang))-7),str(j//5),font=small,fill=(40,44,37))
  d.text((108,151),'VII',font=font,fill=(60,61,47));d.text((110,175),'БАР',font=small,fill=(60,61,47));d.line((128,128,184,77),fill=(109,40,31),width=5);d.ellipse((119,119,137,137),fill=(50,52,44));height*=.08
 path=o/(name+'.png');img.save(path);dx=np.gradient(height,axis=1)*.95;dy=np.gradient(height,axis=0)*.95;normal=np.stack([-dx,-dy,np.ones_like(dx)],2);normal/=np.linalg.norm(normal,axis=2,keepdims=True);npth=o/(name+'_normal.png');Image.fromarray(np.uint8(np.clip((normal*.5+.5)*255,0,255))).save(npth);rp=o/(name+'_rough.png');Image.fromarray(np.uint8(np.clip((rough+fine*.06)*255,0,255))).save(rp);rows.append(dict(id=name,albedo=H(path),normal=H(npth),rough=H(rp),original=True))
(o/'signal-material.proof.json').write_text(json.dumps(dict(status='original-authored-nine-signal-finish-families',materials=rows,notes='All graphics original procedural/PIL; font system DejaVu; no external franchise material/audio.'),indent=2)+'\n')
