import numpy as np,struct,json,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=Path(__import__('os').environ.get('R41_BASE_DIST','/tmp/hive-r40-dot/hive-shift-v79-r40-vox-console-checked-dist'))/'xash/worlds/hive/epilogue/r37b'
for role in ['sigma']:
 u=R/'work'/role;data=np.load(u/'bind.npz');T,L,M,N,UV=(data[k] for k in ('T','L','M','N','UV')); mp=json.loads((u/'mapping.json').read_text());b=(P/mp['sourceNative']).read_bytes();I=lambda p:struct.unpack_from('<i',b,p)[0]
 for part in mp['parts']:
  i=part['part'];d=np.load(u/f'part{i}-map.npz');near=d['nearest'];norm=d['normals'];idx=part['sourceMaterial'];tlookup={};dupes=0
  for ti in np.flatnonzero(M==idx):
   key=tuple(sorted(T[ti]));dupes+=int(key in tlookup);tlookup.setdefault(key,[]).append(ti)
  p=part['commandOffset'];matches=[];uvd=[];ang=[];normrows=[]
  while True:
   count=struct.unpack_from('<h',b,p)[0];p+=2
   if not count:break
   a=np.array([struct.unpack_from('<4h',b,p+k*8) for k in range(abs(count))]);p+=abs(count)*8
   for k in range(2,len(a)):
    tri=a[[0,k-1,k] if count<0 else [k-2,k-1,k]];vs=near[tri[:,0]];key=tuple(sorted(vs));assert key in tlookup and len(tlookup[key]),(role,i,key);ti=tlookup[key].pop();matches.append(ti)
    for row,v in zip(tri,vs):
     loop=L[ti,np.flatnonzero(T[ti]==v)[0]];normrows.append((row[1],int(loop),int(v),int(row[0])));n=norm[row[1]];angle=np.degrees(np.arccos(np.clip(n@N[loop]/np.linalg.norm(n)/np.linalg.norm(N[loop]),-1,1)));ang.append(angle);sz=mp['textures'][part['textureIndex']];uv=UV[loop]*[sz['width'],sz['height']];uv[1]=sz['height']-uv[1];uvd.append(np.abs(row[2:]-uv).max())
  assert all(not x for x in tlookup.values());print(role,i,'tri',len(matches),'dupes',dupes,'norm angle max/p95',max(ang),np.percentile(ang,95),'UV max/p95',max(uvd),np.percentile(uvd,95));np.savez(u/f'part{i}-normalmap.npz',normrows=np.array(normrows),angles=ang,uvError=uvd)
