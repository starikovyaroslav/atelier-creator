"""Exact R59 Tithe native normal-only post-package correction. No source writes."""
import hashlib,importlib.util,json,os,stat,tempfile
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions must remain enabled')
HERE=Path(__file__).absolute().parent
PREFIX=Path('xash/worlds/hive/tithe/r7-visuals')
SOURCE=HERE/'art-pipeline/tithe-r59-normals/normalize_r7_normal_partitions.py'
H=lambda b:hashlib.sha256(b).hexdigest()
G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
need(H(SOURCE.read_bytes())=='35fb1e33929422681da5bdd4c06729a557169c11f1823f878440bd1b6e4aaeb1','primary transform source pin')
spec=importlib.util.spec_from_file_location('_hive_r59_exact_normalizer',SOURCE)
normalizer=importlib.util.module_from_spec(spec);spec.loader.exec_module(normalizer)
ORIGINAL={**normalizer.PINS,
 'hive_tithe_r7_scale_idle.mdl':(484388,'a1574507bbe793f9b65af49fcaf7a16ba34ef2bcb46ef922d972c1c3b5c8d042','beb81cd1051603caac3fbc807884ff6770f17fac'),
 'hive_tithe_r7_scale_reading.mdl':(484412,'64f48727306e59475e16cb4dbc31a2373bb6a6c05293da59418c9e70a293582b','0ed6ee648832b5d79e5ae4a1c652db5f96e8f7bd'),
 'hive_tithe_r7_scale_recorded.mdl':(486512,'941bedcda1c33fd47aca738e3438974874a02e1ae6231fb29fd3a87f5ea973a4','0aa959534400bd4733fe0292caf53543e2a1b7d1'),
 'hive_tithe_r7_scale_zeroed.mdl':(484412,'b808706bdee1dafd3f9939219a6f5e7849cf5ce19220f87bd508c6b2dbc97590','32e16f230bc0fc3c76f69aa47bf5ae5ec6ad26d7'),
 'manifest.json':(3965,'504a7aa4439d11466068a10b6740050694636e0e4d8b7f730643f743e74b4e95','f2c3c3cb27a766cdb45f49ffb57fbd31fd8ebef5')}
CORRECTED={
 'hive_tithe_r7_ledger_pending.mdl':'9e82b180e62cff16fb486892cf2ed846e1ac98b075cfe5e83895ba28864f996b',
 'hive_tithe_r7_ledger_report.mdl':'68d1d02988961fa2164e4f8873ddd44421cade289ec02e0423a7ccfdf7ac63c3',
 'hive_tithe_r7_ledger_redistribute.mdl':'1d85cba4baeb9366d86100efe19c644e7859791a2b772fb5023631ebdd66988d',
 'hive_tithe_r7_ledger_negotiated.mdl':'04fa2fd934e7387f6345cc7764ed5762a3aa3af0b6cab1fb7a3b7215fd5bc30c',
 'hive_tithe_r7_scale_report.mdl':'5ce8ab67ef98da39b5d3735507d831bc62d666e6703d3462078d77a22a4dd4db',
 'hive_tithe_r7_scale_redistribute.mdl':'58b54a58bbdc0bcf1ba32386b44b5c6986cd0e5ee6f89be425666fa84939ead2',
 'hive_tithe_r7_scale_negotiated.mdl':'cd5c58a4fc0bfe33993d3f28c4285e64cd47f15e8e7f4835b7c87e9dee78d0f4',
 'manifest.json':'a7c16b0607b993abb5047ff61094882c450326e08f5dc2bd4ff3832dd4789280'}
need(len(ORIGINAL)==12 and set(CORRECTED)==set(normalizer.PINS)|{'manifest.json'},'exact scope')
fmt=lambda j:(json.dumps(j,ensure_ascii=False,indent=2)+'\n').encode()
def normal_directory(path):
    p=Path(path).absolute()
    need('..' not in p.parts,'unsafe traversal')
    for a in (*reversed(p.parents),p):
        need(stat.S_ISDIR(a.lstat().st_mode),'non-directory or symlink: '+str(a))
    return p
def disjoint(a,b):
    need(a!=b and not a.is_relative_to(b) and not b.is_relative_to(a),'donor/output overlap')
def regular_file(p):
    q=p.lstat()
    need(stat.S_ISREG(q.st_mode) and q.st_nlink==1,'non-regular or hard-linked file: '+str(p))
    return q
