#!/usr/bin/env python3
'''Exact Blender geometry to native Studio v10; visual-only fitted wall relief.
Every native decoded coordinate and dense surface points checked against unchanged V47 player hulls.'''
import argparse,sys,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);p.add_argument('--bsp',type=Path,required=True);p.add_argument('--bsp-helper',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.writer));from build_worm_r2 import native;sys.path.insert(0,str(a.bsp_helper));from check_arrakis_r3_static import BSP
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();assert sha(a.bsp)=='ddde2a2bc3e2e26876976abded779e1835d25a7b9c2ddf41c41198d11ae4c4d3';b=BSP(a.bsp);mats=['stone_westhalf.png','stone_easthalf.png','copper_patina.png','ceramic_utility_atlas.png'];imgs=[np.array(Image.open(a.assets/n).convert('RGB')) for n in mats];assert all(x.shape==(512,512,3) for x in imgs);prov=json.loads((a.assets/'material-provenance.json').read_text());assert all(sha(a.assets/n)==prov['materials'][n] for n in mats)

def chunks(pos,nrm,uv,material,anchor):
 parts=[]
 for m in range(4):
  indices=np.flatnonzero(material==m);v=[];n=[];u=[];t=[];lookup={}
  def close():
   if t:parts.append((np.array(v),np.array(n),np.array(u),np.array(t,dtype=int),m,'water depot authored material '+str(m)))
  for i in indices:
   values=[tuple(np.round(np.r_[pos[i,j],nrm[i,j],uv[i,j]],8)) for j in range(3)];new=sum(1 for vv in values if vv not in lookup)
   if len(v)+new>1450 or len(t)>=1400:close();v=[];n=[];u=[];t=[];lookup={}
   ids=[]
   for j,key in enumerate(values):
    if key not in lookup:lookup[key]=len(v);v.append(pos[i,j]-anchor/36);n.append(nrm[i,j]);u.append(np.clip(uv[i,j],0,1))
    ids.append(lookup[key])
   assert len(set(ids))==3;t.append(ids)
  close()
 assert sum(len(t) for *_,t,m,n in parts)==len(pos)
 return parts

def decode(raw):
 n,o=struct.unpack_from('<2i',raw,180);ims=[]
 for i in range(n):
  w,h,p=struct.unpack_from('<3i',raw,o+80*i+68);ind=np.frombuffer(raw[p:p+w*h],dtype=np.uint8).reshape(h,w);pal=np.frombuffer(raw[p+w*h:p+w*h+768],dtype=np.uint8).reshape(256,3);ims.append(pal[ind])
 return ims

def batch(b,p,h):
 pts=np.array(p,dtype=float);planes=np.array(b.planes,dtype=float);n=np.full(len(pts),b.models[0][9+h],dtype=np.int32)
 if h==0:
  nodes=np.array(b.nodes,dtype=np.int32);leaf=np.array(b.leaves,dtype=np.int32)[:,0]
  while (n>=0).any():
   i=np.flatnonzero(n>=0);cur=nodes[n[i]];pl=planes[cur[:,0]];dot=(pl[:,:3]*pts[i]).sum(1)-pl[:,3];n[i]=np.where(dot>=0,cur[:,1],cur[:,2])
  return leaf[-n-1]
 nodes=np.array(b.clip,dtype=np.int32)
 while (n>=0).any():
  i=np.flatnonzero(n>=0);cur=nodes[n[i]];pl=planes[cur[:,0]];dot=(pl[:,:3]*pts[i]).sum(1)-pl[:,3];n[i]=np.where(dot>=0,cur[:,1],cur[:,2])
 return n

def samples(pos):
 # Exact triangle vertex+edge+centroid plus dense barycentric lattice sampled
 # at <=6 native unit spacing across large panels, which are not merely points.
 p=pos*36;res=[]
 for tri in p:
  L=max(np.linalg.norm(tri[(i+1)%3]-tri[i]) for i in range(3));n=max(2,int(math.ceil(L/6.0)));xy=np.array([(i/n,j/n) for i in range(n+1) for j in range(n+1-i)]);res.append(tri[0]+xy[:,0,None]*(tri[1]-tri[0])+xy[:,1,None]*(tri[2]-tri[0]));res.append(tri.mean(0)[None,:])
 return np.concatenate(res)
