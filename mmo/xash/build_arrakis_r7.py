#!/usr/bin/env python3
'''Original accessible flank rock physical meshes, replacing six old stepped
box piles only. Every visible convex brush participates in real native collision;
no ghost detail. Exact V44/R6 other physical/detail/light/material source retained.'''
import argparse,hashlib,json,math,shutil,subprocess
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from build_arrakis_r3 import box,point,tri_prism
BASES=[(-38,24,5,4),(-37,5,6,5),(-38,-14,5,6),(37,22,5,4),(37,1,6,5),(36,-17,7,6)]
BASE_MAP_SHA='0166b2f9044056844520a38a44f93310a5846b7fa83bb62924436810a9e91b3c';BASE_WAD_SHA='aefc5b73c508af53e794b47200ef89d34579942497ff7c7a3cffad51a90e5402'

def old_boxes(x,z,w,h):
 layers=[([x-w/2,x+w/2],[z-3,z+3],[0,h*.46]),([x-w*.37,x+w*.40],[z-2,z+2],[h*.46,h*.78]),([x-w*.21,x+w*.27],[z-1.3,z+1.3],[h*.78,h])]
 return [box(point(a[0],b[1],c[0]),point(a[1],b[0],c[1]),'AR_ROCK').replace('AR_ROCK 0 0 0 1 1','AR_ROCK 0 0 0 .70 .70') for a,b,c in layers]

def old_ghost_skirts(x,z,w,h):
 # Exact R3 noclip skirts around old reachable physical rock piles. Their
 # visual extent exceeds old collision; remove together, no ghost surfaces.
 out=[]
 for i in range(8):
  a=i*math.tau/8;b=(i+1)*math.tau/8;rx=w*.60;rz=3.45
  p=(x+rx*math.cos(a),z+rz*math.sin(a),.28+h*.08*(1+math.sin(i*2.7)))
  q=(x+rx*math.cos(b),z+rz*math.sin(b),.28+h*.08*(1+math.sin((i+1)*2.7)))
  c=(x+w*.19*math.cos((a+b)/2),z+1.2*math.sin((a+b)/2),h*.89+.24*math.sin(i*1.9))
  out.append(tri_prism([p,q,c],.05,'AR_ROCK'))
 return out

def eroded_solid(cx,cz,rx,rz,h,seed):
 # Robust authored low-plane convex shape with a broad tilted summit, not a
 # cone. Use one exact plane per side, two upper erosion cuts, and a slanted
 # cap. No near-coplanar triangulated slivers: V4 arbitrary hull facets caused
 # one native expanded collision hull to vanish despite visible hull0 solid.
 from scipy.spatial import HalfspaceIntersection
 rng=np.random.default_rng(seed);rotation=float(rng.uniform(-.24,.24));angles=np.linspace(0,math.tau,8,endpoint=False)+rng.uniform(-.12,.12,8)+rotation;rad=rng.uniform(.78,1.0,8)
 base=np.array([point(cx+rx*r*math.cos(t),cz+rz*r*math.sin(t),0) for t,r in zip(angles,rad)],dtype=np.int64)
 # Convex native footprint order; actual side planes built from 3 integer points.
 hull=ConvexHull(base[:,:2]);base=base[hull.vertices];ctr=np.array([cx*36,-cz*36,0]);H=h*36;inner=np.array([ctr[0],ctr[1],H*.28]);planes=[];faces=[]
 def add(v):
  v=np.asarray(v,dtype=np.int64);a,b,c=v;n=np.cross(b-a,c-a).astype(float);norm=np.linalg.norm(n);assert norm>1e-6
  if np.dot(n,inner-a)<0:n=-n;v=v[::-1];a=v[0]
  n/=norm;d=float(np.dot(n,a));assert np.dot(n,inner)-d>1.0
  planes.append(np.r_[-n,d]);faces.append(' '.join('( %d %d %d )'%tuple(t) for t in v)+' AR_ROCK 0 0 0 .70 .70')
 add(base[:3]);shift=np.array([math.sin(seed*1.41)*rx*36*.12,math.cos(seed*.93)*rz*36*.13]);ratio=.63+float(rng.uniform(-.07,.06));upper=[]
 for b0 in base:
  pp=ctr[:2]+(b0[:2]-ctr[:2])*ratio+shift;upper.append(np.r_[np.rint(pp).astype('int64'),round(H)])
 for i in range(len(base)):add([base[i],base[(i+1)%len(base)],upper[i]])
 # Broad cap has a genuine diagonal fall and unequal upper bevels, rather
 # than a symmetrical apex. Exact three integer points define each plane.
 X=rx*36;Y=rz*36;sy=float(rng.uniform(-.13,.13));sx=float(rng.uniform(-.17,.17));cap=.83;xy=[(-X,-Y),(X,-Y),(-X,Y)];add([[round(ctr[0]+x),round(ctr[1]+y),round(H*(cap+sx*x/X+sy*y/Y))] for x,y in xy])
 # One crest corner cut creates a slanted fracture face, safely below cap.
 for sign in (-1,1):
  dx=sign*float(rng.uniform(.31,.43));dy=sign*float(rng.uniform(.10,.19));z0=float(rng.uniform(.88,.96));add([[round(ctr[0]+x),round(ctr[1]+y),round(H*(z0-dx*x/X-dy*y/Y))] for x,y in xy])
 verts=HalfspaceIntersection(np.array(planes),inner).intersections;assert 8<=len(faces)<=14 and len(verts)>=10
 return '{\n'+'\n'.join(faces)+'\n}',verts,len(faces)

