#!/usr/bin/env python3
"""Exact evaluated Blender compound meshes → native Studio models, no
procedural 3D authoring here. Dense player-hull fit, native decoded geometry,
material hashes, render budget and full-worm separating bound."""
import argparse,sys,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);p.add_argument('--base-bsp',type=Path,required=True);p.add_argument('--bsp',type=Path,required=True);p.add_argument('--bsp-helper',type=Path,required=True);p.add_argument('--scene-proof',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.writer));from build_worm_r2 import native
sys.path.insert(0,str(a.bsp_helper));from check_arrakis_r3_static import BSP
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();base,b=BSP(a.base_bsp),BSP(a.bsp);assert sha(a.base_bsp)=='ddde2a2bc3e2e26876976abded779e1835d25a7b9c2ddf41c41198d11ae4c4d3'
mats=['stone_field','stone_tower','copper','utility'];imgs=[np.array(Image.open(a.assets/(n+'.png')).convert('RGB')) for n in mats];assert all(x.shape==(512,512,3) for x in imgs);prov=json.loads((a.assets/'material-provenance.json').read_text());assert all(sha(a.assets/(n+'.png'))==prov['materials'][n]['albedo'] for n in mats)
def chunks(pos,nrm,uv,material,anchor):
 parts=[]
 for m in range(4):
  indices=np.flatnonzero(material==m);v=[];n=[];u=[];t=[];lookup={}
  def close():
   if t:parts.append((np.array(v),np.array(n),np.array(u),np.array(t,dtype=int),m,'Blender compound material '+str(m)))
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
 p=pos*36;res=[]
 for tri in p:
  L=max(np.linalg.norm(tri[(i+1)%3]-tri[i]) for i in range(3));n=max(2,int(math.ceil(L/6.0)));xy=np.array([(i/n,j/n) for i in range(n+1) for j in range(n+1-i)]);res.append(tri[0]+xy[:,0,None]*(tri[1]-tri[0])+xy[:,1,None]*(tri[2]-tri[0]));res.append(tri.mean(0)[None,:])
 return np.concatenate(res)
scene=json.loads(a.scene_proof.read_text());maxRay=max(scene['stationRayMaxXByY'].values());assert scene['actualNativeWormVertices']==4415427 and scene['poseSamples']==621
entries=[];proofs=[]
for i,(group,anchor,slot) in enumerate([('roof_main',[832,568,255],38),('roof_secondary',[704,568,218],39),('wall_west',[535,522,90],40),('wall_east_entry',[738,522,90],41)]):
 id='hive_arrakis_r11_'+group;anchor=np.array(anchor,dtype=float);q=np.load(a.assets/(group+'.npz'));pos=q['positions'];nrm=q['normals'];uv=q['uv'];m=q['materials'];assert len(pos)<=7000 and len(pos)==len(nrm)==len(uv)==len(m);assert np.isfinite(pos).all() and np.isfinite(nrm).all() and np.max(np.abs(np.linalg.norm(nrm,axis=2)-1))<.001 and uv.min()>-1e-5 and uv.max()<1+1e-5;cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);assert np.min(np.linalg.norm(cross,axis=1))>1e-9;dot=((cross/np.linalg.norm(cross,axis=1,keepdims=True))*nrm.mean(1)).sum(1);assert dot.min()>-.03,(group,dot.min())
 p=samples(pos);phys=batch(b,p,0);visible=phys==-1;proof=[]
 for h in (1,2,3):
  val=batch(b,p,h);bad=np.flatnonzero(val==-1)
  if len(bad):print('FAIL surface',group,h,len(bad),p[bad[:8]].tolist(),flush=True)
  assert not len(bad),(group,h,len(bad),p[bad[:5]].tolist())
  if not group.startswith('roof'):assert np.array_equal(val,batch(base,p,h))
  proof.append(dict(hull=h,denseSurfaceSamples=len(p),empty=0))
 assert visible.sum()>len(p)*.5,(group,visible.sum(),len(p));parts=chunks(pos,nrm,uv,m,anchor);raw,stats=native(id,parts,imgs);out=a.assets/(id+'.mdl');out.write_bytes(raw);assert len(raw)<2*1024*1024
 n,o=struct.unpack_from('<2i',raw,204);nativePts=[];body=[]
 for j in range(n):
  mo=struct.unpack_from('<i',raw,o+j*76+72)[0];meshes,mso,nv=struct.unpack_from('<3i',raw,mo+72);po=struct.unpack_from('<i',raw,mo+88)[0];q=np.frombuffer(raw[po:po+nv*12],dtype='<f4').reshape(nv,3);nativePts.extend(q);nt=sum(struct.unpack_from('<i',raw,mso+k*20)[0] for k in range(meshes));assert nv<1800 and nt*3<16384;body.append(dict(vertices=nv,triangles=nt,emittedStripVertices=nt*3))
 expected=np.concatenate([t[0] for t in parts])*36;actual=np.array(nativePts);assert actual.shape==expected.shape and np.max(np.abs(actual-expected))<.0001;assert sum(t['triangles'] for t in body)==len(pos)
 lo=pos.reshape(-1,3).min(0)*36;hi=pos.reshape(-1,3).max(0)*36;assert np.max(np.abs(np.r_[lo-anchor,hi-anchor]))<270;assert hi[1]<660 and lo[0]>maxRay+150
 e=dict(id=id,file=out.name,slot=slot,anchorNative=anchor.tolist(),sha256=sha(out),bytes=len(raw),triangles=len(pos),uniqueNativeVertices=sum(x['vertices'] for x in body),bspSha256=sha(a.bsp));entries.append(e);proofs.append(dict(**e,nativeBounds=[lo.tolist(),hi.tolist()],sourceTriangleNormalsMinDot=float(dot.min()),decodedNativePositionMaxError=float(np.max(np.abs(actual-expected))),visibleHull0Samples=int(visible.sum()),denseSurfaceSamples=len(p),surfaceInsideExistingOrNewRoofPlayerHulls=proof,bodyparts=body,objects=len(json.loads((a.assets/(group+'_objects.json')).read_text()))))
manifest=dict(version=1,prototype=False,entries=entries);(a.assets/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');result=dict(status='native-compound-blender-fit-pass',scope='Original Blender station facades and rooftop collector, exact native visual BSP preserved, roof-only modeled clip hulls. All dense model surface samples within existing player hulls or new rooftop collision, no free standing ghost ground props, routes untouched. Actual pending.',sourceBaseBspSha256=sha(a.base_bsp),sourceBspSha256=sha(a.bsp),models=proofs,totalBytes=sum(e['bytes'] for e in entries),totalTriangles=sum(e['triangles'] for e in entries),fixedCommandsPerFrame=4,sceneSeparation=dict(maxCompoundY=max(x['nativeBounds'][1][1] for x in proofs),minCompoundX=min(x['nativeBounds'][0][0] for x in proofs),maxAllWormRayXAtY660=maxRay,minimumSeparatedXNative=min(x['nativeBounds'][0][0] for x in proofs)-maxRay,allWormVertices=scene['actualNativeWormVertices'],poseSamples=scene['poseSamples']),signClearance='central station existing sign x648–828, y388, z142–177; new front fascia only x<=622.8 or x>=853.2, entry endcaps remain x15–16 and25–26.')
(a.assets/'native-fit.proof.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='models'});print([(e['id'],e['triangles'],e['bytes'],e['uniqueNativeVertices']) for e in entries])
