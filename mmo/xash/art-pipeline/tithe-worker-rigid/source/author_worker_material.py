from PIL import Image,ImageFilter
import numpy as np,hashlib,json
from pathlib import Path
P=Path('.'); S=P/'sources/Construction_Male_06';O=P/'worker-native';O.mkdir(exist_ok=True)
proof=[]
for name in ['m105_body','m105_head','m105_helmet','m105_tools']:
 source=S/(name+'_color.tga');orig=np.array(Image.open(source).convert('RGB'));a=orig.copy();z=a.astype(float);r,g,b=z.transpose(2,0,1);lum=.25*r+.55*g+.20*b;h,w=lum.shape;y,x=np.mgrid[:h,:w]
 if name=='m105_body':
  # Only cobalt garment; bare hands, shoes, black fittings remain byte exact.
  mask=(b>g*1.13)&(g>r*1.1)&(b-r>18)&(y<h*.88)
  cloth=.62*lum+.38*np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=3))).astype(float)
  weave=1.5*np.sin((x+y)*2*np.pi/13)+.8*np.sin((x-y)*2*np.pi/21)
  for i,t in enumerate([1.33,1.12,.73]):a[:,:,i][mask]=np.clip(cloth*t+8+weave,0,255).astype(np.uint8)[mask]
  assert np.array_equal(a[int(h*.88):],orig[int(h*.88):])
 elif name=='m105_helmet':
  # Warm worn safety shell, leave dark buckle/fittings neutral.
  mask=(lum>65)&((z.max(2)-z.min(2))<35)
  for i,t in enumerate([.76,.58,.34]):a[:,:,i][mask]=np.clip(lum*t+5,0,255).astype(np.uint8)[mask]
 elif name=='m105_tools':
  # Ordinary belt and pouches preserved; slight desaturation of bright tools.
  mask=(z.max(2)-z.min(2)>55)&(lum>35)
  a[mask]=np.clip(z*.70+lum[:,:,None]*.30,0,255).astype(np.uint8)[mask]
 else:mask=np.zeros((h,w),bool)
 assert np.array_equal(a[~mask],orig[~mask])
 out=O/(name+'-authored.png');Image.fromarray(a).save(out)
 proof.append(dict(material=name,changedPixels=int(np.any(a!=orig,axis=2).sum()),outsideMaskExact=True,sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),authoredSHA256=hashlib.sha256(out.read_bytes()).hexdigest()))
(O/'garment-proof.json').write_text(json.dumps(proof,indent=2))
