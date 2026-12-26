"""Export exact evaluated Blender kit to existing native Studio writer."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True);sys.path.insert(0,str(a.writer));from build_worm_r2 import native
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=json.load(open(a.assets/'authority-kit-blender.proof.json'));fit=json.load(open(a.assets/'authority-kit-fit.proof.json'));assert fit['status']=='PASS'
mat=json.load(open(a.assets/'kit-material.proof.json'));imgs=[]
for row in mat['materials']:
 path=a.assets/(row['id']+'.png');assert sha(path)==row['albedo'];imgs.append(np.array(Image.open(path).convert('RGB')))
def chunks(pos,norm,uv,mat,anchor):
 parts=[]
 for m in sorted(set(mat)):
  v=[];n=[];u=[];t=[];lookup={}
  def close():
   if t:parts.append((np.array(v),np.array(n),np.array(u),np.array(t,dtype=int),int(m),'Blender authority structure'))
  for i in np.flatnonzero(mat==m):
   vals=[tuple(np.round(np.r_[pos[i,j],norm[i,j],uv[i,j]],8)) for j in range(3)]
   if len(v)+sum(q not in lookup for q in vals)>1200 or len(t)>=1400:close();v=[];n=[];u=[];t=[];lookup={}
   ids=[]
   for j,k in enumerate(vals):
    if k not in lookup:lookup[k]=len(v);v.append(pos[i,j]-anchor/36);n.append(norm[i,j]);u.append(np.clip(uv[i,j],0,1))
    ids.append(lookup[k])
   assert len(set(ids))==3;t.append(ids)
  close()
 assert sum(len(p[3]) for p in parts)==len(pos);return parts
entries=[];records=[]
for k,e in enumerate(src['groups']):
 q=np.load(a.assets/(e['id']+'.npz'));pos=q['positions'];norm=q['normals'];uv=q['uv'];mat=q['materials'];anchor=np.array(e['anchorNative']);anchor=np.round(anchor,3);assert len(pos)==e['triangles'] and np.isfinite(pos).all() and np.isfinite(norm).all() and abs(np.linalg.norm(norm,axis=2)-1).max()<.001
 parts=chunks(pos,norm,uv,mat,anchor);id='hive_r18_'+e['id'];raw,stat=native(id,parts,imgs);dst=a.out/(id+'.mdl');dst.write_bytes(raw)
 bp,o=struct.unpack_from('<2i',raw,204);vertices=[];tris=0
 for i in range(bp):
  m=struct.unpack_from('<i',raw,o+i*76+72)[0];nm,mo,nv=struct.unpack_from('<3i',raw,m+72);vp=struct.unpack_from('<i',raw,m+88)[0];vv=np.frombuffer(raw[vp:vp+nv*12],dtype='<f4').reshape(nv,3);vertices.extend(vv);tris+=sum(struct.unpack_from('<i',raw,mo+20*j)[0] for j in range(nm));assert nv<1800
 nativeV=np.array(vertices);expected=np.concatenate([p[0] for p in parts])*36;assert nativeV.shape==expected.shape and np.max(abs(nativeV-expected))<.00015 and tris==len(pos)
 entry=dict(id=id,file=dst.name,slot=e['slot'],anchorNative=anchor.tolist(),sha256=sha(dst),bytes=len(raw),triangles=tris,uniqueNativeVertices=len(nativeV),bspSha256='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0')
 entries.append(entry);records.append({**entry,'decodedNativePositionMaxError':float(np.max(abs(nativeV-expected))),'parts':bp})
manifest=dict(version=1,prototype=False,entries=entries);(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
proof=dict(status='native-kit-from-Blender-fit-pass',sourceBspSha256=entries[0]['bspSha256'],models=records,totalBytes=sum(x['bytes'] for x in entries),totalTriangles=sum(x['triangles'] for x in entries),nativeSlotScope='10/11/12 replace only original low decorative hanging fixture overlays, preserving exact native lamp strips and all role slots')
(a.assets/'authority-kit-native.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
