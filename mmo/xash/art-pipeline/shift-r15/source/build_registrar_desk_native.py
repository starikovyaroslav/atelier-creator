import sys,struct,json,hashlib,argparse
from pathlib import Path
import numpy as np
from PIL import Image
parser=argparse.ArgumentParser();parser.add_argument('--writer',type=Path,default=Path('../arrakis-r2/v33-source-commit/mmo/xash/art-pipeline/arrakis-r2'));parser.add_argument('--out',type=Path,default=Path('desk'));args=parser.parse_args();sys.path.insert(0,str(args.writer.resolve()))
from build_worm_r2 import native
out=args.out;q=np.load(out/'registrar_desk.npz');pos=q['positions'];norm=q['normals'];uv=q['uv'];mat=q['materials'];anchor=np.array([0,10.8,46.8])
def chunks(pos,norm,uv,mat,anchor):
 parts=[]
 for m in sorted(set(mat)):
  v=[];n=[];u=[];t=[];lookup={}
  def close():
   if t:parts.append((np.array(v),np.array(n),np.array(u),np.array(t,dtype=int),int(m),'Blender service kit'))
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

names=['iron','bronze','dark','sign','paper'];imgs=[np.array(Image.open(out/(n+'.png')).convert('RGB')) for n in names]
parts=chunks(pos,norm,uv,mat,anchor);raw,stat=native('shift_hero_clerk',parts,imgs);raw=bytearray(raw)
# Preserve fullbright readability from the existing hero signage flag; only
# the original sign texture gets it, no emissive desk/body/paper.
ti=struct.unpack_from('<i',raw,184)[0];struct.pack_into('<i',raw,ti+80*3+64,4)
raw=bytes(raw);dst=out/'shift_hero_clerk.mdl';dst.write_bytes(raw)
bp,o=struct.unpack_from('<2i',raw,204);vertices=[];tris=0
for i in range(bp):
 m=struct.unpack_from('<i',raw,o+i*76+72)[0];nm,mo,nv=struct.unpack_from('<3i',raw,m+72);vp=struct.unpack_from('<i',raw,m+88)[0];vertices.extend(np.frombuffer(raw[vp:vp+nv*12],dtype='<f4').reshape(nv,3));tris+=sum(struct.unpack_from('<i',raw,mo+20*j)[0] for j in range(nm))
expected=np.concatenate([p[0] for p in parts])*36;assert np.max(abs(np.array(vertices)-expected))<.00015 and tris==len(pos) and tris<=1600 and len(raw)<1048576
proof=dict(status='Blender-native-registrar-desk-pass',sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),triangles=tris,anchor=[0,1.3,-.3],nativeBounds=stat['boundsMeters'],nativeDecodedMaxError=float(np.max(abs(np.array(vertices)-expected))),textureFullbrightScope='sign only',existingHeroEnvelope=True)
(out/'native.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
