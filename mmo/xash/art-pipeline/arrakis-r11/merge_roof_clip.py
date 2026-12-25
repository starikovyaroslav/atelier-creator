#!/usr/bin/env python3
"""Preserve exact current V51 visual BSP; use checked VHLT roof CLIP hulls only.
VHLT candidate compiled from exact R7 map/WAD + original Blender-derived clip
brushes. Map plane references to exact old prefix or append candidate planes;
replace clipnodes and world hull1–3 roots. All other lumps byte-identical.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--compiled',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP
base,compiled=BSP(a.base),BSP(a.compiled);sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(base.raw)=='ddde2a2bc3e2e26876976abded779e1835d25a7b9c2ddf41c41198d11ae4c4d3'
assert len(base.models)==len(compiled.models)==1 and len(base.lump(1))%20==len(compiled.lump(1))%20==0
old=[base.lump(1)[i:i+20] for i in range(0,len(base.lump(1)),20)];new=[compiled.lump(1)[i:i+20] for i in range(0,len(compiled.lump(1)),20)]
plane_index={}
for n,v in enumerate(old):plane_index.setdefault(v,n)
merged_planes=old.copy();mapping={}
for pl,front,back in compiled.clip:
 v=new[pl]
 if v not in plane_index:plane_index[v]=len(merged_planes);merged_planes.append(v)
 mapping[pl]=plane_index[v]
assert merged_planes[:len(old)]==old
clips=b''.join(struct.pack('<Ihh',mapping[pl],front,back) for pl,front,back in compiled.clip)
model=bytearray(base.lump(14));for_heads=[]
for h in (1,2,3):
 head=compiled.models[0][9+h];assert 0<=head<len(compiled.clip)
 struct.pack_into('<i',model,36+4*h,head);for_heads.append(head)
assert struct.unpack_from('<i',model,36)[0]==base.models[0][9]
lumps=[base.lump(i) for i in range(15)];lumps[1]=b''.join(merged_planes);lumps[9]=clips;lumps[14]=bytes(model)
header=bytearray(4+15*8);struct.pack_into('<i',header,0,30);raw=bytearray(header)
for i,l in enumerate(lumps):
 while len(raw)%4:raw.append(0)
 struct.pack_into('<ii',raw,4+i*8,len(raw),len(l));raw.extend(l)
a.out.write_bytes(raw);merged=BSP(a.out)
changed=[i for i in range(15) if base.lump(i)!=merged.lump(i)];assert changed==[1,9,14]
assert merged.lump(1).startswith(base.lump(1)) and merged.models[0][9]==base.models[0][9]
canonical={str(h):{'compiled':compiled.canonical(h),'merged':merged.canonical(h)} for h in (1,2,3)};assert all(x['compiled']==x['merged'] for x in canonical.values())
# Model bounds/origin/visual headnode/face ranges exact; only clip headnodes.
for i in range(16):
 if i not in (10,11,12):assert base.models[0][i]==merged.models[0][i]
proof={'status':'exact-visual-BSP-clip-merge-pass','baseSha256':sha(base.raw),'compiledSha256':sha(compiled.raw),'mergedSha256':sha(merged.raw),'changedLumps':changed,'exactVisualLumps':[i for i in range(15) if i not in changed],'basePlanePrefixExact':True,'oldPlanes':len(old),'appendedClipPlanes':len(merged_planes)-len(old),'compiledClipNodes':len(compiled.clip),'mergedHullRoots':for_heads,'compiledAndMergedCanonicalHulls':canonical,'allTexturesLightmapsEntitiesVerticesFacesNodesLeavesExact':True}
a.proof.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
