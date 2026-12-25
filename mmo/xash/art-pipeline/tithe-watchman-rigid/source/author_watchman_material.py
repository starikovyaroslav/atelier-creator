from PIL import Image,ImageFilter,ImageDraw
from pathlib import Path
import numpy as np,hashlib,json,struct
P=Path('.'); S=P/'sources/Fire_Male_03';O=P/'watchman-native';O.mkdir(exist_ok=True)
proof=[]
# Derive actual original UV protection for gloves and shoes from source skin weights.
d=(P/'source-import/worker-source.glb').read_bytes();l=struct.unpack_from('<I',d,12)[0];g0=json.loads(d[20:20+l]);buf=d[28+l:];bones=[g0['nodes'][n]['name'] for n in g0['skins'][0]['joints']]
def acc(i):
 a=g0['accessors'][i];v=g0['bufferViews'][a['bufferView']];ct={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 return np.frombuffer(buf,dtype=ct,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
p=g0['meshes'][0]['primitives'][0];k=p['attributes'];uv=acc(k['TEXCOORD_0']);js=acc(k['JOINTS_0']);weight=acc(k['WEIGHTS_0']);tris=acc(p['indices']).reshape(-1,3)
for name in ['m134_body','m134_head','m134_helmet']:
 source=S/(name+'_color.tga');orig=np.array(Image.open(source).convert('RGB'));a=orig.copy();z=a.astype(float);r,gg,b=z.transpose(2,0,1);lum=.25*r+.55*gg+.20*b;h,w=lum.shape;y,x=np.mgrid[:h,:w];scope={}
 if name=='m134_body':
  tan=(r>gg*1.04)&(gg>b*1.06)&(r-b>12)&(lum>25)
  stripe=(gg>r*.82)&(gg>b*1.4)&(r>b*1.20)&(lum>80)
  cloth=tan&~stripe; weave=1.6*np.sin((x+y)*2*np.pi/13)+.8*np.sin((x-y)*2*np.pi/21)
  soft=np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=3))).astype(float)
  base=.8*lum+.2*soft
  for i,t in enumerate([.70,.79,.80]):a[:,:,i][cloth]=np.clip(base*t+9+weave,0,255).astype(np.uint8)[cloth]
  for i,t in enumerate([.79,.65,.34]):a[:,:,i][stripe]=np.clip(lum*t+4,0,255).astype(np.uint8)[stripe]
  # Atlas modern FIRE rear label and two shoulder patches. New generic service
  # marks are original graphics; no extant faction/logo reconstructed.
  art=Image.fromarray(a);dr=ImageDraw.Draw(art);badge=Image.new('RGB',(232,100),(52,56,52));bd=ImageDraw.Draw(badge);bd.rounded_rectangle((2,2,229,97),radius=6,outline=(131,108,62),width=5)
  for xx in [76,106,136]:bd.line((xx,25,xx+9,75),fill=(191,162,94),width=8)
  bd.line((55,76,164,76),fill=(143,119,67),width=4);badge=badge.rotate(180);art.paste(badge,(906,486));dr=ImageDraw.Draw(art)
  for cx in [282,1758]:
   cy=1252;poly=[(cx-42,cy-43),(cx+42,cy-43),(cx+34,cy+29),(cx,cy+57),(cx-34,cy+29)]
   dr.polygon(poly,fill=(61,43,41),outline=(139,114,65),width=5);dr.line((cx-12,cy-18,cx-3,cy+16,cx+13,cy-18),fill=(191,162,94),width=5)
  a=np.array(art);guard=Image.new('L',(w,h));gd=ImageDraw.Draw(guard)
  for ids in [[i for i,n in enumerate(bones) if 'Hand' in n or 'Finger' in n],[i for i,n in enumerate(bones) if 'Foot' in n or 'Toe' in n]]:
   wt=(weight*np.isin(js,ids)).sum(1)
   for t in tris[wt[tris].mean(1)>.5]:gd.polygon([tuple(np.rint(q*[w-1,h-1]).astype(int)) for q in uv[t]],fill=255)
  protect=np.asarray(guard.filter(ImageFilter.MaxFilter(9)))>0;a[protect]=orig[protect];assert np.array_equal(a[protect],orig[protect])
  scope={'originalGloveShoeUvProtectedPixels':int(protect.sum()),'protectedChangedPixels':0,'modernFireBadgeReplaced':True,'modernShoulderPatchesReplaced':True}
 elif name=='m134_helmet':
  # Steel shell and darkened light hardware, preserve shadows, gas-mask edges
  # and neutral lens contours rather than altering geometry.
  mask=(lum>45)&((z.max(2)-z.min(2))<52);warm=(r>gg*.95)&(gg>b*1.08)&(lum>60)
  for i,t in enumerate([.45,.51,.51]):a[:,:,i][mask]=np.clip(lum*t+12,0,255).astype(np.uint8)[mask]
  for i,t in enumerate([.68,.56,.30]):a[:,:,i][warm]=np.clip(lum*t+6,0,255).astype(np.uint8)[warm]
  scope={'steelBronzeShell':True}
 else:assert np.array_equal(a,orig);scope={'headPixelExact':True}
 out=O/(name+'-authored.png');Image.fromarray(a).save(out);proof.append(dict(material=name,changedPixels=int(np.any(a!=orig,axis=2).sum()),sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),authoredSHA256=hashlib.sha256(out.read_bytes()).hexdigest(),**scope))
(O/'garment-proof.json').write_text(json.dumps(proof,indent=2))
