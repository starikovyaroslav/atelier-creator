"""Original VII green industrial work wear over pinned MIT physical cloth,
retain source folds and all unselected maps/face. No modern safety neon."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
p=Path('source');o=Path('clerk-native');o.mkdir(exist_ok=True);sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=np.array(Image.open(p/'f101_body_color.tga').convert('RGB'));z=a.astype(float);r,g,b=z.transpose(2,0,1);h,w=r.shape;y,x=np.mgrid[:h,:w];lum=.27*r+.55*g+.18*b;cloth=(b>r*1.25)&(b>g*1.2)&(b>25)&(y<h*.825);vest=(r>g*.80)&(g>b*1.42)&(r>b*1.6)&(r>60);reflect=(abs(r-g)<25)&(abs(g-b)<28)&(lum>110)&(x>w*.26)&(x<w*.74)&(y>h*.04)&(y<h*.72);out=a.copy();weave=(np.sin((x+y)*.48)+np.sin((x-y)*.57))*1.35
# Gray-blue heavy work shirt/trousers, muted institutional bottle-green vest.
for i,k in enumerate([.96,1.02,1.03]):q=np.clip((lum*.79+25)*k+weave,0,255);out[:,:,i][cloth]=q[cloth].astype('uint8')
for i,k in enumerate([.54,.70,.61]):q=np.clip((lum*.55+8)*k+weave,0,255);out[:,:,i][vest]=q[vest].astype('uint8')
for i,k in enumerate([.61,.58,.49]):q=np.clip((lum*.52+7)*k+weave,0,255);out[:,:,i][reflect]=q[reflect].astype('uint8')
# Existing source gloves and boots are original protected anatomy; no skin substitution.
mask=cloth|vest|reflect;assert np.array_equal(a[~mask],out[~mask]);Image.fromarray(out).save(o/'f101_body-authored.png');Image.open(p/'f101_head_color.tga').save(o/'f101_head-original.png')
a=np.array(Image.open(p/'f101_helmet_color.tga').convert('RGB'));z=a.astype(float);l=z.mean(2);t=np.clip(l*.5+9,0,255);helmet=np.stack([t*.91,t*1.03,t*.97],axis=2).astype('uint8');Image.fromarray(helmet).save(o/'f101_helmet-authored.png')
# Original lamp/pins material textures authored separately for Blender geometry.
yy,xx=np.mgrid[:128,:128];noise=np.sin(xx*.28+yy*.12)*2+np.sin(xx*.13-yy*.3)*2
for n,c in [('resident_lamp_housing',[57,63,55]),('resident_lamp_brass',[113,88,48]),('resident_lamp_lens',[226,196,124])]:Image.fromarray(np.clip(np.array(c)+noise[...,None],0,255).astype('uint8')).save(o/(n+'.png'))
proof={'status':'original-VII-muted-industrial-palette','sourceBodySHA':sha(p/'f101_body_color.tga'),'sourceHeadSHA':sha(p/'f101_head_color.tga'),'sourceHelmetSHA':sha(p/'f101_helmet_color.tga'),'bodyMaskPixels':int(mask.sum()),'protectedBodyPixelsExact':True,'headOriginal':True,'bodySHA':sha(o/'f101_body-authored.png'),'helmetSHA':sha(o/'f101_helmet-authored.png')};(o/'wardrobe.proof.json').write_text(json.dumps(proof,indent=2));print(proof)
