import json,struct,pathlib,numpy as np,collections
if not __debug__: raise RuntimeError('Run exact R55d verifier without Python -O')
import sys,hashlib
D=pathlib.Path(sys.argv[2]);q=json.loads(pathlib.Path(sys.argv[3]).read_text());r=pathlib.Path(sys.argv[1]).read_bytes();assert hashlib.sha256(r).hexdigest()=='d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4' and q['bspSHA']==hashlib.sha256(r).hexdigest();get=lambda d,i:d[slice(*((lambda o,n:(o,o+n))(*struct.unpack_from('<ii',d,4+8*i))))];planes=list(struct.iter_unpack('<4fi',get(r,1)));verts=np.array(list(struct.iter_unpack('<3f',get(r,3))));faces=list(struct.iter_unpack('<HhiHH4Bi',get(r,7)));ti=list(struct.iter_unpack('<8f2i',get(r,6)));edges=list(struct.iter_unpack('<2H',get(r,12)));se=[x[0]for x in struct.iter_unpack('<i',get(r,13))];F=[]
for arm in ['C1','T1']:
 a=(D/f'light-diff-{arm}/hive_vox.bsp').read_bytes();assert hashlib.sha256(a).hexdigest()==('d48f9440cab4b08971fea28216896f4c776aae0ffb86b62af8ec6653e2c9eac1' if arm=='C1' else 'f96a437c62fe33f3742670a3eabca061335e46b51b1397b8108f22a5fef37684');l=get(a,8);f=get(a,7);T=bytearray(185427)
 for z in q['faces']:
  o=z['lightofs'];n=z['size'];s=struct.unpack_from('<i',f,z['face']*20+16)[0];T[o:o+n]=l[s:s+n]
 F.append(np.frombuffer(T,dtype='uint8').astype(int))
V=np.frombuffer(get(r,8)[:185427],dtype='uint8').astype(int);C=V+F[1]-F[0];T=F[1];seam=collections.defaultdict(list)
for i,f in enumerate(faces):
 p=planes[f[0]];n=np.array(p[:3])*(1 if not f[1]else -1);t=np.array(ti[f[4]][:8]).reshape(2,4);inv=np.linalg.inv(np.vstack((t[:,:3],np.array(p[:3]))));info=q['faces'][i];w,h=info['samples'];mins=info['mins'];poly=verts[[edges[abs(x)][0 if x>=0 else 1]for x in se[f[2]:f[2]+f[3]]]]
 for j in range(h):
  for k in range(w):
   if j not in (0,h-1)and k not in (0,w-1):continue
   xyz=inv@np.array([mins[0]+16*k-t[0,3],mins[1]+16*j-t[1,3],p[3]]);sg=np.einsum('ij,j->i',np.cross(np.roll(poly,-1,axis=0)-poly,xyz-poly),n)
   if not(all(sg>=-1e-6)or all(sg<=1e-6)):continue
   seam[(tuple(np.round(xyz,5)),tuple(n),info['material'])].append((i,info['lightofs']+(j*w+k)*3))
S=[]
for key,rows in seam.items():
 for i,o in rows[1:]:
  j,p=rows[0];old=[V[o+k]-V[p+k]for k in range(3)];new=[C[o+k]-C[p+k]for k in range(3)];S.append({'faces':[j,i],'point':key[0],'oldDiff':[int(x)for x in old],'newDiff':[int(x)for x in new],'controlDelta':[int(F[1][p]-F[0][p]),int(F[1][o]-F[0][o])],'worsen':int(max(abs(n)-abs(o)for n,o in zip(new,old)))})
SB=[x for x in S if x['worsen']>2];assert not SB;print(json.dumps({'seamPairs':len(S),'worsenOver2':len(SB),'maximumWorsen':max(x['worsen']for x in S),'rows':S},indent=2))
