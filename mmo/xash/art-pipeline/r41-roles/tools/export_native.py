"""Deterministic fixed-extent Studio v10 palette and geometry exporter from authored Blender R41.
Donor rig, clips, skin, UV command strips/bodypart metadata and all other bytes remain exact."""
import numpy as np,struct,json,hashlib,collections
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];P=Path(__import__('os').environ.get('R41_BASE_DIST','/tmp/hive-r40-dot/hive-shift-v79-r40-vox-console-checked-dist'))/'xash/worlds/hive/epilogue/r37b';M=json.loads((P/'manifest.json').read_text());H=lambda b:hashlib.sha256(b).hexdigest();entries=[];proof={}
for role in ['sigma']:
 W=R/'work'/role;mp=json.loads((W/'mapping.json').read_text());b=(P/mp['sourceNative']).read_bytes();assert H(b)==mp['sourceSHA'];buf=bytearray(b);mask=np.ones(len(b),bool);base=np.load(W/'bind.npz');new=np.load(W/'authored.npz');delta=new['V']-base['V'];J=new['J'];changes=[];texproof=[]
 for pp in mp['parts']:
  i=pp['part'];d=np.load(W/f'part{i}-map.npz');near=d['nearest'];v=d['vertices'];n=d['normals'];rows=np.load(W/f'part{i}-normalmap.npz')['normrows'];dv=delta[near];sel=np.flatnonzero(np.linalg.norm(dv,axis=1)>1e-8);vals=(v[sel]+dv[sel])*36;off=pp['vertexOffset'];
  for vi,vec in zip(sel,vals):p=off+12*int(vi);buf[p:p+12]=np.asarray(vec,'<f4').tobytes();mask[p:p+12]=False
  # Transform each native original corner normal using the matched source geometric Jacobian.
  # Native duplicates shared by adjacent triangles remain a single exact native normal index.
  normChanges=0;worst=0;maxangle=0;normaloff=pp['normalOffset'];
  for j in np.unique(rows[:,0]):
   vs=np.unique(rows[rows[:,0]==j,2]);old=n[j];A=J[vs];I=np.eye(3)
   if np.max(abs(A-I))<1e-7:continue
   rr=np.einsum('vij,j->vi',np.linalg.inv(A).transpose(0,2,1),old);rr/=np.linalg.norm(rr,axis=1)[:,None];mean=rr.mean(0);mean/=np.linalg.norm(mean);other=np.degrees(np.arccos(np.clip(rr@mean,-1,1)));worst=max(worst,float(other.max()));maxangle=max(maxangle,float(np.degrees(np.arccos(np.clip(mean@old/np.linalg.norm(old),-1,1)))));p=normaloff+12*int(j);buf[p:p+12]=np.asarray(mean,'<f4').tobytes();mask[p:p+12]=False;normChanges+=1
  print('normal divergence diagnostic',role,i,worst,maxangle,flush=True)
  assert worst<=7.5,(role,i,worst)
  changes.append(dict(material=pp['name'],changedNativeVertices=len(sel),normals=normChanges,maxSharedNormalDivergenceDeg=worst,maxNormalChangeDeg=maxangle,vertexDeltaMaxMM=float(np.linalg.norm(dv,axis=1).max()*1000)))
 for t in mp['textures']:
  img=Image.open(W/'art'/(t['name']+'.png')).convert('RGB');w,h=img.size;assert (w,h)==(t['width'],t['height']);idx=img.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=bytes(idx.getpalette());assert len(pal)==768;raw=idx.tobytes()+pal;assert len(raw)==t['bytes'];p=t['offset'];buf[p:p+len(raw)]=raw;mask[p:p+len(raw)]=False;expected=np.asarray(img).astype(float);actual=np.asarray(idx.convert('RGB')).astype(float);err=abs(expected-actual);texproof.append(dict(name=t['name'],flags=t['flags'],size=[w,h],meanAbsoluteRGB=float(err.mean()),p95RGB=float(np.percentile(err,95)),maximumRGB=float(err.max()),changedPixelCount=int((np.ndarray((h,w),'u1',b,p)!=np.asarray(idx)).sum())))
 assert len(buf)==len(b) and np.array_equal(np.frombuffer(b,'u1')[mask],np.frombuffer(buf,'u1')[mask]);sha=H(buf);f='a_'+sha[:20]+'.mdl';(R/'native'/f).write_bytes(buf);old=next(x for x in M['models'] if x['file']==mp['sourceNative']);entries.append(dict(role=role,style=role+'-r41',file=f,hash=sha[:20],sha=sha,bytes=len(buf),sourceSHA=mp['sourceSHA'],sourceStyle=old['style'],bones=80,sequences=17,offset=270,draw=old['draw'],clips=old['clips'],profiles=old['profiles'],stride=old['stride']));proof[role]=dict(sourceSHA=mp['sourceSHA'],candidateSHA=sha,bytes=len(buf),unchangedOutOfMaskBytes=int(mask.sum()),controlledBytes=int((~mask).sum()),actualDifferentBytes=int((np.frombuffer(b,'u1')!=np.frombuffer(buf,'u1')).sum()),mesh=changes,textures=texproof,allNativeRigAnimationWeightCommandAndHeaderBytesExact=True);print(role,sha,len(buf),changes,[(x['name'],round(x['meanAbsoluteRGB'],2),x['p95RGB']) for x in texproof])
(R/'native'/'manifest.json').write_text(json.dumps(dict(version=1,id='r41',models=entries),indent=2)+'\n');(R/'proof'/'native-export.json').write_text(json.dumps(proof,indent=2)+'\n')
