from PIL import Image,ImageFilter
import numpy as np,hashlib,json
from pathlib import Path
P=Path('.').resolve(); S=P.parent/'arrakis-r4/roles/sources/Construction_Male_03';O=P/'worker-native';O.mkdir(exist_ok=True)
proof=[]
for name in ['m102_body','m102_head','m102_helmet','m102_tools']:
 source=S/(name+'_color.tga');orig=np.array(Image.open(source).convert('RGB'));a=orig.copy();z=a.astype(float);r,g,b=z.transpose(2,0,1);lum=.25*r+.55*g+.20*b;h,w=lum.shape;y,x=np.mgrid[:h,:w]
 if name=='m102_body':
  # Blue utilitarian cotton, not skin, shoe or neutral closures.
  mask=(b>g*1.14)&(g>r*1.1)&(b-r>18)&(y<h*.87)
  cloth=.81*lum+.19*np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=3))).astype(float)
  weave=1.5*np.sin((x+y)*2*np.pi/13)+.8*np.sin((x-y)*2*np.pi/21)
  dust=4*np.sin(y*.025)*np.sin(x*.019)+3*np.sin(x*.041+y*.027)
  for i,t in enumerate([1.51,1.30,.83]):a[:,:,i][mask]=np.clip(cloth*t+15+weave+dust,0,255).astype(np.uint8)[mask]
  # Tiny red pen/modern logo details muted to neutral clay, precisely exclude skin at bottom.
  red=(r>1.8*g)&(r>1.4*b)&(r>55)&(y<h*.76)
  for i,t in enumerate([.76,.62,.48]):a[:,:,i][red]=np.clip(lum*t,0,255).astype(np.uint8)[red]
  mask|=red
 elif name=='m102_helmet':
  # Sand-coloured matte mineral coating; keep straps and buckles neutral.
  mask=(lum>65)&((z.max(2)-z.min(2))<35)
  dust=4*np.sin(y*.013)*np.sin(x*.021)+2*np.sin(x*.09+y*.04)
  for i,t in enumerate([.69,.55,.36]):a[:,:,i][mask]=np.clip(lum*t+12+dust,0,255).astype(np.uint8)[mask]
 elif name=='m102_tools':
  # Muted instrument/tool plastic rather than bright modern primary colours.
  mask=(z.max(2)-z.min(2)>55)&(lum>35)&(x<w*.50)
  for i,t in enumerate([.86,.80,.62]):a[:,:,i][mask]=np.clip(z[:,:,i]*.10+lum*.90*t,0,255).astype(np.uint8)[mask]
  # Neutral tape-rule printed block: retain individual tool housing, author a blank panel with etched ticks.
  box=(x>=int(w*.05))&(x<int(w*.46))&(y>=int(h*.765))&(y<int(h*.88))
  # Only yellow housing pixels in this block; the dark print is covered inside the rectangle.
  old=a.copy();f=.04*np.sin(x*.055)+.02*np.sin(y*.09)
  for i,c in enumerate([111,91,60]):a[:,:,i][box]=np.clip(c*(1+f),0,255)[box].astype(np.uint8)
  ticks=box&((x%(max(3,w//35)))<2)&(y<int(h*.79));a[ticks]=[68,54,39]
  mask|=box
 else:mask=np.zeros((h,w),bool)
 assert np.array_equal(a[~mask],orig[~mask])
 out=O/(name+'-authored.png');Image.fromarray(a).save(out)
 proof.append(dict(material=name,changedPixels=int(np.any(a!=orig,axis=2).sum()),outsideMaskExact=True,sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),authoredSHA256=hashlib.sha256(out.read_bytes()).hexdigest()))
(O/'garment-proof.json').write_text(json.dumps(proof,indent=2))
