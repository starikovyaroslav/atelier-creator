#!/usr/bin/env python3
'''Scoped native BSP physical regression for six real flank rock clusters.
Compare all hull occupancy and native visual hull0 with exact before/after,
prove physical difference restricted to declared expanded six volumes,
actual proposed full perimeter routes are standing/crouch clear/support,
and all other main routes exact. Source visible/physical brush geometry also
sampled against compiled native hull0. No browser/release claim.'''
import argparse,hashlib,json,math,sys,re
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('--helper',type=Path,required=True);p.add_argument('--old-source',type=Path,required=True);p.add_argument('--new-source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP,route_points;from build_arrakis_r7 import BASES,old_boxes,old_ghost_skirts,cluster
old,new=BSP(a.old),BSP(a.new);data=json.loads((a.new_source/'source-counts.json').read_text());regions=data['flankRegions'];assert old.models[0][:9]==new.models[0][:9] and old.lump(0)==new.lump(0) and old.lump(2)==new.lump(2)
# Exact authored source rewrite proof: generate only 18 original→18 physical
# eroded replacements and compare every other byte including prior noclip.
raw=(a.old_source/'arrakis_basin.map').read_text();target=(a.new_source/'arrakis_basin.map').read_text();sep='\n}\n{\n"classname" "func_detail"';w,tail=raw.split(sep);nw,nt=target.split(sep)
for base in BASES:
 for ghost in old_ghost_skirts(*base):
  assert tail.count(ghost+"\n")==1;tail=tail.replace(ghost+"\n","")
assert tail==nt
for i,base in enumerate(BASES):
 orig='\n'.join(old_boxes(*base));bs,info=cluster(i,*base);assert w.count(orig)==1 and info==regions[i];w=w.replace(orig,'\n'.join(bs))
assert w==nw

def batch(b,p,h):
 pts=np.array(p,dtype=float);pl=np.array(b.planes,dtype=float);n=np.full(len(pts),b.models[0][9+h],dtype=np.int32)
 if h==0: nodes=np.array(b.nodes,dtype=np.int32)
 else:nodes=np.array(b.clip,dtype=np.int32)
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=nodes[n[ix]];planes=pl[cur[:,0]];dot=(planes[:,:3]*pts[ix]).sum(1)-planes[:,3];n[ix]=np.where(dot>=0,cur[:,1],cur[:,2])
 if h==0:return np.array(b.leaves,dtype=np.int32)[:,0][-n-1]
 return n

def in_regions(pts):
 pts=np.array(pts);out=np.zeros(len(pts),dtype=bool)
 for r in regions:
  lo,hi=np.array(r['collisionInfluenceNativeBounds']);out|=((pts>=lo)&(pts<=hi)).all(axis=1)
 return out

def mesh(xs,ys,zs):
 x,y,z=np.meshgrid(xs,ys,zs,indexing='ij');return np.column_stack([x.ravel(),y.ravel(),z.ravel()])
def compare(q,h):
 u,v=batch(old,q,h),batch(new,q,h);mask=u!=v;scope=in_regions(q);return len(q),int(mask.sum()),int((mask&~scope).sum()),q[mask&~scope][:3].tolist()
# Regular global native hull + visual occupancy all playable and far field.
pts=mesh(np.arange(-1620,1621,27),np.arange(-1656,2233,27),[18,36,37,48,64,72,108,144,180,216,288,360,540,720,980,1200]);grid=[]
for h in (0,1,2,3):
 n,d,o,e=compare(pts,h);grid.append(dict(hull=h,samples=n,diff=d,outside=o,examples=e))
assert all(x['outside']==0 for x in grid),grid
# Dense 6-unit native local volumes, including margin beyond influence boundary.
local=[]
for r in regions:
 lo,hi=np.array(r['collisionInfluenceNativeBounds']);q=mesh(np.arange(lo[0]-18,hi[0]+19,6),np.arange(lo[1]-18,hi[1]+19,6),np.arange(max(1,lo[2]),hi[2]+19,6))
 for h in (0,1,2,3):
  n,d,o,e=compare(q,h);local.append(dict(region=r['id'],hull=h,samples=n,diff=d,outside=o,examples=e))
assert all(x['outside']==0 for x in local),[x for x in local if x['outside']]
assert all(sum(x['diff'] for x in local if x['region']==r['id'] and x['hull']==1)>0 for r in regions)
# 6 actual perimeter loops, 1.3m offset from physical AABB, walk/crouch & eyes.
loops=[]
for i,(x,z,w,h) in enumerate(BASES):
 xa,xb=x-w/2-1.3,x+w/2+1.3;za,zb=z-4.3,z+4.3;way=[(xa,za),(xb,za),(xb,zb),(xa,zb),(xa,za)];n0=blocked=unsupported=0
 for j,(u,v) in enumerate(zip(way,way[1:])):
  for hull,eye in ((1,36.03),(3,18.03),(0,64.03)):
   for off in (0,-3,3,-6,6):
    q=np.array(route_points(u,v,off,eye));c=batch(new,q,hull);n0+=len(q);blocked+=int((c!=-1).sum())
    if hull!=0:support=q.copy();support[:,2]-=1;unsupported+=int((batch(new,support,hull)==-1).sum())
 loops.append(dict(region=i,waypoints=way,samples=n0,blocked=blocked,unsupported=unsupported))
assert all(x['blocked']==x['unsupported']==0 for x in loops),loops
# Existing user route path, full direct and shade alternatives, native hull exact.
main=[(0,36),(0,34),(-13,34),(-13,27.8),(-13,34),(-5,34),(13,34),(13,26.8),(0,19),(-18,17),(-18,9.8),(-18,15),(0,15),(0,0),(0,-5.2),(18,-2),(18,-10.2),(18,-6),(0,-6),(0,-16),(-30,-16),(-30,-22.2)];extra={'shade':[(-18,9.8),(-18,15),(-28,15),(-28,.8),(-28,-1),(-28,.8),(0,.8),(0,-5.2)],'direct':[(-18,9.8),(-18,15),(-4,15),(-4,4.8),(-4,3),(-4,4.8),(0,4.8),(0,-5.2)]};routes=[]
for label,route in [('main',main),*extra.items()]:
 n0=d0=b0=s0=0
 for u,v in zip(route,route[1:]):
  for hull,eye in ((1,36.03),(3,18.03),(0,64.03)):
   for off in (0,-3,3,-6,6):
    q=np.array(route_points(u,v,off,eye));c=batch(new,q,hull);n0+=len(q);d0+=int((batch(old,q,hull)!=c).sum());b0+=int((c!=-1).sum())
    if hull!=0:support=q.copy();support[:,2]-=1;s0+=int((batch(new,support,hull)==-1).sum())
 routes.append(dict(route=label,samples=n0,diff=d0,blocked=b0,unsupported=s0))
assert all(x['diff']==x['blocked']==x['unsupported']==0 for x in routes),routes
# Source visible convex planes vs actual native hull0. Exclude 0.1-native-unit
# numerical plane boundaries. Native R7 replaces old box meshes with visible
# solid brushes, so compiled occupancy should equal the actual new shape.
solid=[];expanded=[]
from scipy.spatial import HalfspaceIntersection,ConvexHull
for i,base in enumerate(BASES):
 bs,_=cluster(i,*base);eq=[]
 for brush in bs:
  planes=[]
  for line in brush.splitlines()[1:-1]:
   v=np.array(re.findall(r'\( (-?\d+) (-?\d+) (-?\d+) \)',line),dtype=float);assert v.shape==(3,3);normal=np.cross(v[1]-v[0],v[2]-v[0]);normal/=np.linalg.norm(normal);planes.append([*normal,np.dot(normal,v[0])])
  eq.append(np.array(planes))
 r=regions[i];lo,hi=np.array(r['collisionInfluenceNativeBounds']);q=mesh(np.arange(lo[0],hi[0]+1,5),np.arange(lo[1],hi[1]+1,5),np.arange(2,hi[2]+1,5));inside=np.zeros(len(q),dtype=bool);border=np.zeros(len(q),dtype=bool)
 for pp in eq:
  vals=q@pp[:,:3].T-pp[:,3];mn=vals.min(1);inside|=mn>=.15;border|=abs(mn)<.15
 c=batch(new,q,0)!=-1;eligible=~border;diff=int(((inside!=c)&eligible).sum());solid.append(dict(region=i,samples=int(eligible.sum()),planeBoundaryExcluded=int(border.sum()),diff=diff,examples=q[(inside!=c)&eligible][:3].tolist()))
 # Strong physical gate missing in V4: every interior visible solid point
 # must be blocked by all native player clip hulls. Additionally compare
 # expected exact convex Minkowski player-AABB expansion, at >2 native-unit
 # margin from boundary, with actual native clip contents. Exclude ground
 # support (known floor) when detecting exterior false positives.
 assert len(eq)==1;pp=eq[0];x,z,w,h=base;center=np.array([x*36,-z*36,h*36*.25]);halfspaces=np.c_[-pp[:,:3],pp[:,3]];verts=HalfspaceIntersection(halfspaces,center).intersections
 for hull,ext in ((1,(16,16,36)),(2,(32,32,32)),(3,(16,16,18))):
  nc=batch(new,q,hull)!=-1;ghost=(inside&eligible)&~nc
  offsets=np.array([[sx*ext[0],sy*ext[1],sz*ext[2]] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]);exp=ConvexHull((verts[:,None,:]+offsets[None,:,:]).reshape(-1,3));ep=exp.equations;mx=(q@ep[:,:3].T+ep[:,3]).max(1);expectedInside=mx<=-2.0;expectedOutside=(mx>=2.0)&(q[:,2]>ext[2]+2.0);miss=expectedInside&~nc;extra=expectedOutside&nc
  expanded.append(dict(region=i,hull=hull,visualInteriorSamples=int((inside&eligible).sum()),visualInteriorFalseNegative=int(ghost.sum()),expandedInteriorSamples=int(expectedInside.sum()),expandedFalseNegative=int(miss.sum()),expandedExteriorSamples=int(expectedOutside.sum()),expandedFalsePositive=int(extra.sum()),ghostExamples=q[ghost][:3].tolist(),missingExamples=q[miss][:3].tolist(),extraExamples=q[extra][:3].tolist()))
assert all(x['diff']==0 for x in solid),solid
# Emit proof (including failure) before assert so defects cannot be hidden.

proof=dict(status='pass' if all(not x['visualInteriorFalseNegative'] and not x['expandedFalseNegative'] and not x['expandedFalsePositive'] for x in expanded) else 'fail',oldBsp=hashlib.sha256(a.old.read_bytes()).hexdigest(),newBsp=hashlib.sha256(a.new.read_bytes()).hexdigest(),sourceOtherBytesExact=True,nativeEntitiesAndTexturesBytesExact=True,regions=regions,globalGrid=grid,denseLocal=local,perimeterLoops=loops,coreRoutes=routes,visibleSourceVsNativeSolid=solid,expandedNativeCollision=expanded,faces=new.lumps[7][1]//20,lightmapBytes=new.lumps[8][1],planes=len(new.planes),nodes=len(new.nodes),clipnodes=len(new.clip));a.out.write_text(json.dumps(proof,indent=2));print({k:v for k,v in proof.items() if k not in ('regions','denseLocal')});assert proof['status']=='pass',[(x['region'],x['hull'],x['visualInteriorFalseNegative'],x['expandedFalseNegative'],x['expandedFalsePositive']) for x in expanded]
