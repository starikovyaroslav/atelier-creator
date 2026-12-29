"""Independent exact C/T mapping and deterministic recipe reconstruction from solver outputs.
Usage: python regenerate_table.py ORIGINAL_BSP SCRATCH_ROOT. No map write; prints JSON proof.
The original BSP face geometry defines all 989 light allocations, never a solver offset by itself.
"""
import collections
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
ORIGINAL='d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4'
RESULT='3ba5331074ac0a23253f3974780af5dc6ed8f12f50d9e77355145651d04a6e3c'
CONTROL='d48f9440cab4b08971fea28216896f4c776aae0ffb86b62af8ec6653e2c9eac1'
TREATMENT='f96a437c62fe33f3742670a3eabca061335e46b51b1397b8108f22a5fef37684'
ENTITIES={'C':'a0de36829c15c78d83097e0ffddaeee218ab98768bc84f68bd82cbaf7261e697','T':'ad7e6916d2c12dc7dbbc61878fead3da597ea51355009c063a938d023b150514'}
REF_BYTES=185427
H=lambda x:sha256(x).hexdigest()

def check(ok,msg):
    if not ok:raise ValueError(msg)

def lumps(raw):
    check(struct.unpack_from('<i',raw)[0]==30,'BSP version')
    ls=[struct.unpack_from('<ii',raw,4+8*i) for i in range(15)]
    intervals=sorted((o,o+n) for o,n in ls if n>0)
    check(all(124<=o<=end<=len(raw) for o,end in intervals) and all(a[1]<=b[0] for a,b in zip(intervals,intervals[1:])),'BSP ranges')
    check(all(n>=0 and 0<=o<=len(raw) and o+n<=len(raw) for o,n in ls),'BSP directory')
    return [raw[o:o+n] for o,n in ls]


def main():
    orig_path=Path(sys.argv[1]);scratch=Path(sys.argv[2]);original=orig_path.read_bytes();check(H(original)==ORIGINAL and len(original)==426508,'original SHA'); old=lumps(original)
    q=json.loads(subprocess.check_output([sys.executable,str(ROOT/'audit_original.py'),str(orig_path)],text=True));check(q['bspSHA']==ORIGINAL and len(q['faces'])==989 and q['referencedBytes']==REF_BYTES,'independently measured face layout')
    def mapped(arm):
        p=scratch/f'light-diff-{arm}'; raw=(p/'hive_vox.bsp').read_bytes(); want=CONTROL if arm[0]=='C' else TREATMENT;check(H(raw)==want,'exact deterministic solver output '+arm); ar=lumps(raw);check(all(ar[i]==old[i] for i in range(1,15) if i not in (7,8)),'nonlight solver lumps'); check(ar[0]==(p/'input-entities.txt').read_bytes() and H(ar[0])==ENTITIES[arm[0]],'scratch entity recipe');
        check(len(ar[7])==len(old[7])==989*20,'face count'); v=bytearray(REF_BYTES); ranges=[]; original_ranges=[]
        for face in q['faces']:
            i=face['face'];o=face['lightofs'];n=face['size'];check(n==3*face['samples'][0]*face['samples'][1] and 0<=o<o+n<=REF_BYTES,'original face extent');s=struct.unpack_from('<i',ar[7],i*20+16)[0];check(ar[7][i*20:i*20+16]==old[7][i*20:i*20+16] and 0<=s<s+n<=len(ar[8]),'exact face geometry/styles and solver range'); ranges.append((s,s+n));original_ranges.append((o,o+n));v[o:o+n]=ar[8][s:s+n]
        ranges.sort();original_ranges.sort();check(original_ranges[0][0]==0 and original_ranges[-1][1]==REF_BYTES and all(a[1]==b[0]for a,b in zip(original_ranges,original_ranges[1:])),'exact original complete allocation');check(sum(b-a for a,b in ranges)==REF_BYTES and all(a[1]<=b[0]for a,b in zip(ranges,ranges[1:])),'nonoverlap solver allocation');check(min(v)==2 and max(v)==74,'actual control/treatment unsaturated field');return bytes(v),{'mapSHA':H(raw),'mappedSHA':H(v),'rawLightingBytes':len(ar[8])}
    mappeds={k:mapped(k)for k in ('C1','C2','T1','T2')};C=mappeds['C1'][0];T=mappeds['T1'][0];check(C==mappeds['C2'][0] and T==mappeds['T2'][0],'repeat mapped equality');d=[t-c for c,t in zip(C,T)];V=old[8][:REF_BYTES];check(all(x<=0 for x in d),'signed delta');check(all(d[i:i+3]==[0,0,0]for i in range(0,len(d),3)if C[i:i+3]==bytes([2,2,2])),'common floor cancels');v=[a+b for a,b in zip(V,d)];check(min(v)>=0 and max(v)<=188 and all(max(v[i:i+3])>0 for i in range(0,len(v),3)),'no clipped/black composed samples'); rows=[[i//3,*d[i:i+3]]for i in range(0,len(d),3)if any(d[i:i+3])];table=(json.dumps(rows,separators=(',',':'))+'\n').encode();check(len(rows)==2389 and len(table)==38672 and H(table)=='93dcfc4df2a100d4c2f85db91f5ad67ebb2310da9d0dfeb2631638572846726e','exact reconstructed signed recipe');check(table==(ROOT/'signed-luxel-deltas.json').read_bytes(),'checked text table exact');result=original[:97348]+bytes(v)+original[282775:];check(len(result)==len(original) and H(result)==RESULT and result[:97348]==original[:97348] and result[282775:]==original[282775:] and sum(a!=b for a,b in zip(result,original))==3754,'strict output only original light data');check(orig_path.read_bytes()==original,'original untouched');
    def lum(rgb):return sum(a*b for a,b in zip(rgb,[.2126,.7152,.0722]))
    probes=[]
    for p in [*q['currentR33Origins'],*q['routeFloorSamples'].values()]:
        ofs=p['hit']['lightByteOffset']; ratio=lum(v[ofs:ofs+3])/lum(V[ofs:ofs+3]);check(ratio>=.8,'model/route light support');probes.append(ratio)
    check(len(probes)==27,'probe count');print(json.dumps({'status':'PASS-exact-solver-regeneration','original':ORIGINAL,'candidate':RESULT,'solverOutputs':{k:x[1] for k,x in mappeds.items()},'recipeSHA':H(table),'records':len(rows),'changedBytes':3754,'allOtherBytesExact':True,'minimumProbeLumaRatio':min(probes)},indent=2))

if __name__=='__main__':main()
