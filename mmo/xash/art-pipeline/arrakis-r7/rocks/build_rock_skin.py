#!/usr/bin/env python3
'''Original detailed native static sandstone shell over exact proven V5 rock.
Collision BSP remains entirely unchanged; visual shell radial coverage and
native expanded player hull containment are verified separately. Prototype 1.
Source texture: project's exact R5 authored CC0-derived mineral albedo.'''
import argparse,hashlib,json,math,sys,re
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--r7-source',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);p.add_argument('--bsp-helper',type=Path,required=True);p.add_argument('--bsp',type=Path,required=True);p.add_argument('--texture',type=Path,required=True);p.add_argument('--source-photo',type=Path,required=True);p.add_argument('--region',type=int,required=True);a=p.parse_args();sys.path.insert(0,str(a.r7_source));from build_arrakis_r7 import BASES,cluster;sys.path.insert(0,str(a.writer));from build_worm_r2 import native,smooth_mesh;sys.path.insert(0,str(a.bsp_helper));from check_arrakis_r3_static import BSP
out=a.out;out.mkdir(parents=True,exist_ok=True);sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();assert sha(a.texture)=='508418077cd14aa722755fddc5c3cb128084172cf05c25f490e9a332d898303f' and sha(a.source_photo)=='ef6c74732c61974c5df7f0f7185e7d6a97308198bf10aec7a0e95e953a617d9e';rid=a.region;assert 0<=rid<len(BASES);x,z,w,h=BASES[rid];brushes,info=cluster(rid,x,z,w,h);assert len(brushes)==1
planes=[]
for line in brushes[0].splitlines()[1:-1]:
 v=np.array(re.findall(r'\( (-?\d+) (-?\d+) (-?\d+) \)',line),dtype=float);assert v.shape==(3,3);nn=np.cross(v[1]-v[0],v[2]-v[0]);nn/=np.linalg.norm(nn);planes.append(np.r_[-nn,-np.dot(nn,v[0])])
pp=np.array(planes);N=pp[:,:3];D=pp[:,3];center=np.array([x*36,-z*36,h*36*.38]);assert np.all(D-N@center>1);anchor=np.array([x*36,-z*36,math.ceil(info['nativeVisibleBounds'][1][2])+12]);half=(D-N@center)

def directions(theta,phi):return np.stack([np.sin(phi)*np.cos(theta),np.sin(phi)*np.sin(theta),np.cos(phi)],axis=-1)
def physical_t(d):
 dots=d@N.T;return np.min(np.where(dots>1e-8,half/np.maximum(dots,1e-8),np.inf),axis=-1)
def surface(d,extra=0):
 shape=d.shape;d=d.reshape(-1,3);dots=d@N.T;dist=np.where(dots>1e-8,half/np.maximum(dots,1e-8),1e9);t=dist.min(-1);base=center+d*t[:,None];m=(base-center)/36
 # Smooth near multi-plane corners while retaining a positive outer envelope.
 soft=1.6*np.log(np.exp(np.clip(-(dist-t[:,None])/1.6,-80,0)).sum(1));u,v,k=d.T;mx,my,mz=m.T
 seed=rid*.713;broad=2.3*np.sin(5.3*u+3.1*v+.7*k+seed)+1.8*np.cos(7.7*v-2.6*k+u-seed*1.7)+1.0*np.sin(11.9*u+7*v-3*k+seed*.5)
 strata=-1.9*np.exp(-((np.sin(2*math.pi*(mz/(.44+rid*.025)+(.08+.012*rid)*mx+.11*my+.07*np.sin(3*mx+my+seed))))/.22)**2)
 chips=1.35*np.sin(13*u+9*v+11*k+seed)*np.sin(7*u-13*v+5*k)+.8*np.cos(19*u+11*k-8*v-seed)
 off=np.clip(7.2+broad+strata+chips-soft+extra,5.0,12.2);q=center+d*(t+off)[:,None];return q.reshape(shape),off.reshape(shape[:-1])