def cluster(i,x,z,w,h):
 # One irregular eroded convex mass per pile: the original merged three-brush
 # silhouette becomes a native tapering rock. No overlapping buttresses:
 # V2 compound intersections produced ambiguous-leaf compiler warnings.
 sign=1 if i%2==0 else -1;spec=[(x+sign*.012*w,z-.035,w*.48,2.85,h,100+i*17)]
 out=[];rows=[];b=[]
 for j,(cx,cz,rx,rz,hh,seed) in enumerate(spec):
  brush,pts,faces=eroded_solid(cx,cz,rx,rz,hh,seed);assert pts[:,0].min()>=(x-w/2)*36-1 and pts[:,0].max()<=(x+w/2)*36+1 and pts[:,1].min()>=-(z+3)*36-1 and pts[:,1].max()<=-(z-3)*36+1 and abs(pts[:,2].min())<1e-6 and pts[:,2].max()<=h*36+1,(i,j,pts.min(0),pts.max(0));out.append(brush);b.extend(pts);rows.append(dict(brush=j,planeCount=faces,vertexCount=len(pts),nativeBounds=[pts.min(0).tolist(),pts.max(0).tolist()]))
 arr=np.array(b);return out,dict(id=i,centerMeters=[x,z],oldPhysicalBoundsMeters=[[x-w/2,0,z-3],[x+w/2,h,z+3]],nativeVisibleBounds=[arr.min(0).tolist(),arr.max(0).tolist()],physicalBrushes=rows,collisionInfluenceNativeBounds=[[round((x-w/2)*36)-36,round(-(z+3)*36)-36,-72],[round((x+w/2)*36)+36,round(-(z-3)*36)+36,round(h*36)+72]])

def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--tools',type=Path);a=p.parse_args();a.output.mkdir(exist_ok=True,parents=True);src=a.base/'arrakis_basin.map';raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASE_MAP_SHA and hashlib.sha256((a.base/'arrakis.wad').read_bytes()).hexdigest()==BASE_WAD_SHA;s=raw.decode('ascii');regions=[];replaced=0
 # Ensure changes only in physical world section (prior no-clip entity unchanged).
 sep='\n}\n{\n"classname" "func_detail"';assert s.count(sep)==1;world,tail=s.split(sep);old_world=world
 for i,(x,z,w,h) in enumerate(BASES):
  old='\n'.join(old_boxes(x,z,w,h));assert world.count(old)==1,(i,'exact original rock boxes not found');new,info=cluster(i,x,z,w,h);world=world.replace(old,'\n'.join(new));regions.append(info);replaced+=3
 removed_skirts=0
 for base in BASES:
  for ghost in old_ghost_skirts(*base):
   assert tail.count(ghost+'\n')==1,'exact R3 noclip skirt not found';tail=tail.replace(ghost+'\n','');removed_skirts+=1
 assert removed_skirts==48
 s=world+sep+tail;(a.output/'arrakis_basin.map').write_text(s,encoding='ascii');(a.output/'baseline-world.map').write_text(old_world+'\n}\n',encoding='ascii');shutil.copy2(a.base/'arrakis.wad',a.output/'arrakis.wad');counts=json.loads((a.base/'source-counts.json').read_text());counts.update(scope='R7: six accessible flank clusters replace 18 exact stepped physical brushes with 6 original eroded convex physical brushes and remove 48 exact old noclip ghost skirts; exact all other physical/detail/material/light/layout',replacedOriginalPhysicalBrushes=replaced,newPhysicalBrushes=6,removedOldNoClipSkirts=removed_skirts,detailBrushes=counts['detailBrushes']-removed_skirts,flankRegions=regions);(a.output/'source-counts.json').write_text(json.dumps(counts,indent=2)+'\n');print('R7 source',replaced,[(v['id'],v['nativeVisibleBounds'],sum(b['planeCount'] for b in v['physicalBrushes'])) for v in regions]);
 if a.tools:
  for tool,args in [('hlcsg',['-wadinclude','arrakis.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
   with (a.output/(tool+'.out')).open('wb') as log:subprocess.run([str((a.tools/tool).resolve()),'-threads','2',*args,'arrakis_basin.map'],cwd=a.output,stdout=log,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':main()
