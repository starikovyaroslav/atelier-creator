"""Map exact accepted native weighted donor bind to its original Blender materials, no authoring."""
import numpy as np,struct,json,hashlib,sys
from pathlib import Path
from scipy.spatial import cKDTree
from PIL import Image
R=Path(__file__).resolve().parents[1];D=Path(__import__('os').environ.get('R41_BASE_DIST','/tmp/hive-r40-dot/hive-shift-v79-r40-vox-console-checked-dist'));P=D/'xash/worlds/hive/epilogue/r37b';m=json.loads((P/'manifest.json').read_text()); roles={'sigma':'tithe-worker-late37b'}
H=lambda b:hashlib.sha256(b).hexdigest()
for role,k in roles.items():
 e=next(x for x in m['models'] if x['style']==k);b=(P/e['file']).read_bytes();assert H(b)==e['sha'];I=lambda x:struct.unpack_from('<i',b,x)[0];u=R/'work'/role;z=np.load(u/'bind.npz');V=z['V'];T=z['T'];L=z['L'];M=z['M'];N=z['N'];W=z['W'];mats=z['materials'].tolist();seq=[];allmax=0;native=[];textures=[]
 for i in range(I(180)):
  o=I(184)+80*i;name=b[o:o+64].split(b'\0')[0].decode().removesuffix('.tga');flags,w,h,p=struct.unpack_from('<4i',b,o+64);inds=np.ndarray((h,w),'u1',b,p);pal=np.ndarray((256,3),'u1',b,p+w*h);rgb=pal[inds];src=np.asarray(Image.open(u/(name+'.png')).convert('RGB'));assert src.shape==rgb.shape
  delta=abs(src.astype(float)-rgb);flip=abs(src[::-1].astype(float)-rgb);print(role,name,'direct/flip mean',delta.mean(),flip.mean());textures.append(dict(name=name,flags=flags,width=w,height=h,offset=p,bytes=w*h+768,sourceMae=float(delta.mean()),sourceYFlipMae=float(flip.mean())))
 for i in range(I(204)):
  o=I(I(208)+76*i+72);nv=I(o+80);nn=I(o+92);vp=I(o+88);np0=I(o+100);wp=I(o+104);assert I(o+72)==1;mesh=I(o+76);skin=I(mesh+8);ti=struct.unpack_from('<h',b,I(200)+skin*2)[0];name=textures[ti]['name'];j=mats.index(name);srcids=np.unique(T[M==j]);tree=cKDTree(V[srcids]);verts=np.ndarray((nv,3),'<f4',b,vp).astype(float)/36;norm=np.ndarray((nn,3),'<f4',b,np0).astype(float);dist,idx=tree.query(verts,k=min(3,len(srcids)));nearest=srcids[idx[:,0]];assert dist[:,0].max()<.0001,(role,i,dist[:,0].max());allmax=max(allmax,dist[:,0].max())
  # Native strip fans preserved; map vertex/normal occurrence relations. Exact source UV later checked.
  p=I(mesh+4);rings=[];pairs=[];tris=0
  while True:
   count=struct.unpack_from('<h',b,p)[0];p+=2
   if not count:break
   a=np.array([struct.unpack_from('<4h',b,p+k*8) for k in range(abs(count))]);p+=abs(count)*8;assert (a[:,0]>=0).all() and (a[:,0]<nv).all() and (a[:,1]>=0).all() and (a[:,1]<nn).all();pairs.extend(a[:,:2].tolist());rings.append(a);tris+=abs(count)-2
  assert tris==I(mesh);pairs=np.unique(pairs,axis=0);assert len(np.unique(pairs[:,0]))==nv and len(np.unique(pairs[:,1]))==nn
  amb=sum(1 for n in range(nv) if dist[n,1]<.0001);print(role,'part',i,name,'max mm',dist[:,0].max()*1000,'amb',amb,'tri',tris,'normal',nn,'vertex',nv,'weight',wp,'nv',vp,'norm',np0,'skin',skin,'uv',rings[0][0].tolist())
  np.savez(u/f'part{i}-map.npz',nearest=nearest,dist=dist,ids=srcids,vertices=verts,normals=norm,pairs=pairs,texture=ti)
  native.append(dict(part=i,name=name,sourceMaterial=j,vertices=nv,normals=nn,vertexOffset=vp,normalOffset=np0,weightOffset=wp,textureIndex=ti,triangles=tris,commandOffset=I(mesh+4),maximumMappingMM=float(dist[:,0].max()*1000),ambiguousNativeVertices=amb))
 (u/'mapping.json').write_text(json.dumps(dict(role=role,sourceNative=e['file'],sourceSHA=e['sha'],bytes=len(b),maxMappingMM=allmax*1000,textures=textures,parts=native),indent=2)+'\n')
