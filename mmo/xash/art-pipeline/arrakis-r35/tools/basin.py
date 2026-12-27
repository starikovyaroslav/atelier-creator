import numpy as np,json,struct
from pathlib import Path
b=Path('work/arrakis_basin.bsp').read_bytes()
def lump(i):
 off,n=struct.unpack_from('<ii',b,4+i*8);return b[off:off+n]
v=np.frombuffer(lump(3),'<f4').reshape(-1,3).astype(float)/36
e=np.frombuffer(lump(12),'<u2').reshape(-1,2);se=np.frombuffer(lump(13),'<i4');tex=lump(2)
def faces():
 for i,(_,_,idx,n,t,*_) in enumerate(struct.iter_unpack('<HHiHH4Bi',lump(7))):
  s=se[idx:idx+n];a=v[e[abs(s),(s<0).astype(int)]]
  q=struct.unpack_from('<8fii',lump(6),t*40);o=struct.unpack_from('<i',tex,4+4*q[8])[0];name=tex[o:o+16].split(b'\0')[0].decode();yield i,name,a,q,o
def solid(pts,h=0):
 p=np.array(pts).reshape(-1,3)*36
 planes=np.array(list(struct.iter_unpack('<4fi',lump(1))),float)
 N=np.array([r[:3] for r in struct.iter_unpack('<i2h6h2H' if not h else '<i2h',lump(5 if not h else 9))],int)
 root=struct.unpack_from('<i',lump(14),36+4*h)[0];idx=np.full(len(p),root)
 for i in range(256):
  k=np.flatnonzero(idx>=0)
  if not len(k):break
  n=N[idx[k]];a=planes[n[:,0]];idx[k]=n[np.arange(len(k)),np.where((a[:,:3]*p[k]).sum(1)>=a[:,3],1,2)]
 assert idx.max()<0
 return idx==(-2 if h else -1)
if __name__=='__main__':
 from collections import Counter
 for y in (10,12,14,16,18,20,22,24,27,29,30,31,34,38,42,46,50,54,58,61):
  a=np.array([[x,y,z] for x in range(-44,45,2) for z in np.arange(.1,23,.2)])
  v1=np.where(solid(a),a[:,2],0).reshape(45,-1).max(1)
  print('%2d'%y,''.join(' .123456789ABCDEF'[min(16,int(t+.85))] for t in v1))
 print('  ',''.join(str(int(abs(x/10))) for x in range(-44,45,2)))
 for folder in ['compound','rocks']:
  p=Path(__import__('sys').argv[1])/folder
  for row in json.load(open(p/'manifest.json'))['entries']:
   a=(p/row['file']).read_bytes();bounds=np.frombuffer(a,'<f4',6,88).reshape(2,3)
   print(row['slot'],np.round((bounds+row['anchorNative'])/36,2).flatten())