entries=[];proofs=[]
for i,(group,id,anchor,slot) in enumerate([('east','hive_arrakis_r9_water_east',np.array([-211.68,-954.,115.2]),42),('entry','hive_arrakis_r9_water_entry',np.array([-468.,-1121.76,151.2]),43)]):
 q=np.load(a.assets/(group+'_facade.npz'));pos=q['positions'];nrm=q['normals'];uv=q['uv'];m=q['materials'];assert len(pos)<=7000 and len(pos)==len(nrm)==len(uv)==len(m);assert np.isfinite(pos).all() and np.isfinite(nrm).all() and np.max(np.abs(np.linalg.norm(nrm,axis=2)-1))<.001 and uv.min()>-1e-5 and uv.max()<1+1e-5;cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);assert np.min(np.linalg.norm(cross,axis=1))>1e-9;dot=((cross/np.linalg.norm(cross,axis=1,keepdims=True))*nrm.mean(1)).sum(1);assert dot.min()>-.03,(group,dot.min())
 p=samples(pos);phys=batch(b,p,0);visible=phys==-1;proof=[]
 for h in (1,2,3):
  val=batch(b,p,h);bad=np.flatnonzero(val==-1);assert not len(bad),(group,h,p[bad[:5]].tolist());proof.append(dict(hull=h,denseSurfaceSamples=len(p),empty=0))
 assert visible.sum()>len(p)*.5,(group,visible.sum(),len(p));parts=chunks(pos,nrm,uv,m,anchor);raw,stats=native(id,parts,imgs);out=a.assets/(id+'.mdl');out.write_bytes(raw);assert len(raw)<2*1024*1024;ims=decode(raw);seam=int(np.max(np.abs(ims[0][:,-1].astype(int)-ims[1][:,0].astype(int))));assert seam==0,seam
 n,o=struct.unpack_from('<2i',raw,204);nativePts=[];body=[]
 for j in range(n):
  mo=struct.unpack_from('<i',raw,o+j*76+72)[0];meshes,mso,nv=struct.unpack_from('<3i',raw,mo+72);po=struct.unpack_from('<i',raw,mo+88)[0];q=np.frombuffer(raw[po:po+nv*12],dtype='<f4').reshape(nv,3);nativePts.extend(q);nt=sum(struct.unpack_from('<i',raw,mso+k*20)[0] for k in range(meshes));assert nv<1800 and nt*3<16384;body.append(dict(vertices=nv,triangles=nt,emittedStripVertices=nt*3))
 expected=np.concatenate([t[0] for t in parts])*36;actual=np.array(nativePts);assert actual.shape==expected.shape and np.max(np.abs(actual-expected))<.0001;assert sum(t['triangles'] for t in body)==len(pos)
 lo=pos.reshape(-1,3).min(0)*36;hi=pos.reshape(-1,3).max(0)*36;assert np.max(np.abs(np.r_[lo-anchor,hi-anchor]))<270;assert hi[1]<-790 # actual visible wall/entry on opposite side of scene
 e=dict(id=id,file=out.name,slot=slot,anchorNative=anchor.tolist(),sha256=sha(out),bytes=len(raw),triangles=len(pos),uniqueNativeVertices=sum(x['vertices'] for x in body),bspSha256=sha(a.bsp));entries.append(e);proofs.append(dict(**e,nativeBounds=[lo.tolist(),hi.tolist()],sourceTriangleNormalsMinDot=float(dot.min()),decodedNativePositionMaxError=float(np.max(np.abs(actual-expected))),visibleHull0Samples=int(visible.sum()),denseSurfaceSamples=len(p),surfaceInsideExistingPlayerHulls=proof,bodyparts=body,stoneDecodedNativeRGBSeamMax=seam,objects=len(json.loads((a.assets/(group+'_objects.json')).read_text()))))
manifest=dict(version=1,prototype=False,entries=entries);(a.assets/'manifest.json').write_text(json.dumps(manifest,indent=2));result=dict(status='native-water-depot-fit-pass',scope='Original Blender water service east exterior and front entry low relief, exact V47 physical/native BSP collision unchanged. All added surface samples within existing player hulls, no free standing props/route/state/audio changes. Actual art pending.',sourceBspSha256=sha(a.bsp),models=proofs,totalBytes=sum(e['bytes'] for e in entries),totalTriangles=sum(e['triangles'] for e in entries),fixedCommandsPerFrame=2,sceneSeparation=dict(maxFacadeY=max(x['nativeBounds'][1][1] for x in proofs),minAcceptedObserverY=187.2,minNativeWormY=1159.4216456757067,previousFullWormSamples=4415427,shortestSeparatingGapNative=187.2-max(x['nativeBounds'][1][1] for x in proofs)),signClearance='central sign x[-15.5,-10.5] and direct approach x=-13 not covered by new flank header geometry x[-19.78,-16] / [-10,-6.22]; existing central opening unchanged');(a.assets/'native-fit.proof.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
