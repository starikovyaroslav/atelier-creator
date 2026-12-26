"""Precisely scoped material-only remap for 17 original outer service wall
faces. All original geometry, entity, visibility, lightmaps and hulls exact.
Old texture payload preserved byte-for-byte, append one miptex and texinfo."""
import argparse,struct,json,hashlib
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--material',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args()
sha=lambda raw:hashlib.sha256(raw).hexdigest();B=a.base.read_bytes();assert sha(B)=='5be9382abb226fa371c1b93e5c90207543e2f2390f3d5b2e87bb38cf524f579b'
def lumps(raw):
 assert struct.unpack_from('<i',raw)[0]==30;return [raw[(q:=struct.unpack_from('<ii',raw,4+8*i))[0]:q[0]+q[1]] for i in range(15)]
old=lumps(B);L=list(old);tex=old[2];count=struct.unpack_from('<i',tex)[0];offs=struct.unpack_from('<'+'i'*count,tex,4);payload=tex[4+count*4:]
assert all(o<0 or o>=4+count*4 for o in offs)
assert struct.unpack_from('<16s',tex,offs[17])[0].split(b'\0')[0]==b'AT_STONE'
m=a.material.read_bytes();assert struct.unpack_from('<16s6I',m)==(b'R14_WALL\0\0\0\0\0\0\0\0',128,128,40,16424,20520,21544)
newOff=len(tex)+4;assert newOff%4==0
L[2]=struct.pack('<i',count+1)+struct.pack('<'+'i'*(count+1),*(o+4 if o>=0 else o for o in offs),newOff)+payload+m
# Selected exact source face allowlist, no texture or geometry guessing.
ids=[81,82,9091,9092,9093,9094,9095,9096,9097,9098,9099,11741,11742,11743,11744,11745,11746]
vs=np.array(list(struct.iter_unpack('<3f',old[3])));es=np.array(list(struct.iter_unpack('<2H',old[12])));se=np.array(list(struct.iter_unpack('<i',old[13]))).ravel();ti=list(struct.iter_unpack('<8f2i',old[6]));planes=list(struct.iter_unpack('<4fi',old[1]));faces=list(struct.iter_unpack('<Hhihh4Bi',old[7]));newFace=bytearray(old[7]);oldTexInfo=faces[ids[0]][4];assert all(faces[x][4]==oldTexInfo for x in ids)
src=ti[oldTexInfo];assert src==(0.,1.,0.,0.,0.,0.,-1.,0.,17,0)
newInfo=len(ti);L[6]+=struct.pack('<8f2i',*src[:8],count,src[9]);records=[]
for i in ids:
 pl,side,first,num,texid,*_=faces[i];assert np.array(planes[pl][:3]).tolist()==([1.,0.,0.] if side else [-1.,0.,0.])
 vv=vs[[es[abs(j),0 if j>=0 else 1] for j in se[first:first+num]]]/36;z=-vv[:,1];assert (np.abs(vv[:,0]-18)<1e-5).all() and z.min()>=-7.90 and z.max()<=21.79
 struct.pack_into('<h',newFace,i*20+10,newInfo);records.append(dict(face=i,worldX=18,worldZ=[float(z.min()),float(z.max())],worldHeight=[float(vv[:,2].min()),float(vv[:,2].max())],oldTexInfo=texid,newTexInfo=newInfo,uvUnchanged=True))
L[7]=bytes(newFace);header=bytearray(124);struct.pack_into('<i',header,0,30);raw=bytearray(header)
for i,l in enumerate(L):
 while len(raw)%4:raw.append(0)
 struct.pack_into('<ii',raw,4+i*8,len(raw),len(l));raw.extend(l)
a.out.write_bytes(raw);N=lumps(raw);assert [i for i in range(15) if old[i]!=N[i]]==[2,6,7]
assert N[2][4+4*(count+1):newOff]==payload and N[6][:len(old[6])]==old[6]
fn=list(struct.iter_unpack('<Hhihh4Bi',N[7]));assert [i for i,(x,y) in enumerate(zip(faces,fn)) if x!=y]==ids
for i in ids:
 assert faces[i][:4]==fn[i][:4] and faces[i][5:]==fn[i][5:]
assert N[8]==old[8] and N[9]==old[9] and N[14]==old[14]
proof=dict(status='pass-material-only-exact-local-service-wall',baseSha256=sha(B),newSha256=sha(raw),selectedFaces=records,oldTexturePayloadExact=True,oldTexInfoPrefixExact=True,allOtherFaceBytesExact=True,selectedFaceGeometryLightmapAndUVExact=True,equalLumps=[i for i in range(15) if old[i]==N[i]],oldLightmapBytesExact=True,nativeClipAndGateModelsExact=True,oldTextureCount=count,newTextureCount=count+1,newTextureName='R14_WALL',nativeFallbackSha256=sha(m))
a.proof.write_text(json.dumps(proof,indent=2)+'\n');print({k:v for k,v in proof.items() if k!='selectedFaces'})
