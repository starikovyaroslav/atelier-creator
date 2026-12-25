from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np,hashlib,json
P=Path('.').resolve();S=P.parent/'arrakis-r4/roles/sources/Fire_Female_02';O=P/'worker-native';O.mkdir(exist_ok=True);proof=[]
for src in sorted(S.glob('*_color.tga')):
 name=src.stem.removesuffix('_color');img=Image.open(src);old=np.array(img.convert('RGB'));a=old.copy();z=a.astype(float);r,g,b=z.transpose(2,0,1);lum=.23*r+.60*g+.17*b;h,w=lum.shape;y,x=np.mgrid[:h,:w];mask=np.zeros((h,w),bool)
 if name in ['m133_body','m133_helmet']:
  # Replace high-visibility modern yellow with weathered layered desert canvas.
  yellow=(r>1.22*b)&(g>1.12*b)&(r>55)&(g>45)&(r>.8*g)&(r<1.6*g)
  cloth=.78*lum+.22*np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=2))).astype(float)
  dust=3*np.sin(y*.018)*np.sin(x*.027)+1.2*np.sin((x+y)*2*np.pi/17)
  scale=[.67,.51,.34] if name=='m133_body' else [.81,.63,.40]
  for i,t in enumerate(scale):a[:,:,i][yellow]=np.clip(cloth*t+8+dust,0,255).astype(np.uint8)[yellow]
  # Neutralize source red firefighter patches without introducing a fictional franchise logo.
  red=(r>1.7*g)&(r>1.45*b)&(r>60)
  for i,t in enumerate([.66,.52,.33]):a[:,:,i][red]=np.clip(lum*t+5,0,255).astype(np.uint8)[red]
  mask|=yellow|red
  # Muted light reflective seal bands, not the untouched face or glove texture.
  if name=='m133_body':
   silver=(lum>145)&((z.max(2)-z.min(2))<35)&(y<h*.91)
   for i,t in enumerate([.72,.64,.50]):a[:,:,i][silver]=np.clip(lum*t,0,255).astype(np.uint8)[silver]
   mask|=silver
 elif name=='m133_mask':
  # Preserve detailed original respirator, age neutral dark rubber/metal lightly.
  mask=(lum>30)&(lum<180)&((z.max(2)-z.min(2))<36)
  for i,t in enumerate([1.00,.92,.78]):a[:,:,i][mask]=np.clip(lum*t,0,255).astype(np.uint8)[mask]
 elif name=='m133_opacity':
  # Original blended/translucent lens is not represented by one-bit GoldSrc.
  # Use an independently authored opaque smoked protective visor; preserve shape/UVs.
  alpha=np.array(img.getchannel('A'));mask=np.ones((h,w),bool)
  for i,t in enumerate([.44,.40,.32]):a[:,:,i]=np.clip(lum*t+8,0,255).astype(np.uint8)
 else: pass
 assert np.array_equal(a[~mask],old[~mask])
 out=O/(name+'-authored.png');Image.fromarray(a).save(out);proof.append(dict(material=name,changedPixels=int(np.any(a!=old,axis=2).sum()),outsideMaskExact=True,sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),authoredSHA256=hashlib.sha256(out.read_bytes()).hexdigest(),nativeOpaqueLens=name=='m133_opacity'))
(O/'garment-proof.json').write_text(json.dumps(proof,indent=2))