def mesh(extra=0,L=56,R=28):
 pts=[];uv=[];tris=[]
 for i in range(1,R):
  phi=np.pi*i/R
  for j in range(L+1):
   t=(j%L)*2*np.pi/L;d=directions(np.array(t),np.array(phi));q,_=surface(d,extra);pts.append(q);uv.append((j/L,1-i/R))
 for i in range(R-2):
  for j in range(L):
   v=i*(L+1)+j;w=v+L+1;tris.extend([(v,w,v+1),(v+1,w,w+1)])
 top,_=surface(np.array([0.,0.,1.]),extra);bot,_=surface(np.array([0.,0.,-1.]),extra)
 for j in range(L):
  i=len(pts);pts.append(top);uv.append(((j+.5)/L,1));tris.append((i,j,j+1));i=len(pts);pts.append(bot);uv.append(((j+.5)/L,0));k=(R-2)*(L+1)+j;tris.append((i,k+1,k))
 pts=np.array(pts);tri=np.array(tris);# orient outward via relative centroid dot normal
 n=np.cross(pts[tri[:,1]]-pts[tri[:,0]],pts[tri[:,2]]-pts[tri[:,0]]);c=pts[tri].mean(1)-center;flip=(n*c).sum(1)<0;tri[flip]=tri[flip][:,::-1]
 assert np.min(np.linalg.norm(np.cross(pts[tri[:,1]]-pts[tri[:,0]],pts[tri[:,2]]-pts[tri[:,0]]),axis=1))>1e-5
 return pts,np.array(uv),tri,L,R

def ray_mesh(dirs,pts,tri,return_faces=False):
 # Direct exact Möller-Trumbore ray intersections with actual model triangles.
 v0=pts[tri[:,0]]-center;e1=pts[tri[:,1]]-pts[tri[:,0]];e2=pts[tri[:,2]]-pts[tri[:,0]];v=-v0;q=np.cross(v,e1);results=[];hits=[]
 for st in range(0,len(dirs),64):
  d=dirs[st:st+64];h=np.cross(d[:,None,:],e2[None,:,:]);det=(e1[None,:,:]*h).sum(2);safe=np.where(np.abs(det)>1e-9,det,1);u=(v[None,:,:]*h).sum(2)/safe;vv=(d[:,None,:]*q[None,:,:]).sum(2)/safe;t=np.sum(e2*q,axis=1)[None,:]/safe;ok=(abs(det)>1e-9)&(u>=-1e-7)&(vv>=-1e-7)&(u+vv<=1+1e-7)&(t>0);dist=np.where(ok,t,np.inf);results.extend(np.min(dist,axis=1));hits.extend(np.argmin(dist,axis=1))
 return (np.array(results),np.array(hits)) if return_faces else np.array(results)

def make_dirs():
 # Wide dense directions, exact physical polyhedron vertices and facet centers.
 from scipy.spatial import HalfspaceIntersection,ConvexHull
 verts=HalfspaceIntersection(np.c_[N,-D],center).intersections;h=ConvexHull(verts);t=np.linspace(0,2*np.pi,144,endpoint=False);f=np.linspace(.015,np.pi-.015,72);tt,ff=np.meshgrid(t,f);d=directions(tt,ff).reshape(-1,3);r=np.r_[verts-center,verts[h.simplices].mean(1)-center];r/=np.linalg.norm(r,axis=1)[:,None];return np.r_[d,r,np.array([[0,0,1],[0,0,-1]])]

def sample_texture(p,normal):
 # R5 authored original graded mineral material plus the exact verified CC0
 # worn-rock source photograph already used by R5. No new external asset.
 img=np.array(Image.open(a.texture).convert('RGB'),dtype=float);photo=np.array(Image.open(a.source_photo).convert('RGB'),dtype=float)
 lum=lambda c:c@np.array([.2126,.7152,.0722]);pl=lum(photo);mid=np.median(pl);spread=np.quantile(pl,.9)-np.quantile(pl,.1)
 m=(p-center)/36;xx,yy,zz=m[...,0],m[...,1],m[...,2];seed=rid*.713
 def tex(image,u,v):
  H,W=image.shape[:2];U=(u%1)*W;V=(v%1)*H;ix=np.floor(U).astype(int)%W;iy=np.floor(V).astype(int)%H;fx=U-np.floor(U);fy=V-np.floor(V);return (image[iy,ix]*(1-fx)[...,None]+image[iy,(ix+1)%W]*fx[...,None])*(1-fy)[...,None]+(image[(iy+1)%H,ix]*(1-fx)[...,None]+image[(iy+1)%H,(ix+1)%W]*fx[...,None])*fy[...,None]
 def triplanar(image,scale,shift):
  weights=np.abs(normal)**3;weights/=np.maximum(weights.sum(-1,keepdims=True),1e-8);return tex(image,yy/scale+shift,zz/scale+.31)*weights[...,0,None]+tex(image,xx/scale+.42,zz/scale+.13+shift)*weights[...,1,None]+tex(image,xx/scale+.22+shift,yy/scale+.63)*weights[...,2,None]
 c=triplanar(img,1.10+.035*rid,.17+seed);fine=np.clip((lum(triplanar(photo,.64+.027*rid,.3+seed))-mid)/max(10,spread),-1.6,1.6);c+=fine[...,None]*np.array([18,16,13])
 # Irregular sediment strata with discontinuous eroded dark fissures and broad
 # pale/dark mineral transitions, at world-scale, differing by rock seed.
 phase=2*np.pi*(zz/(.48+.026*rid)+(.11+.013*rid)*xx+.12*yy+.10*np.sin(3*xx+yy+seed)+.065*np.sin(7*yy+2*xx));band=11*np.sin(phase)+5*np.sin(phase*.47+.6*np.sin(xx-yy+seed));mask=.45+.55*np.sin(xx*2+yy+seed)**2;crevice=np.exp(-((np.sin(phase))/.12)**2)*mask*19
 c+=(band-crevice)[...,None]*np.array([1,.88,.72]);
 # Two nonperiodic crossing weathered fracture planes, warm mineral edge on
 # one side. The lines die out in coarse local patches, never global grid.
 for j in range(2):
  dd=zz-(.18+j*.72+.10*np.sin(seed+j)) + (.19-.31*j)*xx+(.09+.12*j)*yy+.045*np.sin(4*xx+2*yy+seed);weight=.30+.70*np.sin(1.7*xx+2.8*yy+j)**2;cr=np.exp(-(dd/.038)**2)*weight*20;ve=np.exp(-((dd-.050)/.034)**2)*weight*12;c+=(-cr+ve)[...,None]*np.array([1,.86,.66])
 c+=((normal[...,2]*.5+.5)*7-3)[...,None]*np.array([1,.90,.70]);return np.uint8(np.clip(c,0,255))

