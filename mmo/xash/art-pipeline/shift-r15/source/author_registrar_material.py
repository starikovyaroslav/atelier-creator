"""Original VII institutional wardrobe over licensed source atlas.
No skin/face alteration, preserve actual cloth seams and folds, alpha hair exact.
"""
import json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
p=Path('source');o=Path('clerk-native');o.mkdir(exist_ok=True)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
im=Image.open(p/'m005_body_color.tga').convert('RGB');a=np.array(im);z=a.astype(float);h,w=a.shape[:2];y,x=np.mgrid[:h,:w];r,g,b=z.transpose(2,0,1);lum=.25*r+.55*g+.20*b;chroma=z.max(2)-z.min(2)
# Atlas observed: hands/shoes and red tie tails at y>.825. Protect entire
# lower atlas from coat/collar transform except the isolated red necktie island.
body=y<h*.825
coat=body & (lum>5)&(lum<85)&(chroma<20)&(r<g+16)&(r<b+20)
shirt=body & (lum>110)&(chroma<26)
tie=(y>h*.846)&(x>w*.36)&(x<w*.64)&(r>g*1.45)&(r>b*1.4)&(r>55)
out=a.copy();weave=1.3*np.sin((x+y)*2*np.pi/11)+.8*np.sin((x-y)*2*np.pi/19)
# Dark muted slate with warm aged wool highlights, retain natural folds.
base=lum*1.48+11
for i,t in enumerate([.94,1.02,1.08]):
 q=np.clip(base*t+weave,0,255);out[:,:,i][coat]=q[coat].astype(np.uint8)
# Neutral canvas collar/cuffs and dark oxblood neck cloth, not white modern shirt.
for i,t in enumerate([.78,.68,.53]):
 q=np.clip(lum*t+weave*.5,0,255);out[:,:,i][shirt]=q[shirt].astype(np.uint8)
for i,t in enumerate([.68,.43,.40]):
 q=np.clip(lum*t+4+weave*.3,0,255);out[:,:,i][tie]=q[tie].astype(np.uint8)
changed=coat|shirt|tie;assert np.array_equal(out[~changed],a[~changed]);assert np.array_equal(out[(y>=h*.825)&~tie],a[(y>=h*.825)&~tie])
Image.fromarray(out).save(o/'m005_body-authored.png')
# The original face and hair alpha are unchanged at full source resolution.
for n in ('head','opacity'):Image.open(p/f'm005_{n}_color.tga').save(o/f'm005_{n}-original.png')
# Original small embossed institutional tally badge material, 1 diffuse map;
# Blender will author all physical geometry and UV.
yy,xx=np.mgrid[:128,:128];patina=np.sin(xx*.19+yy*.11)*3+np.sin(yy*.13-xx*.18)*4;plate=np.uint8(np.clip(np.array([144,108,64])+patina[...,None],0,255));Image.fromarray(plate).save(o/'registrar_brass.png')
proof=dict(status='source-derived-original-wardrobe',bodySourceSHA=sha(p/'m005_body_color.tga'),bodySHA=sha(o/'m005_body-authored.png'),headSHA=sha(o/'m005_head-original.png'),opacitySHA=sha(o/'m005_opacity-original.png'),offMaskPixelExact=True,originalHandsShoesPixelExact=True,pixelsEdited=int(changed.sum()),cloth=int(coat.sum()),canvas=int(shirt.sum()),tie=int(tie.sum()),alphaHairPreserved=True)
(o/'garment-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
