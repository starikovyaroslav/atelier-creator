#!/usr/bin/env python3
"""Offline exact source-only package integration tests. No game/renderer/profile."""
if not __debug__:raise RuntimeError('Assertions must remain enabled')
import argparse,hashlib,importlib.util,json,os,shutil,stat,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).absolute().parent
XASH=HERE.parents[1]
sys.path.insert(0,str(XASH))
from tithe_r59_package import apply_tithe_r59_to_output,PREFIX,CORRECTED,ORIGINAL,H,G,derive,read_exact_directory
from stage_tithe_r59_release import inventory,verify_shift,load_writer,stage,CHANGED,BASE_MANIFEST,CANDIDATE_MANIFEST
PENDING='hive_tithe_r7_ledger_pending.mdl'
REPORT='hive_tithe_r7_ledger_report.mdl'
def snapshots(root):
    # Include metadata so no-write conditions distinguish byte-identical replacements.
    return {p.relative_to(root).as_posix():(p.lstat().st_mode,p.lstat().st_ino,p.lstat().st_mtime_ns,p.lstat().st_size,
              os.readlink(p) if p.is_symlink() else H(p.read_bytes()) if p.is_file()else None)
            for p in root.rglob('*')}
def main():
    p=argparse.ArgumentParser()
    for k in ('base','tested','donors','writer','r7-source','r7-proof','work'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.work.mkdir()
    original,_=read_exact_directory(a.donors);expected,details=derive(original)
    assert len(details)==7
    donor_before=snapshots(a.donors);base_before=inventory(a.base);tested_before=inventory(a.tested)
    assert base_before['hive-build-manifest.json'][1]==BASE_MANIFEST and tested_before['hive-build-manifest.json'][1]==CANDIDATE_MANIFEST
    writer=load_writer(a.writer);assert writer.verify_manifest(a.base) and writer.verify_manifest(a.tested)
    # Two independent process-level reproductions from exact same original A,
    # neither starts from candidate B, and each executes actual stage script.
    reps=[]
    for i in (1,2):
        out=a.work/f'reproduction-{i}';q=subprocess.run([sys.executable,'-B',str(XASH/'stage_tithe_r59_release.py'),'--base',str(a.base),'--out',str(out),'--donors',str(a.donors),'--manifest-writer',str(a.writer)],check=True,capture_output=True,text=True)
        proof=json.loads(q.stdout);assert proof['status']=='exact-R59-tested-candidate-not-publication'
        v=inventory(out);assert v==tested_before and verify_shift(out,v) and writer.verify_manifest(out)
        assert all((out/k).read_bytes()==(a.tested/k).read_bytes() for k in v)
        assert {k for k in v if v[k]!=base_before[k]}==CHANGED
        assert all((out/k).stat().st_ino!=(a.base/k).stat().st_ino for k in v)
        before=snapshots(out);assert apply_tithe_r59_to_output(out,a.donors)['status']=='already-corrected-no-write';assert snapshots(out)==before
        reps.append(proof)
    assert reps[0]==reps[1]
    # Original independent alternate encoder and tracked decoder, no newly committed binaries.
    old_validator=a.r7_source/'validate_tithe_mdl.py'
    assert G(old_validator.read_bytes())=='0f0241af997442a59d7df6d76f4e318b5dd0b835'
    assert G((a.r7_proof/'authored-geometry.json').read_bytes())=='3b9cb50f462b93751626c19972e283383ef29225'
    assert G((a.r7_proof/'native-mdl-validation.json').read_bytes())=='e703357e479bc5421999e4d33ecfd47b4bd1c0e8'
    sys.path.insert(0,str(a.r7_source));from independent_verify import reproduce,verify_original_decoder
    native={};rep=a.work/'reproduction-1'/PREFIX
    for name in sorted(set(CORRECTED)-{'manifest.json'}):
        b=original[name];assert reproduce(b)==expected[name]==(rep/name).read_bytes()
        proof=verify_original_decoder(a.donors/name,rep/name)
        t=subprocess.run([sys.executable,'-B',str(HERE/'test_negative.py'),str(a.donors/name)],check=True,capture_output=True,text=True);negative=json.loads(t.stdout);assert negative['count']==22
        native[name]={'sha256':H(expected[name]),'alternateEncoderByteExact':True,'originalDecoder':proof,'negative':negative}
    assert len(native)==7
    # Original all-11-file verifier exercised with exact legacy geometry and proofs.
    old_full=json.loads((a.r7_proof/'native-mdl-validation.json').read_bytes())
    for name,src in [('original',a.donors),('corrected',rep)]:
        root=a.work/f'validator-{name}';(root/PREFIX).parent.mkdir(parents=True)
        shutil.copytree(src,root/PREFIX);(root/'proof').mkdir()
        shutil.copy2(a.r7_proof/'authored-geometry.json',root/'proof/authored-geometry.json')
        q=subprocess.run([sys.executable,'-B',str(old_validator),str(root)],check=True,capture_output=True,text=True)
        (a.work/f'validator-{name}.log').write_text(q.stdout)
        value=json.loads((root/'proof/native-mdl-validation.json').read_bytes())
        assert value['status']=='pass' and value['modelCount']==11
        if name=='original':assert value==old_full
        else:
            assert {k:v for k,v in value.items()if k!='models'}=={k:v for k,v in old_full.items()if k!='models'}
            prev={x['id']:x for x in old_full['models']}
            for row in value['models']:
                old=prev[row['id']];assert {k:v for k,v in row.items()if k!='sha256'}=={k:v for k,v in old.items()if k!='sha256'}
                assert row['sha256']==H(expected[row['id']+'.mdl'])
    # Preflight corruption cases; compare inode/time/content snapshots before/after rejection.
    names=[]
    def reject(name,mutate=None,mutate_donor=None,out_arg=None,donor_arg=None):
        with tempfile.TemporaryDirectory(dir=a.work,prefix='reject-') as td:
            td=Path(td);out=td/'output';d=td/'donor';(out/PREFIX).parent.mkdir(parents=True);shutil.copytree(a.donors,out/PREFIX);shutil.copytree(a.donors,d)
            if mutate:mutate(out/PREFIX)
            if mutate_donor:mutate_donor(d)
            before=snapshots(td)
            try:apply_tithe_r59_to_output(out_arg(out,d)if out_arg else out,donor_arg(out,d)if donor_arg else d)
            except (ValueError,FileNotFoundError,NotADirectoryError):pass
            else:raise AssertionError('unsafe package unexpectedly accepted '+name)
            assert snapshots(td)==before,'failed input caused write '+name
            names.append(name)
    def mutate_bytes(p):b=bytearray(p.read_bytes());b[-1]^=1;p.write_bytes(b)
    def mutate_manifest(path,fn):
        p=path/'manifest.json';j=json.loads(p.read_bytes());fn(j);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
    reject('mixed-one-model',lambda r:(r/PENDING).write_bytes(expected[PENDING]))
    reject('mixed-only-manifest',lambda r:(r/'manifest.json').write_bytes(expected['manifest.json']))
    reject('corrupt-model-same-length',lambda r:mutate_bytes(r/PENDING))
    reject('short-model',lambda r:(r/PENDING).write_bytes(original[PENDING][:-1]))
    reject('wrong-model-under-name',lambda r:(r/PENDING).write_bytes(original[REPORT]))
    reject('missing-model',lambda r:(r/PENDING).unlink())
    reject('extra-file',lambda r:(r/'extra.mdl').write_bytes(b'extra'))
    reject('manifest-role-change',lambda r:mutate_manifest(r,lambda j:j['entries'][0].update(kind='wrong')))
    reject('manifest-hash-change',lambda r:mutate_manifest(r,lambda j:j['entries'][0].update(sha256='0'*64)))
    reject('manifest-size-change',lambda r:mutate_manifest(r,lambda j:j['entries'][0].update(bytes=1)))
    reject('manifest-anchor-change',lambda r:mutate_manifest(r,lambda j:j['entries'][0].update(anchor=[0,0,0])))
    def symlink_file(r):p=r/PENDING;p.unlink();p.symlink_to(r/REPORT)
    def hardlink_file(r):p=r/PENDING;p.unlink();os.link(r/REPORT,p)
    reject('output-symlink',symlink_file);reject('output-hardlink',hardlink_file)
    reject('donor-symlink',mutate_donor=symlink_file);reject('donor-hardlink',mutate_donor=hardlink_file)
    reject('donor-corrupt',mutate_donor=lambda r:mutate_bytes(r/PENDING))
    reject('donor-shorten',mutate_donor=lambda r:(r/PENDING).write_bytes(original[PENDING][:-1]))
    reject('donor-wrong-name',mutate_donor=lambda r:(r/PENDING).rename(r/'unknown.mdl'))
    reject('donor-manifest-corrupt',mutate_donor=lambda r:mutate_bytes(r/'manifest.json'))
    reject('donor-is-output-native-directory',donor_arg=lambda o,d:o/PREFIX)
    reject('unsafe-traversal',out_arg=lambda o,d:o/'..'/'output')
    def symlink_dir(r):
        old=r.with_name('actual');r.rename(old);r.symlink_to(old,target_is_directory=True)
    reject('symlink-prefix-directory',symlink_dir)
    reject('symlink-donor-directory',mutate_donor=symlink_dir)
    # Fully exact corrected set idempotence; unknown extra/mix still fail before changes above.
    assert snapshots(a.donors)==donor_before and inventory(a.base)==base_before and inventory(a.tested)==tested_before
    print(json.dumps({'status':'PASS-exact-source-proposal','reproductions':reps,'all485ExactActualB':True,'twoIndependentProcesses':True,'alreadyCorrectedNoWriteInodeTimeBytes':True,'native':native,'oldFull11ValidatorPass':True,'correctedFull11ValidatorPass':True,'packageNegativeCount':len(names),'packageNegatives':names,'allOriginalDonorsAndAAndBImmutable':True},indent=2))
if __name__=='__main__':main()
