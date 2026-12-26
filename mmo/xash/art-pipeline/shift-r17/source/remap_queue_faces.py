"""Visual-only exact source face remap on existing native queue bench and alcove.
No map geometry, collision, entity, UV, lightmap or slot changes."""
from pathlib import Path
import struct,json,hashlib,numpy as np
P=Path('.').resolve();base=P/'../hive-r16/hive-shift-v57-r16-registration-traffic-checked-dist/xash/shift/hive_shift_vii_art.bsp';O=P/'queue-materials';sha=lambda x:hashlib.sha256(x).hexdigest();B=base.read_bytes();assert sha(B)=='5f5adacdf02de710e69715978cb7160fd1800d841a316ccb8923a40571c215a5'
def lumps(b):return [b[(q:=struct.unpack_from('<ii',b,4+8*i))[0]:q[0]+q[1]] for i in range(15)]
old=lumps(B);L=list(old);T=old[2];n=struct.unpack_from('<i',T)[0];offs=struct.unpack_from('<'+'i'*n,T,4);payload=T[4+n*4:];names=['R17_SEAT','R17_BENCH','R17_QUEUE','R17_BRASS'];newOffsets=[];newPayload=b'';records=[];newStart=len(T)+4*len(names)
for k,name in enumerate(names):
 m=(O/(name+'.miptex')).read_bytes();nm,w,h,*of=struct.unpack_from('<16s6I',m);assert nm.split(b'\0')[0].decode()==name and (w,h)==((128,256) if name=='R17_QUEUE' else (128,128));assert (newStart+len(newPayload))%4==0;newOffsets.append(newStart+len(newPayload));newPayload+=m
L[2]=struct.pack('<i',n+len(names))+struct.pack('<'+'i'*(n+len(names)),*(o+4*len(names) if o>=0 else o for o in offs),*newOffsets)+payload+newPayload
v=np.frombuffer(old[3],'<f4').reshape(-1,3);e=np.frombuffer(old[12],'<u2').reshape(-1,2);s=np.frombuffer(old[13],'<i4');ti=list(struct.iter_unpack('<8f2i',old[6]));oldnames=[T[o:o+16].split(b'\0')[0].decode() if o>=0 else '' for o in offs];faces=list(struct.iter_unpack('<Hhihh4Bi',old[7]));newFace=bytearray(old[7]);groups={'R17_SEAT':[15429],'R17_BENCH':[14148,15755,15756,15757],'R17_QUEUE':[15428],'R17_BRASS':[15731,15751,15753]};expected={'R17_SEAT':'AT_PAINT','R17_BENCH':'AT_PAINT','R17_QUEUE':'AT_STONE','R17_BRASS':'AT_BRASS'};cache={}
for name,ids in groups.items():
 for i in ids:
  pl,side,first,num,oldInfo,*_=faces[i];oldTex=ti[oldInfo];assert oldnames[oldTex[8]]==expected[name];a=v[[e[abs(j),0 if j>=0 else 1] for j in s[first:first+num]]];mn=a.min(0);mx=a.max(0)
  if name in ['R17_SEAT','R17_BENCH']:assert (mn>=[-220.001,-295.001,-.001]).all() and (mx<=[-197.999,-211.999,20.001]).all()
  elif name=='R17_QUEUE':assert np.allclose(mn,[-245,-252,0]) and np.allclose(mx,[-245,-212,230])
  else:assert (mn>=[-245.001,-245.001,35.999]).all() and (mx<=[-238.999,-211.999,42.001]).all()
  key=(oldInfo,name)
  if key not in cache:
   cache[key]=len(ti)+len(cache);L[6]+=struct.pack('<8f2i',*oldTex[:8],n+names.index(name),oldTex[9])
  struct.pack_into('<h',newFace,i*20+10,cache[key]);records.append(dict(face=i,oldTexture=expected[name],newTexture=name,oldInfo=oldInfo,newInfo=cache[key],minimum=mn.tolist(),maximum=mx.tolist(),uvExact=True))
L[7]=bytes(newFace);raw=bytearray(124);struct.pack_into('<i',raw,0,30)
for i,l in enumerate(L):
 while len(raw)%4:raw.append(0)
 struct.pack_into('<ii',raw,4+i*8,len(raw),len(l));raw.extend(l)
N=lumps(raw);assert [i for i in range(15) if old[i]!=N[i]]==[2,6,7] and N[2][4+4*(n+len(names)):newStart]==payload and N[6][:len(old[6])]==old[6];fn=list(struct.iter_unpack('<Hhihh4Bi',N[7]));ids=sorted(i for l in groups.values() for i in l);assert [i for i,(a,b) in enumerate(zip(faces,fn)) if a!=b]==ids
for i in ids:assert faces[i][:4]==fn[i][:4] and faces[i][5:]==fn[i][5:]
assert N[8]==old[8] and N[9]==old[9] and N[14]==old[14];(O/'hive_shift_vii_art.bsp').write_bytes(raw);proof=dict(status='exact-local-queue-material-only',sourceSHA=sha(B),candidateSHA=sha(raw),changedLumps=[2,6,7],equalLumps=[i for i in range(15) if i not in [2,6,7]],faces=records,oldTexturePayloadExact=True,oldTexInfoPrefixExact=True,faceGeometryUVLightmapExact=True,nativeCollisionEntitiesGateAndOtherFacesExact=True,queueLampSourceFaces=[14149,15610,15611,15612,15613],queueLampNativeCenter=[-210.5,-218,127],seatNativeBounds=[[-220,-295,20],[-198,-212,20]]);(O/'queue-bsp-proof.json').write_text(json.dumps(proof,indent=2));print({k:v for k,v in proof.items() if k!='faces'})
