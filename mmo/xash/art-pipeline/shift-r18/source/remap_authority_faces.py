"""Native visual-only R18 primary-axis material remap. All geometry, UV axes,
lightmap, collision and unrelated source faces byte-exact."""
import struct,json,hashlib
from pathlib import Path
import numpy as np
R=Path('hive-r18');O=R/'materials';base=Path('hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp');B=base.read_bytes();sha=lambda x:hashlib.sha256(x).hexdigest();assert sha(B)=='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0'
def lumps(b):return [b[(q:=struct.unpack_from('<ii',b,4+8*i))[0]:q[0]+q[1]] for i in range(15)]
old=lumps(B);L=list(old);T=old[2];n=struct.unpack_from('<i',T)[0];offs=struct.unpack_from('<'+'i'*n,T,4);payload=T[4+n*4:];scope=json.load(open(R/'authority-visible-faces.json'));assert scope['baseSHA']==sha(B)
groups=scope['groups'];relief=json.load(open(O/'authority-relief.proof.json'))['rows'];
for rr in relief:
 ids=set(rr['faceIds']);rows=[a for a in groups['R18_MASON'] if a['face'] in ids];assert {a['face'] for a in rows}==ids;groups['R18_MASON']=[a for a in groups['R18_MASON'] if a['face'] not in ids];groups[rr['name']]=[{**a,'new':rr['name']} for a in rows]
names=sorted(groups);assert len(names)==11;newOffsets=[];newPayload=b'';newStart=len(T)+4*len(names)
for name in names:
 m=(O/(name+'.miptex')).read_bytes();nm,w,h,*_=struct.unpack_from('<16s6I',m);assert nm.split(b'\0')[0].decode()==name and (w,h)==((256,256) if name.startswith('R18_LANCET_') else (128,128));assert (newStart+len(newPayload))%4==0;newOffsets.append(newStart+len(newPayload));newPayload+=m
L[2]=struct.pack('<i',n+len(names))+struct.pack('<'+'i'*(n+len(names)),*(o+4*len(names) if o>=0 else o for o in offs),*newOffsets)+payload+newPayload
v=np.frombuffer(old[3],'<f4').reshape(-1,3);e=np.frombuffer(old[12],'<u2').reshape(-1,2);s=np.frombuffer(old[13],'<i4');ti=list(struct.iter_unpack('<8f2i',old[6]));oldnames=[T[o:o+16].split(b'\0')[0].decode() if o>=0 else '' for o in offs];faces=list(struct.iter_unpack('<Hhihh4Bi',old[7]));newFace=bytearray(old[7]);cache={};records=[]
for name,rows in groups.items():
 for r in rows:
  i=r['face'];pl,side,first,num,oldInfo,*_=faces[i];oldTex=ti[oldInfo];assert oldnames[oldTex[8]]==r['old'] and list(oldTex)==r['uv'];a=v[[e[abs(j),0 if j>=0 else 1] for j in s[first:first+num]]];mn=a.min(0);mx=a.max(0);assert np.allclose(mn,r['mn']) and np.allclose(mx,r['mx']);assert mn[0]>=-246.1 and mx[0]<=246.1 and mn[1]>=-983 and mx[1]<=277
  key=(oldInfo,name)
  if key not in cache:
   cache[key]=len(ti)+len(cache);L[6]+=struct.pack('<8f2i',*oldTex[:8],n+names.index(name),oldTex[9])
  struct.pack_into('<h',newFace,i*20+10,cache[key]);records.append(dict(face=i,oldTexture=r['old'],newTexture=name,oldInfo=oldInfo,newInfo=cache[key],uvExact=True))
L[7]=bytes(newFace);raw=bytearray(124);struct.pack_into('<i',raw,0,30)
for i,l in enumerate(L):
 while len(raw)%4:raw.append(0)
 struct.pack_into('<ii',raw,4+i*8,len(raw),len(l));raw.extend(l)
N=lumps(raw);assert [i for i in range(15) if old[i]!=N[i]]==[2,6,7] and N[2][4+4*(n+len(names)):newStart]==payload and N[6][:len(old[6])]==old[6];fn=list(struct.iter_unpack('<Hhihh4Bi',N[7]));ids=sorted(r['face'] for r in records);assert len(ids)==len(set(ids))==scope['selected'] and [i for i,(a,b) in enumerate(zip(faces,fn)) if a!=b]==ids
for i in ids:assert faces[i][:4]==fn[i][:4] and faces[i][5:]==fn[i][5:]
assert N[8]==old[8] and N[9]==old[9] and N[14]==old[14];(O/'hive_shift_vii_art.bsp').write_bytes(raw)
proof=dict(status='exact-source-bounded-primary-axis-material-only',baseSHA=sha(B),candidateSHA=sha(raw),changedLumps=[2,6,7],equalLumps=[i for i in range(15) if i not in [2,6,7]],directVisible=scope['directVisible'],connectedExpansion=scope['connectedExpansion'],faces=len(records),groups={k:len(v) for k,v in groups.items()},faceRecords=records,pairedWallRelief=relief,oldTexturePayloadExact=True,oldTexInfoPrefixExact=True,faceGeometryUVLightmapExact=True,nativeCollisionEntitiesGateAndOtherFacesExact=True)
(O/'authority-bsp.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print({k:v for k,v in proof.items() if k!='faceRecords'})