def bake(extra):
 # Four material quadrants with exact shared-pixel boundaries; effective
 # lateral 2048 texels, 512 vertical, native supported 512x512 textures.
 S=512;imgs=[]
 for patch in range(4):
  theta,phi=np.meshgrid(np.linspace(patch*np.pi/2,(patch+1)*np.pi/2,S),np.linspace(.00001,np.pi-.00001,S));d=directions(theta,phi);p,_=surface(d,extra)
  eps=1e-4;px,_=surface(directions(theta+eps,phi),extra);mx,_=surface(directions(theta-eps,phi),extra);py,_=surface(directions(theta,phi+eps),extra);my,_=surface(directions(theta,phi-eps),extra);n=np.cross(py-my,px-mx);n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-8);n=np.where(((n*d).sum(-1)<0)[...,None],-n,n);imgs.append(sample_texture(p,n))
 # Native clamps UV at texture edges; exact identical boundary texels and
 # pole row prevent visible seam from color mismatch. Quantization uses a
 # shared palette below, preserving identical RGB at shared edges.
 for j in range(4):
  k=(j+1)%4;edge=((imgs[j][:,-1].astype(int)+imgs[k][:,0].astype(int))//2).astype('uint8');imgs[j][:,-1]=edge;imgs[k][:,0]=edge
 for row in (0,-1):
  v=np.mean(np.concatenate([im[row] for im in imgs],axis=0),axis=0).astype('uint8')
  for im in imgs:im[row]=v
 # Shared 256-color palette in source, then native writer quantizes per patch.
 # All patches re-gridded to same exact colors, preserving endpoints even if
 # native quantizer picks independent index ordering.
 joined=Image.fromarray(np.concatenate(imgs,axis=1));pal=joined.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);rgb=np.array(pal.convert('RGB'));return [rgb[:,i*S:(i+1)*S].copy() for i in range(4)]

DENSE=make_dirs();pts,uv,tri,L,R=mesh();gaps=ray_mesh(DENSE,pts,tri)-physical_t(DENSE);assert np.isfinite(gaps).all();extra=0.0
if gaps.min()<.25:
 extra=min(4.0,.4-gaps.min());pts,uv,tri,L,R=mesh(extra);gaps=ray_mesh(DENSE,pts,tri)-physical_t(DENSE)
if gaps.min()<.05:
 pts,uv,tri,L,R=mesh(extra,64,30);gaps=ray_mesh(DENSE,pts,tri)-physical_t(DENSE)
if gaps.min()<.05:
 pts,uv,tri,L,R=mesh(extra,72,34);gaps=ray_mesh(DENSE,pts,tri)-physical_t(DENSE)
