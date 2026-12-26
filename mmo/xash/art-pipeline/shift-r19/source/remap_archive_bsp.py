"""Compositional exact native texture-only remap.
Input either pinned V58 or a verified R18 material-only parent. Do not edit
native geometry, lightmaps, physical hulls, entities, route or unrelated faces."""
import argparse,struct,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'materials';original=R.parent/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp'
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,default=original);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args()
B=a.base.read_bytes();G=original.read_bytes();sha=lambda q:hashlib.sha256(q).hexdigest();assert sha(G)=='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0'
def lumps(b):return [b[(q:=struct.unpack_from('<ii',b,4+8*i))[0]:q[0]+q[1]] for i in range(15)]
old=lumps(B);orig=lumps(G);L=list(old);scope=json.load(open(R/'archive-visible-faces.json'));assert scope['baseSHA']==sha(G)
assert all(orig[i]==old[i] for i in range(15) if i not in [2,6,7])
r18={r['face'] for rr in json.load(open(R.parent/'hive-r18/authority-visible-faces.json'))['groups'].values() for r in rr}
faces0=list(struct.iter_unpack('<Hhihh4Bi',orig[7]));faces=list(struct.iter_unpack('<Hhihh4Bi',old[7]));existing={i for i,(o,n) in enumerate(zip(faces0,faces)) if o!=n};assert existing==set() or existing==r18
for i in existing:assert faces0[i][:4]==faces[i][:4] and faces0[i][5:]==faces[i][5:]
assert old[6][:len(orig[6])]==orig[6]
T=old[2];n=struct.unpack_from('<i',T)[0];offs=struct.unpack_from('<'+'i'*n,T,4);payload=T[4+n*4:]
groups=scope['groups'];names=sorted(groups);assert len(names)==10;newOffsets=[];newPayload=b'';newStart=len(T)+4*len(names)
materials={x['name']:x for x in json.load(open(R/'material.proof.json'))['materials']}
for name in names:
 m=(O/(name+'.miptex')).read_bytes();nm,w,h,*_=struct.unpack_from('<16s6I',m);assert nm.split(b'\0')[0].decode()==name and (w,h)==(128,128);assert (newStart+len(newPayload))%4==0;assert sha(m)==materials[name]['hashes']['.miptex'];newOffsets.append(newStart+len(newPayload));newPayload+=m
L[2]=struct.pack('<i',n+len(names))+struct.pack('<'+'i'*(n+len(names)),*(o+4*len(names) if o>=0 else o for o in offs),*newOffsets)+payload+newPayload
v=np.frombuffer(old[3],'<f4').reshape(-1,3);e=np.frombuffer(old[12],'<u2').reshape(-1,2);s=np.frombuffer(old[13],'<i4');ti=list(struct.iter_unpack('<8f2i',old[6]));oldnames=[T[o:o+16].split(b'\0')[0].decode() if o>=0 else '' for o in offs];newFace=bytearray(old[7]);cache={};records=[]
for name,rows in groups.items():
 for r in rows:
  i=r['face'];assert i not in r18 and faces[i]==faces0[i]
  pl,side,first,num,oldInfo,*_=faces[i];oldTex=ti[oldInfo];assert oldnames[oldTex[8]]==r['old'] and list(oldTex)==r['uv'];a0=v[[e[abs(j),0 if j>=0 else 1] for j in s[first:first+num]]];mn=a0.min(0);mx=a0.max(0)
  assert np.allclose(mn,r['mn']) and np.allclose(mx,r['mx']) and mn[0]>=-648.01 and mx[0]<=-258.90 and mn[1]>=-864.1 and mx[1]<=282.1
  key=(oldInfo,name)
  if key not in cache:cache[key]=len(ti)+len(cache);L[6]+=struct.pack('<8f2i',*oldTex[:8],n+names.index(name),oldTex[9])
  struct.pack_into('<h',newFace,i*20+10,cache[key]);records.append(dict(face=i,oldTexture=r['old'],newTexture=name,oldInfo=oldInfo,newInfo=cache[key],uvExact=True))
L[7]=bytes(newFace);raw=bytearray(124);struct.pack_into('<i',raw,0,30)
for i,b in enumerate(L):
 while len(raw)%4:raw.append(0)
 struct.pack_into('<ii',raw,4+i*8,len(raw),len(b));raw.extend(b)
N=lumps(raw);assert [i for i in range(15) if old[i]!=N[i]]==[2,6,7] and N[2][4+4*(n+len(names)):newStart]==payload and N[6][:len(old[6])]==old[6]
fn=list(struct.iter_unpack('<Hhihh4Bi',N[7]));ids=sorted(r['face'] for r in records);assert len(ids)==len(set(ids))==scope['selected'] and [i for i,(x,y) in enumerate(zip(faces,fn)) if x!=y]==ids
for j in ids: assert faces[j][:4]==fn[j][:4] and faces[j][5:]==fn[j][5:]
for j in existing:assert faces[j]==fn[j]
assert N[8]==orig[8] and N[9]==orig[9] and N[14]==orig[14]
a.out.write_bytes(raw)
proof=dict(status='exact-west-public-records-material-only',originalV58SHA=sha(G),inputSHA=sha(B),candidateSHA=sha(raw),existingR18FaceCount=len(existing),R18Overlap=0,changedLumps=[2,6,7],equalLumps=[i for i in range(15) if i not in [2,6,7]],directVisible=scope['directVisible'],connectedExpansion=scope['connectedExpansion'],faces=len(records),groups={k:len(v) for k,v in groups.items()},faceRecords=records,oldTexturePayloadExact=True,oldTexInfoPrefixExact=True,faceGeometryUVLightmapExact=True,nativeCollisionEntitiesGateAndOtherFacesExact=True)
a.proof.write_text(json.dumps(proof,indent=2)+'\n');print({k:v for k,v in proof.items() if k!='faceRecords'})
