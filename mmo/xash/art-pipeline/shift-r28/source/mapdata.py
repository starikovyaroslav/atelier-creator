import struct,hashlib,json,numpy as np
from pathlib import Path
b=Path('hall.bsp').read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121'
def lump(i):
 p,n=struct.unpack_from('<ii',b,4+i*8);return b[p:p+n]
v=np.frombuffer(lump(3),'<f4').reshape(-1,3).astype(float)/36
e=np.frombuffer(lump(12),'<u2').reshape(-1,2);se=np.frombuffer(lump(13),'<i4');tex=lump(2)
def faces():
 for i,(_,_,idx,n,t,*_) in enumerate(struct.iter_unpack('<HHiHH4Bi',lump(7))):
  s=se[idx:idx+n];a=v[e[abs(s),(s<0).astype(int)]]
  if a[:,1].max()<7:continue
  q=struct.unpack_from('<8fii',lump(6),t*40);o=struct.unpack_from('<i',tex,4+4*q[8])[0];name=tex[o:o+16].split(b'\0')[0].decode();yield i,name,a,q,o
if __name__=='__main__':
 from collections import Counter
 fs=list(faces());print(len(fs),Counter(n for _,n,*_ in fs).most_common(18));print('high',Counter(round(h,2) for _,n,a,*_ in fs for h in a[:,2] if h>3.4).most_common(16))
 for i,name,a,q,o in fs:
  mi=a.min(0);ma=a.max(0);size=ma-mi
  if size.max()>5 and size.sum()>6 and abs(a.mean(0)[0])<9 and ma[2]>3.5:print(i,name,mi.round(2),ma.round(2))
