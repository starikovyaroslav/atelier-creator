"""Compose approved lightmap-only patch on a source-pinned material-only parent.
Never modifies source parent; reject any new geometry, UV, lightmap allocation or light bytes.
"""
import argparse,struct,json,hashlib
from pathlib import Path
from build_authority_lighting import lumps,BASE,H
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--parent-sha',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args();b=BASE.read_bytes();base=lumps(b);r=(R/'hive_shift_vii_art_r20.bsp').read_bytes();r20=lumps(r);parent=a.parent.read_bytes();L=lumps(parent);assert H(parent)==a.parent_sha and H(b)=='93d65efab7282e2e7aa9ce1276efe03331b8b7366986349e55623da2a3a96ea3';assert [i for i,(x,y) in enumerate(zip(base,r20)) if x!=y]==[8];assert [i for i,(x,y) in enumerate(zip(base,L)) if x!=y] in ([],[2,6,7]);faces0=list(struct.iter_unpack('<Hhihh4Bi',base[7]));faces=list(struct.iter_unpack('<Hhihh4Bi',L[7]));t0=list(struct.iter_unpack('<8f2i',base[6]));t=list(struct.iter_unpack('<8f2i',L[6]));assert len(faces)==len(faces0);assert all(x[:4]==y[:4] and x[5:]==y[5:] and t0[x[4]][:8]==t[y[4]][:8] and t0[x[4]][9]==t[y[4]][9] for x,y in zip(faces0,faces));assert L[8]==base[8] and len(r20[8])==len(L[8]);
old=list(L);L[8]=r20[8];raw=bytearray(124);struct.pack_into('<i',raw,0,30)
for i,l in enumerate(L):
 while len(raw)%4:raw.append(0)
 struct.pack_into('<ii',raw,4+i*8,len(raw),len(l));raw.extend(l)
assert [i for i,(x,y) in enumerate(zip(old,lumps(raw))) if x!=y]==[8];assert not a.out.exists();a.out.write_bytes(raw);d=dict(status='r20-lightmap-only-composed-on-pinned-material-parent',original=H(b),parent=H(parent),r20=H(r),candidate=H(raw),changedLumps=[8],allMaterialFacesAndUVExact=True,allOtherLumpsExact=True,lightmapAllocationExact=True,westMaterialChangesRetained=True);a.proof.write_text(json.dumps(d,indent=2)+'\n');print(d)
