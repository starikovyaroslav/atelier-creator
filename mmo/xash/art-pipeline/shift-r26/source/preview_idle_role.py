"""Decode two IDST models at the same gait phases. Single-thread inspection movie."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'hive-r15'))
from audit_native_skin import *
from PIL import Image,ImageDraw,ImageFont
import ctypes as ct,subprocess
lib=ct.CDLL(str(Path(__file__).resolve().parent.parent/'hive-r24-ivo/preview.so'));ptr=lambda p:ct.c_void_p(p.ctypes.data)
W,H=512,576
def prepare(p):
 m=Mdl(Path(p));m.maps=[]
 for i in range(m.i(180)):
  flag,w,h,o=struct.unpack_from('<4i',m.b,m.i(184)+80*i+64)
  a=np.frombuffer(m.b,np.uint8,count=w*h,offset=o).reshape(h,w);pal=np.frombuffer(m.b,np.uint8,count=768,offset=o+w*h).reshape(256,3)
  m.maps.append((pal[a],int(bool(flag&4))))
 return m
def view(m,seq,phase,rot,zoom=259,pivot=None):
 # y forward, z up, height kept constant across clips and characters
 g=m.globals(m.values(m.seqs[seq],phase*(m.seqs[seq]['frames']-1)))
 c,s=math.cos(rot),math.sin(rot);M=np.array([[-c,s,0],[s*.104,c*.104,-.995],[s*.995,c*.995,.104]])
 pic=bg.copy();depth=np.full((H,W),-100,'f')
 for part,p in zip(m.parts,m.skin(g)):
  v=(p/36)@M.T;tri=part['tri'];q=v[tri]
  n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n=n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
  n*=np.where(n[:,2:]<0,-1,1)
  N=np.zeros_like(v)
  for j in range(3):np.add.at(N,tri[:,j],n)
  N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1.e-6)
  key=np.clip(N@[-.6,-.55,.58],0,1);rim=np.maximum(N[:,0],0)**3
  light=[.58,.66,.74]+key[:,None]*[.82,.67,.48]+rim[:,None]*[.36,.53,.65]
  center=np.array([W/2,513,0]) if pivot is None else np.array([W/2-(pivot@M.T)[0]*zoom,H/2-(pivot@M.T)[1]*zoom,0]);xyz=v*[zoom,zoom,1]+center
  data=np.ascontiguousarray(np.concatenate([xyz[tri],part['uv'],light[tri]],axis=-1),dtype='f')
  for k in set(part['skins']):
   tex,emit=m.maps[k];t=data[np.array(part['skins'])==k]
   lib.draw(W,H,ptr(pic),ptr(depth),len(t),ptr(t),tex.shape[1],tex.shape[0],ptr(tex),emit)
 return pic
def font(sz):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz)
y,x=np.indices((H,W));intensity=np.maximum(0,1-((x-W/2)/348)**2-((y-H*.43)/470)**2)
bg=np.uint8([12,20,24]+intensity[...,None]*[46,53,51])
bg[512:514]=[103,114,104]



role=sys.argv[1];out=Path(sys.argv[2]);D=R.parent/'hive-r25/hive-shift-v66-r25-ivo-relaxed-idle-checked-dist/xash/shift/cast';pins={'clerk':'a_8802dd3c9df9934582a4.mdl','resident':'a_8ae9938b46a272ef6170.mdl'};before=prepare(D/pins[role]);after=prepare(out/'worker-weighted.mdl');phase=.2
for nm,rot in [('front-idle',-.35),('side-idle',-.85),('back-idle',math.pi-.2)]:
 img=Image.new('RGB',(1024,640),'#10191b')
 for i,m in enumerate([before,after]):img.paste(Image.fromarray(view(m,0,phase,rot)),(i*W,0))
 d=ImageDraw.Draw(img);d.line((512,14,512,567),fill='#778179');d.text((22,16),'V66 / ACCEPTED',font=font(18),fill='#e0c390');d.text((535,16),'R26 / RELAXED IDLE',font=font(18),fill='#e0c390');d.text((22,591),role+' / '+nm+' / NATIVE MDL CPU DIAGNOSTIC, NOT GAMEPLAY',font=font(16),fill='#f0dbc0');img.save(out/('compare-'+nm+'.png'))
# Zoom at same original anatomical wrist; native exact geometry/normals/palette.
for side,rot in [('L',.75),('R',-.75)]:
 names=[b['name'] for b in before.bones];g=before.globals(before.values(before.seqs[0],phase*(before.seqs[0]['frames']-1)));idx=names.index('Bip01 '+side+' Hand');pivot=g[idx,:3,3]/36;img=Image.new('RGB',(1024,640),'#10191b')
 for i,m in enumerate([before,after]):img.paste(Image.fromarray(view(m,0,phase,rot,1600,pivot)),(i*W,0))
 d=ImageDraw.Draw(img);d.line((512,14,512,567),fill='#778179');d.text((22,16),'V66 / ACCEPTED',font=font(18),fill='#e0c390');d.text((535,16),'R26 / RELAXED IDLE',font=font(18),fill='#e0c390');d.text((22,591),role+' / '+side+' WRIST / NATIVE MDL CPU DIAGNOSTIC, NOT GAMEPLAY',font=font(16),fill='#f0dbc0');img.save(out/('compare-hand-'+side+'.png'))
