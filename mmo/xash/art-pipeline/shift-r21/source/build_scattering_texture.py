"""Original deterministic feathered index-alpha light-scattering sprite.
No externally sourced art; designed for native TriAPI texture, not billboard.
"""
from pathlib import Path
import struct,hashlib,json,numpy as np
from PIL import Image
R=Path(__file__).resolve().parent;W,H=128,256
x=(np.arange(W)+.5)/W*2-1;y=(np.arange(H)+.5)/H
# Smooth physical-ish optical thickness across plume; no hard edges.
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
lateral=(1-smooth(.10,1,np.abs(x)))**1.0;longitudinal=smooth(0,.10,y)*(1-smooth(.78,1,y))*(.86-.31*y)
# Fixed low-amplitude analytic variation; no random temporal noise or graphic stripe.
X,Y=np.meshgrid(x,y);mod=1+.028*np.sin(11*X+9*Y)+.017*np.sin(27*X-16*Y)
a=np.rint(np.clip(220*lateral[None,:]*longitudinal[:,None]*mod,0,220)).astype(np.uint8);a[[0,-1],:]=0;a[:,[0,-1]]=0
header=struct.pack('<4s3if3ifi',b'IDSP',2,2,2,(W*W+H*H)**.5/2,W,H,1,0.,0);palette=bytes([255,255,255])*256;data=header+struct.pack('<H',256)+palette+struct.pack('<5i',0,-W//2,H//2,W,H)+a.tobytes();assert len(data)==830+W*H and np.all(a[:,0]==0) and np.all(a[0]==0)
f=R/'authority_scatter.spr';f.write_bytes(data);p=dict(version=1,file=f.name,width=W,height=H,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),source='original-procedural-feathered-index-alpha-scattering',alphaMax=int(a.max()),alphaMean=float(a.mean()),edgeAlpha=0);(R/'manifest.json').write_text(json.dumps(p,indent=2)+'\n');Image.fromarray(a).save(R/'authority-scatter-alpha.png');print(p)
