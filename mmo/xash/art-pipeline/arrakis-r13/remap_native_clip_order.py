#!/usr/bin/env python3
"""Reindex an exact world-only BSP clip graph in root-first topological order
within each hull. PM_RecursiveHullCheck rejects any child below firstclipnode.
All plane bytes, path predicates, terminal contents and prior graph semantics
are unchanged; no source or visual geometry changed. V1 intentionally held."""
import argparse,sys,struct,json,hashlib,collections
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--unordered',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP
B=BSP(a.base);U=BSP(a.unordered);assert len(B.models)==len(U.models)==1
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(B.raw)=='38f39adfe882b2716d2d920d6eccc4b4cbebee42138ac8ced66e271cd63553fb'
assert sha(U.raw)=='5f9c0b8459b80361410dbe65d5a7066315bf0e6af353dcd660d51994d9551a7b'
assert U.lump(1).startswith(B.lump(1)) and U.lump(9).startswith(B.lump(9))
nodes=[];seen=set();proofs={};roots={}
for h in (1,2,3):
 oldroot=U.models[0][9+h]; stack=[oldroot];reach=set()
 while stack:
  n=stack.pop()
  if n<0 or n in reach:continue
  assert 0<=n<len(U.clip);reach.add(n);stack.extend(U.clip[n][1:])
 assert not seen&reach;seen|=reach
 # Kahn order guarantees all parents before all children even with sharing.
 indeg={n:0 for n in reach}
 for n in reach:
  for ch in U.clip[n][1:]:
   if ch>=0:indeg[ch]+=1
 q=collections.deque(sorted(n for n,d in indeg.items() if d==0));assert list(q)==[oldroot]
 order=[]
 while q:
  n=q.popleft();order.append(n)
  for ch in U.clip[n][1:]:
   if ch>=0:
    indeg[ch]-=1
    if indeg[ch]==0:q.append(ch)
 assert len(order)==len(reach)
 root=len(nodes);mapping={n:root+i for i,n in enumerate(order)};roots[h]=root
 for n in order:
  pl,x,y=U.clip[n];nx=mapping.get(x,x);ny=mapping.get(y,y);assert all(ch<0 or mapping[n]<ch<root+len(order) for ch in (nx,ny));nodes.append((pl,nx,ny))
 # every old node reachable in this hull maps to identical plane and
 # exact equivalent old children/contents: graph isomorphism proof.
 fallback=B.models[0][9+h];assert fallback in mapping
 oldreach=set();stack=[fallback]
 while stack:
  n=stack.pop()
  if n<0 or n in oldreach:continue
  oldreach.add(n);pl,x,y=B.clip[n];assert (pl,x,y)==U.clip[n];assert nodes[mapping[n]]==(pl,mapping.get(x,x),mapping.get(y,y));stack.extend([x,y])
 proofs[h]=dict(root=root,last=root+len(order)-1,nodes=len(order),oldFallbackMapped=mapping[fallback],oldReachableNodes=len(oldreach),allChildrenAfterParentAndWithinHull=True,oldFallbackGraphExact=True)
assert len(seen)==len(U.clip)==len(nodes)<32767
lumps=[U.lump(i) for i in range(15)];lumps[9]=b''.join(struct.pack('<Ihh',*n) for n in nodes);model=bytearray(lumps[14])
for h,root in roots.items():struct.pack_into('<i',model,36+4*h,root)
lumps[14]=bytes(model);header=bytearray(124);struct.pack_into('<i',header,0,30);raw=bytearray(header)
for i,l in enumerate(lumps):
 while len(raw)%4:raw.append(0)
 struct.pack_into('<ii',raw,4+i*8,len(raw),len(l));raw.extend(l)
a.out.write_bytes(raw);N=BSP(a.out);assert N.lump(1)==U.lump(1) and all(N.lump(i)==B.lump(i) for i in range(15) if i not in (1,9,14));assert all(N.canonical(h)==U.canonical(h) for h in (1,2,3));assert all(B.models[0][i]==N.models[0][i] for i in range(16) if i not in (10,11,12))
proof=dict(status='root-first-native-hulls-semantic-exact',baseSha256=sha(B.raw),v1UnorderedHoldSha256=sha(U.raw),newSha256=sha(N.raw),engineTraceReference='https://raw.githubusercontent.com/FWGS/xash3d-fwgs/f9d4ac2771dbf2405ba94331fc3c5229d71cb291/engine/common/pm_trace.c lines 188–245 bounds check',oldEngineFamilyReference='https://raw.githubusercontent.com/FWGS/xash3d/master/engine/common/pm_trace.c PM_RecursiveHullCheck first/last index guard',actualV1Failure='Host_Error: PM_RecursiveHullCheck: bad node number 0 (old root behind new root); server killed',allVisualLumpsExact=True,planesExactV1=True,allCanonicalHullsExactV1=True,physicalOldFallbackGraphExact=True,allHullsIndependent=True,noCycles=True,proofs=proofs)
a.proof.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
