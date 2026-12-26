#!/usr/bin/env python3
"""Exact evaluated Blender rear geological surfaces to native Studio MDLs.
No generated geometry in this step. Verify each dense visual point within
its collision-expanded envelope and check decoded vertices/budget."""
import argparse,sys,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);p.add_argument('--bsp',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--shared-palette',action='store_true');a=p.parse_args();sys.path.insert(0,str(a.writer));import build_worm_r2;from build_worm_r2 import native
sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();B=BSP(a.bsp)
assert sha(a.bsp)=='d9b7b769581ec0e0946cbd37a5c141f5fe61074606277d03d6b36d4625eda33a'
if a.shared_palette:
 im=np.concatenate([np.array(Image.open(a.assets/(f'rear_geology_{i:02}.png')).convert('RGB')) for i in range(8)],axis=1)
 shared=Image.fromarray(im).quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=bytes((shared.getpalette() or [])+[0]*(768-len(shared.getpalette() or [])))
 palette_image=Image.new('P',(1,1));palette_image.putpalette(pal)
 def common_palette(rgb):
  q=Image.fromarray(rgb).quantize(palette=palette_image,dither=Image.Dither.NONE)
  return q.tobytes(),pal
 build_worm_r2.palette=common_palette
prov=json.loads((a.assets/'rear-material-provenance.json').read_text());source=json.loads((a.assets/'rear-blender-source.proof.json').read_text())
planes=np.array(B.planes,dtype=float);clip=np.array(B.clip,dtype=np.int32);nodes=np.array(B.nodes,dtype=np.int32);leaf=np.array(B.leaves,dtype=np.int32)[:,0]
def batch(pts,h):
 q=np.array(pts,dtype=float);n=np.full(len(q),B.models[0][9+h],dtype=np.int32);table=clip if h else nodes
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=table[n[ix]];pl=planes[cur[:,0]];dot=(pl[:,:3]*q[ix]).sum(1)-pl[:,3];n[ix]=np.where(dot>=0,cur[:,1],cur[:,2])
 return n if h else leaf[-n-1]
def chunks(pos,nrm,uv,anchor):
 parts=[];v=[];n=[];u=[];t=[];lookup={}
 def close():
  if t:parts.append((np.array(v),np.array(n),np.array(u),np.array(t,dtype=int),0,'Blender rear geology section'))
 for i in range(len(pos)):
  vals=[tuple(np.round(np.r_[pos[i,j],nrm[i,j],uv[i,j]],8)) for j in range(3)];new=sum(1 for vv in vals if vv not in lookup)
  if len(v)+new>1450 or len(t)>=1400:close();v=[];n=[];u=[];t=[];lookup={}
  ids=[]
  for j,key in enumerate(vals):
   if key not in lookup:lookup[key]=len(v);v.append(pos[i,j]-anchor/36);n.append(nrm[i,j]);u.append(np.clip(uv[i,j],0,1))
   ids.append(lookup[key])
  assert len(set(ids))==3;t.append(ids)
 close();assert sum(len(t) for *_,t,m,n in parts)==len(pos);return parts
def samples(pos):
 p=pos*36;res=[]
 for tri in p:
  L=max(np.linalg.norm(tri[(i+1)%3]-tri[i]) for i in range(3));n=max(2,int(math.ceil(L/6.0)));xy=np.array([(i/n,j/n) for i in range(n+1) for j in range(n+1-i)]);res.append(tri[0]+xy[:,0,None]*(tri[1]-tri[0])+xy[:,1,None]*(tri[2]-tri[0]));res.append(tri.mean(0)[None,:])
 return np.concatenate(res)
entries=[];proofs=[];dest=a.assets/'rear';dest.mkdir(exist_ok=True)
for i,s in enumerate(source['visibleModelGroups']):
 k=f'rear_geology_{i:02}';id='hive_arrakis_r13_'+k;anchor=np.array(s['anchorNative'],dtype=float);q=np.load(a.assets/(k+'.npz'));pos=q['positions'];nrm=q['normals'];uv=q['uv'];m=q['materials'];assert len(pos)==s['triangles']==len(nrm)==len(uv)==len(m) and np.all(m==0);assert np.isfinite(pos).all() and np.isfinite(nrm).all() and np.max(np.abs(np.linalg.norm(nrm,axis=2)-1))<.001 and uv.min()>=0 and uv.max()<=1
 cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);length=np.linalg.norm(cross,axis=1);assert length.min()>1e-9;dot=((cross/length[:,None])*nrm.mean(1)).sum(1);assert dot.min()>0
 pts=samples(pos);visible=batch(pts,0)==-1;proof=[]
 for h in (1,2,3):
  val=batch(pts,h);bad=np.flatnonzero(val!=-2);assert not len(bad),(k,h,len(bad),pts[bad[:8]].tolist(),val[bad[:8]].tolist());proof.append(dict(hull=h,denseSurfaceSamples=len(pts),empty=0))
 img=a.assets/(k+'.png');assert sha(img)==prov['segmentsHashes'][i]['albedo'];im=np.array(Image.open(img).convert('RGB'));assert im.shape==(512,512,3)
 parts=chunks(pos,nrm,uv,anchor);raw,stats=native(id,parts,[im]);out=dest/(id+'.mdl');out.write_bytes(raw);assert len(raw)<2*1024*1024
 n,o=struct.unpack_from('<2i',raw,204);nativePts=[];body=[]
 for j in range(n):
  mo=struct.unpack_from('<i',raw,o+j*76+72)[0];meshes,mso,nv=struct.unpack_from('<3i',raw,mo+72);po=struct.unpack_from('<i',raw,mo+88)[0];q=np.frombuffer(raw[po:po+nv*12],dtype='<f4').reshape(nv,3);nativePts.extend(q);nt=sum(struct.unpack_from('<i',raw,mso+l*20)[0] for l in range(meshes));assert nv<1800 and nt*3<16384;body.append(dict(vertices=nv,triangles=nt,emittedStripVertices=nt*3))
 expected=np.concatenate([t[0] for t in parts])*36;actual=np.array(nativePts);assert actual.shape==expected.shape and np.max(np.abs(actual-expected))<.0001;assert sum(t['triangles'] for t in body)==len(pos)
 lo=pos.reshape(-1,3).min(0)*36;hi=pos.reshape(-1,3).max(0)*36;assert np.max(np.abs(np.r_[lo-anchor,hi-anchor]))<270 and hi[1]<-1510
 e=dict(id=id,file=out.name,slot=8+i,anchorNative=anchor.tolist(),sha256=sha(out),bytes=len(raw),triangles=len(pos),uniqueNativeVertices=sum(x['vertices'] for x in body),bspSha256=sha(a.bsp));entries.append(e);proofs.append(dict(**e,nativeBounds=[lo.tolist(),hi.tolist()],sourceTriangleNormalsMinDot=float(dot.min()),decodedNativePositionMaxError=float(np.max(np.abs(actual-expected))),visibleHull0Samples=int(visible.sum()),denseSurfaceSamples=len(pts),surfaceInsideAllNativePlayerHulls=proof,bodyparts=body))
manifest=dict(version=1,prototype=False,entries=entries);(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');result=dict(status='native-rear-Blender-fit-pass',scope='Rear strip only; fixed ordinary native actor slots 8–15, no overlap existing 3 cast 0–2, worm16–27, rocks32–37, compound38–41, depot42–43, player47. No per-frame old static actor distance cutoff; model source and physical alignment verified.',sourceBspSha256=sha(a.bsp),models=proofs,totalBytes=sum(e['bytes'] for e in entries),totalTriangles=sum(e['triangles'] for e in entries),fixedCommandsPerFrame=8)
(a.assets/'rear-native-fit.proof.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='models'});print([(e['id'],e['triangles'],e['bytes'],e['uniqueNativeVertices']) for e in entries])
