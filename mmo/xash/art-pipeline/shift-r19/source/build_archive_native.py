"""Export exact evaluated Blender archive assemblies through established native
IDST writer; per-tile UVs included, every native vertex/normal/UV mesh checked."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'kit';p=argparse.ArgumentParser();p.add_argument('--writer',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True);sys.path.insert(0,str(a.writer));from build_worm_r2 import native
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
src=json.load(open(O/'archive-kit-blender.proof.json'));fit=json.load(open(O/'archive-kit-fit.proof.json'));assert fit['status']=='PASS'
mat=json.load(open(R/'material.proof.json'));imgs=[]
for row in mat['kit']:
 path=O/(row['id']+'.png');assert sha(path)==row['albedo'];imgs.append(np.array(Image.open(path).convert('RGB')))
def chunks(pos,norm,uv,mat,anchor):
 parts=[]
 for m in sorted(set(mat)):
  v=[];n=[];u=[];t=[];lookup={}
  def close():
   if t:parts.append((np.array(v),np.array(n),np.array(u),np.array(t,dtype=int),int(m),'Blender archive relief'))
  for i in np.flatnonzero(mat==m):
   vals=[tuple(np.round(np.r_[pos[i,j],norm[i,j],uv[i,j]],8)) for j in range(3)]
   if len(v)+sum(q not in lookup for q in vals)>1200 or len(t)>=1400:close();v=[];n=[];u=[];t=[];lookup={}
   ids=[]
   for j,k in enumerate(vals):
    if k not in lookup:lookup[k]=len(v);v.append(pos[i,j]-anchor/36);n.append(norm[i,j]);u.append(np.clip(uv[i,j],0,1))
    ids.append(lookup[k])
   assert len(set(ids))==3;t.append(ids)
  close()
 assert sum(len(p[3]) for p in parts)==len(pos)
 return parts
entries=[];records=[]
for e in src['groups']:
 q=np.load(O/(e['id']+'.npz'));pos=q['positions'];norm=q['normals'];uv=q['uv'];mat=q['materials'];anchor=np.round(np.array(e['anchorNative']),3)
 assert len(pos)==e['triangles'] and np.isfinite(pos).all() and np.isfinite(norm).all() and abs(np.linalg.norm(norm,axis=2)-1).max()<.001 and (uv>=-.00001).all() and (uv<=1.00001).all()
 used=sorted(set(mat));mapped=np.array([used.index(x) for x in mat]);groupimgs=[imgs[k] for k in used]
 parts=chunks(pos,norm,uv,mapped,anchor);id='hive_r19_'+e['id'];raw,stat=native(id,parts,groupimgs)
 # Prevent any engine cache key confusion from the legacy writer's repeated
 # worm_N.bmp names. Only embedded texture descriptor name bytes change:
 # palette, pixel data, triangles, UV, mesh geometry and layout remain exact.
 originalRaw=raw;texnames=[];raw=bytearray(raw);ntex,texIndex=struct.unpack_from('<2i',raw,180)
 for j,k in enumerate(used):
  tn=('r19_'+e['id']+'_'+src['materials'][k]+'.bmp').encode('ascii');assert len(tn)<64;offset=texIndex+j*80
  raw[offset:offset+64]=tn.ljust(64,b'\0');texnames.append(tn.decode())
 raw=bytes(raw);allowed={i for j in range(ntex) for i in range(texIndex+j*80,texIndex+j*80+64)}
 assert ntex==len(texnames) and all(i in allowed for i,(x,y) in enumerate(zip(originalRaw,raw)) if x!=y) and len(raw)==len(originalRaw)
 dst=a.out/(id+'.mdl');dst.write_bytes(raw)
 bp,o=struct.unpack_from('<2i',raw,204);vertices=[];normals=[];tris=0;uvErrors=[];uvChecks=0
 # Writer groups no more than 1750 vertices; reconstruct exact grouping.
 writerparts=[]
 for pp,nn,uu,tt,mm,_ in parts:
  if not writerparts or sum(len(z[0]) for z in writerparts[-1])+len(pp)>1750:writerparts.append([])
  writerparts[-1].append((pp,nn,uu,tt,mm))
 assert len(writerparts)==bp
 for i in range(bp):
  m=struct.unpack_from('<i',raw,o+i*76+72)[0];nm,mo,nv=struct.unpack_from('<3i',raw,m+72);vp=struct.unpack_from('<i',raw,m+88)[0];np0=struct.unpack_from('<i',raw,m+100)[0];vv=np.frombuffer(raw[vp:vp+nv*12],dtype='<f4').reshape(nv,3);vn=np.frombuffer(raw[np0:np0+nv*12],dtype='<f4').reshape(nv,3);vertices.extend(vv);normals.extend(vn);assert nv<1800
  uvPart=np.concatenate([r[2] for r in writerparts[i]])
  expectedGroups={};off=0
  for pp,nn,uu,tt,mm in writerparts[i]:
   expectedGroups.setdefault(mm,[]).extend(tt+off);off+=len(pp)
  for j in range(nm):
   nt,cmd,mat0,*_=struct.unpack_from('<5i',raw,mo+j*20);tris+=nt;hh,ww=groupimgs[mat0].shape[:2];assert nt==len(expectedGroups[mat0])
   for f in expectedGroups[mat0]:
    k=struct.unpack_from('<h',raw,cmd)[0];assert k==3;cmd+=2
    for ix in f[::-1]:
     vx,nx,uu,vv=struct.unpack_from('<4h',raw,cmd);cmd+=8;assert ix==vx==nx
     u0,v0=uvPart[ix];ex=min(ww-1,max(0,round(u0*ww)));ey=min(hh-1,max(0,round((1-v0)*hh)));uvErrors.append(max(abs(ex-uu),abs(ey-vv)));uvChecks+=2
   assert struct.unpack_from('<h',raw,cmd)[0]==0
 nativeV=np.array(vertices);expected=np.concatenate([z[0] for z in parts])*36;nativeN=np.array(normals);expectN=np.concatenate([z[1] for z in parts]);assert nativeV.shape==expected.shape and np.max(abs(nativeV-expected))<.00015 and np.max(abs(nativeN-expectN))<1e-5 and tris==len(pos) and max(uvErrors)==0
 entry=dict(id=id,file=dst.name,slot=e['slot'],anchorNative=anchor.tolist(),sha256=sha(dst),bytes=len(raw),triangles=tris,uniqueNativeVertices=len(nativeV),textures=len(groupimgs),bspSha256='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0')
 entries.append(entry);records.append({**entry,'decodedNativePositionMaxError':float(np.max(abs(nativeV-expected))),'decodedNormalMaxError':float(np.max(abs(nativeN-expectN))),'nativeUVChecks':uvChecks,'nativeUVMaxQuantizedError':max(uvErrors),'materialIds':[src['materials'][k] for k in used],'embeddedTextureNames':texnames,'embeddedPaletteBytesExact':True,'parts':bp})
assert len({n for r in records for n in r['embeddedTextureNames']})==sum(r['textures'] for r in records)
manifest=dict(version=1,prototype=False,entries=entries);(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
proof=dict(status='native-from-evaluated-Blender-fit-pass',sourceBspSha256=entries[0]['bspSha256'],models=records,totalBytes=sum(x['bytes'] for x in entries),totalTriangles=sum(x['triangles'] for x in entries),nativeSlotScope='36/18/17 replace only old commode and two stock archive cabinet overlays; all native objects and physical story interactions preserved')
(O/'archive-kit-native.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
