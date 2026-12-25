#!/usr/bin/env python3
'''Compare old/new native BSP contents at exact source worm poses and rays from
real R2/R5 native observer points. Samples actual native MDL geometry through
rigid source scene transform. This is native offline occlusion, not actual art.'''
import argparse,sys,json,math,hashlib,struct
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('--helper',type=Path,required=True);p.add_argument('--poses',type=Path,required=True);p.add_argument('--worm',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--surface-only-all',action='store_true');a=p.parse_args();sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP
old,new=BSP(a.old),BSP(a.new);man=json.loads((a.worm/'manifest.json').read_text());poses=json.loads(a.poses.read_text());data={}
for m in man['models']:
 b=(a.worm/m['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==m['sha256'];i=lambda o:struct.unpack_from('<i',b,o)[0];v=lambda o:struct.unpack_from('<3f',b,o);parts=i(204);bp=i(208);points=[]
 for n in range(parts):
  mod=i(bp+n*76+72);nv=i(mod+80);points.extend(v(i(mod+88)+k*12) for k in range(nv))
 points=np.unique(np.array(points,dtype=np.float64),axis=0);# geometry directional extremes + deterministic subsample actual vertices
 ext=[]
 for dx in (-1,0,1):
  for dy in (-1,0,1):
   for dz in (-1,0,1):
    if dx or dy or dz:ext.append(np.argmax(points@np.array([dx,dy,dz])))
 idx=np.unique(np.r_[np.linspace(0,len(points)-1,65,dtype=int),ext]);data[m['id']]=points if a.surface_only_all else points[idx]

def batch(b,p):
 # Native hull0 nodes/planes, same branch sign as exact scalar query.
 pts=np.array(p,dtype=float);nodes=np.array(b.nodes,dtype=np.int32);planes=np.array(b.planes,dtype=float);leaf=np.array(b.leaves,dtype=np.int32)[:,0];n=np.full(len(pts),b.models[0][9],dtype=np.int32)
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=nodes[n[ix]];pl=planes[cur[:,0]];dot=(pl[:,:3]*pts[ix]).sum(1)-pl[:,3];n[ix]=np.where(dot>=0,cur[:,1],cur[:,2])
 return leaf[-n-1]
# Three actual safe observer base positions with native eye height;
# source camera uses current player eye, not a fictional free camera.
eyes=[(21.75,190.59,64.03),(-31.97,209.22,64.03),(0,187.2,64.03)]
point_samples=point_diff=visible=ray_samples=ray_changed=0;bad=[];ray_records=[];nseg=0
for scene in poses:
 for s in scene['segments']:
  nseg+=1;yaw=math.radians(s['yaw']);pitch=-math.radians(s['pitch']);f=np.array([math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch)]);l=np.array([-math.sin(yaw),math.cos(yaw),0]);u=np.array([-math.cos(yaw)*math.sin(pitch),-math.sin(yaw)*math.sin(pitch),math.cos(pitch)]);basis=np.array([f,l,u]);center=np.array([s['x'],s['y'],s['z']]);w=data[s['model']]@basis+center
  oldc,newc=batch(old,w),batch(new,w);mask=(oldc==-1)&(newc!=-1);point_samples+=len(w);point_diff+=int(mask.sum());visible+=int((oldc==-1).sum())
  if mask.any() and len(bad)<20:bad.append(dict(t=scene['t'],slot=s['slot'],type='surface',xyz=[x.tolist() for x in w[mask][:3]]))
  # Along rays to representative visible actual surface points (6 extremes + middle),
  # exclude points already occluded in old BSP; sample <=8 native units throughout.
  if a.surface_only_all:continue
  wi=w[oldc==-1];
  if not len(wi):continue
  sel=np.unique(np.r_[np.linspace(0,len(wi)-1,min(9,len(wi)),dtype=int),np.argmax(wi[:,2]),np.argmin(wi[:,2])]);targets=wi[sel]
  for eye in eyes:
   eye=np.array(eye);lens=np.linalg.norm(targets-eye,axis=1);rays=np.concatenate([np.linspace(eye,t,int(math.ceil(d/8))+1) for t,d in zip(targets,lens)]);oldr,newr=batch(old,rays),batch(new,rays);start=0
   for t,d in zip(targets,lens):
    count=int(math.ceil(d/8))+1;oc=oldr[start:start+count];nc=newr[start:start+count];start+=count
    if np.any(oc!=-1):continue
    ray_samples+=count;diff=int(np.sum(nc!=-1));ray_changed+=diff
    if diff and len(bad)<20:bad.append(dict(t=scene['t'],slot=s['slot'],type='old-clear-ray',eye=eye.tolist(),target=t.tolist(),newSolid=diff))
proof=dict(status='pass' if point_diff==ray_changed==0 else 'fail',oldBsp=hashlib.sha256(a.old.read_bytes()).hexdigest(),newBsp=hashlib.sha256(a.new.read_bytes()).hexdigest(),poseSamples=len(poses),segmentSamples=nseg,actualNativeModelSurfacePoints=point_samples,oldAirPoints=visible,newSolidSurfacePoints=point_diff,oldClearRaySamples=ray_samples,newOcclusionSamples=ray_changed,eyes=[] if a.surface_only_all else eyes,allUniqueNativeModelVertices=a.surface_only_all,bad=bad);a.out.write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2));assert point_diff==ray_changed==0
