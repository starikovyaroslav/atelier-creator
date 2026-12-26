#!/usr/bin/env python3
"""Deterministic exact convex-union clip tree appended to original V52 BSP.
The original Blender convex hull vertices are quantized native integers.
For each native symmetric player hull, compute the Minkowski sum with
its axis-aligned half-extents by taking the convex hull of all corner sums.
A plane chain implements each convex region, with an outside hop to the
next region and old exact clip root fallback. No new visual/hull0 content.
"""
import argparse,sys,json,hashlib,struct,itertools
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--blender-clips',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP
B=BSP(a.base);sha=lambda x:hashlib.sha256(x).hexdigest();assert sha(B.raw)=='38f39adfe882b2716d2d920d6eccc4b4cbebee42138ac8ced66e271cd63553fb'
raw=json.loads(a.blender_clips.read_text());assert len(raw)==24;cores=[np.unique(np.rint(np.array(v['vertices'])*36).astype(int),axis=0) for v in raw]
planes=list(B.planes);nodes=list(B.clip);roots={};audit={};half={1:[16,16,36],2:[32,32,32],3:[16,16,18]}
# Plane n.x<=d is inside; canonicalize an exact positive axis for the
# engine's fast axis case, or generic signed plane to largest axis type.
def append_plane(n,d):
 n=np.array(n,dtype=float);assert abs(np.linalg.norm(n)-1.)<1e-8
 typ=int(np.argmax(np.abs(n)));axis=np.zeros(3);axis[typ]=1
 flip=False
 if np.max(np.abs(n-axis))<1e-12: n=axis
 elif np.max(np.abs(n+axis))<1e-12:n=axis;d=-d;flip=True
 else:typ+=3
 row=tuple(float(v) for v in (*n,float(d)))+(typ,);idx=len(planes);planes.append(row)
 return idx,flip

def plane_node(n,d,inside,outside):
 i,flip=append_plane(n,d);k=len(nodes);nodes.append((i,inside,outside) if flip else (i,outside,inside));return k
for h,r in half.items():
 ext=np.array(r);fallback=B.models[0][9+h];root=fallback;expanded=[]
 for core in reversed(cores):
  box=np.array(list(itertools.product(*[(-v,v) for v in ext])),dtype=int);pts=np.unique((core[:,None,:]+box[None,:,:]).reshape(-1,3),axis=0);cv=ConvexHull(pts)
  eq={}
  for e in cv.equations:
   n=e[:3];d=-e[3];key=tuple(np.round(np.r_[n,d],10));eq[key]=(n,d)
  ordered=[eq[k] for k in sorted(eq)];inside=-2
  # enforce first x and y/z limits for early skipping of irrelevant groups.
  ordered.sort(key=lambda nd:(0 if abs(nd[0][0])>1-1e-12 else 1 if abs(nd[0][1])>1-1e-12 else 2,tuple(np.round(np.r_[nd[0],nd[1]],10))))
  for n,d in reversed(ordered):inside=plane_node(n,d,inside,root)
  root=inside;expanded.append((len(ordered),cv.volume,pts.min(0),pts.max(0)))
 lo=np.min([x[2] for x in expanded],axis=0);hi=np.max([x[3] for x in expanded],axis=0)
 # Broadphase y max first: all normal route data stays outside rear region.
 limits=[]
 for j in (1,0,2):
  axis=np.zeros(3);axis[j]=1;limits.extend([(axis,hi[j]),(-axis,-lo[j])])
 for n,d in reversed(limits):root=plane_node(n,d,root,fallback)
 roots[h]=root;audit[h]=dict(oldRoot=fallback,newRoot=root,expandedBounds=[lo.tolist(),hi.tolist()],expandedBrushes=24,planesPerBrush=[q[0] for q in expanded],totalConvexVolumes=sum(x[1] for x in expanded))
assert len(nodes)<32767 and len(planes)<32767
# Keep every prior clip plane and node byte-for-byte; only root pointers changed.
lumps=[B.lump(i) for i in range(15)];lumps[1]+=b''.join(struct.pack('<4fi',*q) for q in planes[len(B.planes):]);lumps[9]+=b''.join(struct.pack('<Ihh',*q) for q in nodes[len(B.clip):]);m=bytearray(lumps[14]);
for h,root in roots.items():struct.pack_into('<i',m,36+4*h,root)
lumps[14]=bytes(m);header=bytearray(4+15*8);struct.pack_into('<i',header,0,30);data=bytearray(header)
for i,l in enumerate(lumps):
 while len(data)%4:data.append(0)
 struct.pack_into('<ii',data,4+i*8,len(data),len(l));data.extend(l)
a.out.write_bytes(data);N=BSP(a.out);assert [i for i in range(15) if B.lump(i)!=N.lump(i)]==[1,9,14]
assert N.lump(1).startswith(B.lump(1)) and N.lump(9).startswith(B.lump(9));assert all(B.models[0][i]==N.models[0][i] for i in range(16) if i not in (10,11,12))
proof=dict(status='exact-native-clip-convex-union-appended',baseSha256=sha(B.raw),newSha256=sha(N.raw),blenderSourceSha256=sha(a.blender_clips.read_bytes()),oldPlanes=len(B.planes),newPlanes=len(N.planes),oldClipNodes=len(B.clip),newClipNodes=len(N.clip),oldPlaneAndNodePrefixesExact=True,exactVisualLumps=[i for i in range(15) if i not in (1,9,14)],nativeHalfExtents=half,nativeHalfExtentSource='Pinned VHLT hullfile.cpp (1=32x32x72,2=64x64x64,3=32x32x36); pinned hlsdk-portable HUD_GetHullBounds normal and crouched match.',hulls=audit,allOutsideFallbacksExactOldRoots=True,canonicalNewHulls={h:N.canonical(h) for h in roots})
a.proof.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