def read_exact_directory(path):
    p=normal_directory(path)
    need({x.name for x in p.iterdir()}==set(ORIGINAL),'unexpected/missing R7 file')
    files={};stats={}
    for name in sorted(ORIGINAL):
        f=p/name;before=regular_file(f);raw=f.read_bytes();after=regular_file(f)
        need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns),'R7 file changed while reading')
        files[name]=raw;stats[name]=after
    return files,stats
def derive(original):
    need(set(original)==set(ORIGINAL),'wrong original asset set')
    for f,b in original.items():
        need((len(b),H(b),G(b))==ORIGINAL[f],'original donor identity: '+f)
    before=json.loads(original['manifest.json']);need(fmt(before)==original['manifest.json'],'original dynamic manifest format')
    need(before['version']==1 and before['zone']=='tithe' and len(before['entries'])==11,'original R7 manifest shape')
    ids={e['file'] for e in before['entries']}
    need(ids==set(original)-{'manifest.json'},'original R7 manifest file set')
    result=dict(original);proofs={}
    for row in before['entries']:
        f=row['file'];raw=original[f]
        need(row['bytes']==len(raw) and row['sha256']==H(raw),'manifest original identity: '+f)
        if f in normalizer.PINS:
            new,proof=normalizer.normalize(f,raw)
            need(len(new)==len(raw) and H(new)==CORRECTED[f] and proof['reverseExact'] and proof['exactPerCornerSemanticIdentity'] and proof['noOtherChanges'],'normalized identity: '+f)
            result[f]=new;proofs[f]=proof
            row['sha256']=H(new)
    result['manifest.json']=fmt(before)
    need(len(result['manifest.json'])==ORIGINAL['manifest.json'][0] and H(result['manifest.json'])==CORRECTED['manifest.json'],'corrected manifest identity')
    need({f for f in original if original[f]!=result[f]}==set(CORRECTED),'exact eight payload changes')
    return result,proofs
def apply_tithe_r59_to_output(output,donor_root):
    """Output must be an isolated normal directory, with original R7 prefix already present.
    Mixed/unknown state rejected before any file write. Exact corrected output is a no-op.
    """
    out=normal_directory(output);donor=normal_directory(donor_root);dest=normal_directory(out/PREFIX)
    disjoint(out,donor)
    original,donor_stats=read_exact_directory(donor);current,dest_stats=read_exact_directory(dest)
    for f in ORIGINAL:
        need((donor_stats[f].st_dev,donor_stats[f].st_ino)!=(dest_stats[f].st_dev,dest_stats[f].st_ino),'source/output inode alias')
    expected,proofs=derive(original)
    if current==expected:
        return {'status':'already-corrected-no-write','changed':[],'manifestSHA':CORRECTED['manifest.json']}
    need(current==original,'mixed, corrupted or unknown R7 output; no writes performed')
    # All checks and prospective bytes are complete before preparing any temp file.
    temps={}
    try:
        for f in sorted(CORRECTED):
            fd,n=tempfile.mkstemp(prefix='.r59-fresh-',dir=dest)
            t=Path(n);temps[f]=t
            with os.fdopen(fd,'wb') as stream:
                os.fchmod(stream.fileno(),stat.S_IMODE(dest_stats[f].st_mode))
                stream.write(expected[f]);stream.flush();os.fsync(stream.fileno())
            need(regular_file(t).st_ino!=dest_stats[f].st_ino and t.read_bytes()==expected[f],'fresh candidate inode/bytes')
        for f in sorted(CORRECTED):
            # Reject an intervening replacement before this file is replaced.
            q=regular_file(dest/f);old=dest_stats[f]
            need((q.st_dev,q.st_ino,q.st_size,q.st_mtime_ns)==(old.st_dev,old.st_ino,old.st_size,old.st_mtime_ns),'output changed during preparation')
            os.replace(temps[f],dest/f);temps.pop(f)
        actual,actual_stats=read_exact_directory(dest)
        need(actual==expected and all(actual_stats[f].st_ino!=dest_stats[f].st_ino for f in CORRECTED),'output identity/fresh inode')
        donor_after,after_stats=read_exact_directory(donor)
        need(donor_after==original and all((after_stats[f].st_dev,after_stats[f].st_ino,after_stats[f].st_mtime_ns)==(donor_stats[f].st_dev,donor_stats[f].st_ino,donor_stats[f].st_mtime_ns)for f in ORIGINAL),'original donors preserved')
    finally:
        for t in temps.values():t.unlink(missing_ok=True)
    return {'status':'corrected','changed':sorted(CORRECTED),'manifestSHA':CORRECTED['manifest.json'],'models':proofs}