# Exact local repair only where source convex corner coverage still undercuts
# despite tessellation. Keep seam/pole duplicate vertices moving together.
repairs=0
for _ in range(4):
 if gaps.min()>=.05:break
 tt,hit=ray_mesh(DENSE,pts,tri,True);gaps=tt-physical_t(DENSE);_,groups=np.unique(np.round(pts,6),axis=0,return_inverse=True);amount=np.zeros(groups.max()+1)
 for j in np.flatnonzero(gaps<.12):
  delta=(.35-gaps[j])*1.15
  for vi in tri[hit[j]]:amount[groups[vi]]=max(amount[groups[vi]],delta)
 radial=pts-center;radial/=np.linalg.norm(radial,axis=1)[:,None];pts+=radial*amount[groups,None];repairs+=int(np.sum(amount>0));gaps=ray_mesh(DENSE,pts,tri)-physical_t(DENSE)
assert np.isfinite(gaps).all() and gaps.min()>=.05 and gaps.max()<=14.0,(gaps.min(),gaps.max(),extra,repairs)
# Entire model surface lies in exact proven actual native expanded player
# hulls, so the camera/player center cannot enter decorative shell. Sample
# vertices, triangle centroids and edge midpoints; no hidden giant surface.
b=BSP(a.bsp);surface_points=np.r_[pts,pts[tri].mean(1),(pts[tri[:,0]]+pts[tri[:,1]])/2,(pts[tri[:,1]]+pts[tri[:,2]])/2,(pts[tri[:,2]]+pts[tri[:,0]])/2];collision=[]
for hull in (1,2,3):
 misses=[q.tolist() for q in surface_points if b.contents(q,hull)==-1];collision.append(dict(hull=hull,samples=len(surface_points),empty=len(misses),examples=misses[:4]))
assert all(x['empty']==0 for x in collision),collision
# Smooth normals, including spherical UV seam pairs and poles. Model writer
# native rigid single bone, all geometry local to high anchor for actual light.
mesh0=smooth_mesh((pts-anchor)/36,uv,tri,0,'layered sandstone skin');p0,n0,uv0,t0,mat,name=mesh0
for i in range(R-1):
 a0=i*(L+1);b0=a0+L;vv=n0[a0]+n0[b0];vv/=np.linalg.norm(vv);n0[a0]=n0[b0]=vv
for k in (0,1):
 ids=np.arange((R-1)*(L+1)+k,len(n0),2);nn=n0[ids].sum(0);nn/=np.linalg.norm(nn);n0[ids]=nn
imgs=bake(extra);name=f'hive_arrakis_r7_rock_{rid:02d}';parts=[]
for patch,im in enumerate(imgs):
 Image.fromarray(im).save(out/f'rock_{rid:02d}_albedo_{patch}.png');mask=np.minimum(3,np.floor(np.mean(uv0[t0,0],axis=1)*4).astype(int))==patch;tt=t0[mask];ids,idx=np.unique(tt,return_inverse=True);uvp=uv0[ids].copy();uvp[:,0]=np.clip(uvp[:,0]*4-patch,0,1);parts.append((p0[ids],n0[ids],uvp,idx.reshape(-1,3),patch,f'layered sandstone quadrant {patch}'))
raw,stats=native(name,parts,imgs);path=out/(name+'.mdl');path.write_bytes(raw);np.savez_compressed(out/f'rock_{rid:02d}_mesh.npz',worldVertices=pts,triangles=tri,uv=uv,anchor=anchor,physicalPlanes=pp)
proof=dict(status='offline-native-rock-visual-skin-pass',scope='Original detailed region-specific native static visual skin over exact proven V5 collision and baked shadow. Actual art pending.',bspSha256=sha(a.bsp),sourceTextureSha256=sha(a.texture),sourcePhotoSha256=sha(a.source_photo),region=rid,anchorNative=anchor.tolist(),nativePhysicsBounds=info['nativeVisibleBounds'],skinBoundsNative=[pts.min(0).tolist(),pts.max(0).tolist()],triangles=len(tri),vertices=len(pts),emittedStripVertices=len(tri)*3,rayCoverage=dict(samples=len(DENSE),minGapNative=float(gaps.min()),maxGapNative=float(gaps.max()),extraOffsetNative=float(extra),localCornerRepairGroups=repairs),surfaceInsideNativeCollision=collision,modelSha256=sha(path),bytes=len(raw),textureSize=[512,512],textureQuadrants=4,materialStats=stats);(out/f'rock_{rid:02d}_proof.json').write_text(json.dumps(proof,indent=2));(out/f'rock_{rid:02d}_entry.json').write_text(json.dumps(dict(id=name,file=path.name,slot=10+rid,anchorNative=anchor.tolist(),sha256=sha(path),bytes=len(raw),triangles=len(tri),vertices=len(pts),bspSha256=proof['bspSha256']),indent=2)+'\n');print(json.dumps(proof,indent=2))
