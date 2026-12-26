"""Original rear strip's native-floor-compatible sand deposition.
Only material pixels, no geometry, no image from the game screenshot."""
import argparse,json,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--floor',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.floor)=='ef3f142690be411a26179ee076e4f8b6dfb9806e05784d12ff39dff81531e603'
pr=json.load(open(a.source/'rear-material-provenance.json'));profiles=json.load(open(a.source/'rear-blender-source.proof.json'))['worldNodeCrossSections']
strip=np.concatenate([np.array(Image.open(a.source/(f'rear_geology_{i:02}.png')).convert('RGB'))[:,:511 if i<7 else 512] for i in range(8)],axis=1).astype(float)
floor=np.array(Image.open(a.floor).convert('RGB')).astype(float);H,W=strip.shape[:2]
Y,X=np.mgrid[0:H,0:W];x=X/(W-1)*3240-1620;z=(1-Y/(H-1))*7
front=np.interp(x[0],[q['nativeX'] for q in profiles],[q['frontNativeY'] for q in profiles])[None,:]
# Original BSP texinfo: U = +X/1.75, V = -Y/1.75, 512 native texels.
# At foot, sample original sand continuum across the corresponding X/front-Y.
# Fade dust deposition over 1.8m; compensate native Studio darkening only
# smoothly, without emissive material or invented new renderer lighting.
u=(x/896)%1*1024;v=((-front+z*14)/896)%1*1024
i=np.floor(u).astype(int)%1024;j=np.floor(v).astype(int)%1024;ax=u-np.floor(u);ay=v-np.floor(v)
sample=floor[j,i]*(1-ax)[...,None]*(1-ay)[...,None]+floor[j,(i+1)%1024]*ax[...,None]*(1-ay)[...,None]+floor[(j+1)%1024,i]*(1-ax)[...,None]*ay[...,None]+floor[(j+1)%1024,(i+1)%1024]*ax[...,None]*ay[...,None]
t=np.clip(z/1.8,0,1);foot=1-t*t*(3-2*t)
# Muddy rock contrast softened near its foot but preserved higher.
rgb=(strip*(1-.74*foot[...,None])+sample*.74*foot[...,None])*(1.045+.26*foot[...,None]);rgb=np.uint8(np.clip(rgb,0,255))
pr['status']='pass-original-continuous-geology-material-strip';pr['nativeFloorFootTreatment']={'sourceFloorSha256':sha(a.floor),'nativeTexInfoScale':1.75,'nativeTextureSize':512,'blendHeightM':1.8,'floorBlendAtFoot':.74,'albedoGainAtFoot':1.305,'gainAtCrest':1.045}
for k in range(8):
 nm=f'rear_geology_{k:02}';f=a.out/(nm+'.png');Image.fromarray(rgb[:,k*511:k*511+512]).save(f);pr['segmentsHashes'][k]['albedo']=sha(f)
 for suffix in ('_normal','_rough'):
  q=a.out/(nm+suffix+'.png');q.write_bytes((a.source/q.name).read_bytes());assert sha(q)==pr['segmentsHashes'][k][suffix]
 for suffix in ('','_normal','_rough'):
  if k:assert np.array_equal(np.array(Image.open(a.out/(f'rear_geology_{k-1:02}'+suffix+'.png')))[:,-1],np.array(Image.open(a.out/(nm+suffix+'.png')))[:,0])
(a.out/'rear-material-provenance.json').write_text(json.dumps(pr,indent=2)+'\n')
