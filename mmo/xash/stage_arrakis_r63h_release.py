#!/usr/bin/env python3
"""R63h exact isolated tested candidate stage; no commit, release seal or publish."""
if not __debug__:raise RuntimeError('Assertions must remain enabled')
import argparse,hashlib,json,os,shutil,stat
from pathlib import Path
from arrakis_r63h_package import apply_arrakis_r63h_to_output, normal_directory,regular_file,disjoint,need,H,fmt,load_writer,PINS,AP,PP,BM,SM
HERE=Path(__file__).absolute().parent
BASE_COMMIT=PINS['liveBase'];BASE_MANIFEST=PINS['oldBuild'];CANDIDATE_MANIFEST=PINS['candidateBuild'];CANDIDATE_SHIFT=PINS['candidateShift'];CHANGED={AP,PP,BM,SM}
def inventory(root):
 root=normal_directory(root);records={}
 for p in root.rglob('*'):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):continue
  q=regular_file(p);b=p.read_bytes();need(len(b)==q.st_size,'stage length changed');records[p.relative_to(root).as_posix()]=(len(b),H(b))
 return records
def verify_shift(root,records):
 raw=(root/SM).read_bytes();j=json.loads(raw);need(fmt(j)==raw,'shift inventory canonical bytes');rows=j['files'];d={x['path']:(x['bytes'],x['sha256'])for x in rows};need(len(d)==len(rows)and d=={k:v for k,v in records.items()if k not in {BM,SM}},'shift inventory exact');return j
def stage(base,out,donors,writer_path):
 base=normal_directory(base);donors=normal_directory(donors);out=Path(out).absolute();need(not os.path.lexists(out),'output already exists');normal_directory(out.parent);disjoint(base,out);disjoint(donors,out);disjoint(base,donors);disjoint(HERE.parent.parent,out)
 writer=load_writer(writer_path);a=inventory(base);need((len(a),sum(x[0]for x in a.values()),a[BM][1],a[SM][1])==(485,PINS['oldBytes'],BASE_MANIFEST,PINS['oldShift']),'exact V87 baseline');v=writer.verify_manifest(base);need(v['sourceCommit']==BASE_COMMIT and fmt(v)==(base/BM).read_bytes(),'exact baseline source commit and writer readback');j=verify_shift(base,a);need(v['declaredAssetHashesVerified']==311 and v['materialTransport']['logicalMaterialsVerified']==173,'baseline nested/material integrity')
 shutil.copytree(base,out,copy_function=shutil.copy2,symlinks=False);need(inventory(out)==a and all((base/k).stat().st_ino!=(out/k).stat().st_ino for k in a),'fresh isolated exact original copy')
 result=apply_arrakis_r63h_to_output(out,donors,writer_path);need(result['status']=='corrected','exact all-old isolated staged payload required');mid=inventory(out);need(set(mid)==set(a)and {k for k in a if a[k]!=mid[k]}=={AP,PP},'only expected new payloads')
 for row in j['files']:
  k=row['path']
  if k in (AP,PP):row.update(bytes=mid[k][0],sha256=mid[k][1])
 j['kind']='private-v87-r63h-arrakis-sky-candidate-unpublished';j['r63hCandidate']={'baseManifestSha256':BASE_MANIFEST,'sourceCommit':BASE_COMMIT,'generatedSourceSha256':PINS['frozenArtSource']['sha256'],'offlineProofArchiveSha256':PINS['offlineProofArchiveSha256'],'skyArchiveSha256':result['skySHA'],'profileSha256':result['profileSHA'],'scope':'Frozen generated cloud base plus exact R12 source sun q layer, original down/terrain/horizon and saturated disc core exact; actual candidate pending, no runtime, BSP, model, sound, state, effects or physics changes.'}
 (out/SM).write_bytes(fmt(j));need(H((out/SM).read_bytes())==CANDIDATE_SHIFT,'exact tested shift inventory');final=writer.write_manifest(out,BASE_COMMIT);need(writer.verify_manifest(out)==final,'authoritative transport inventory verification');b=inventory(out);need((len(b),sum(x[0]for x in b.values()),b[BM][1])==(485,PINS['candidateBytes'],CANDIDATE_MANIFEST),'exact actual candidate manifest and bytes');need(set(a)==set(b)and {k for k in a if a[k]!=b[k]}==CHANGED,'four exact path changes');verify_shift(out,b);need(final['fileCount']==484 and final['totalBytes']==249369250 and final['declaredAssetHashesVerified']==311 and final['materialTransport']==result['transport'],'nested/transport counts exact');need(inventory(base)==a and writer.verify_manifest(base)==v and all((base/k).stat().st_ino!=(out/k).stat().st_ino for k in a),'original baseline immutable and fresh output')
 return {'status':'exact-R63h-tested-sky-candidate-not-publication','baseCommit':BASE_COMMIT,'physicalFiles':len(b),'physicalBytes':sum(x[0]for x in b.values()),'buildManifest':b[BM][1],'shiftManifest':b[SM][1],'sky':result['skySHA'],'profile':result['profileSHA'],'nestedHashes':final['declaredAssetHashesVerified'],'logicalMaterials':final['materialTransport']['logicalMaterialsVerified'],'onlyChanges':{k:{'A':a[k],'B':b[k]}for k in sorted(CHANGED)},'originalImmutable':True,'sourceWriterGitBlob':PINS['trackedInputs']['mmo/xash/art-pipeline/material-transport/production_manifest.py']['gitBlob']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--donors',type=Path,default=HERE/'art-pipeline/arrakis-r12');p.add_argument('--manifest-writer',type=Path,default=HERE/'art-pipeline/material-transport/production_manifest.py');a=p.parse_args();print(json.dumps(stage(a.base,a.out,a.donors,a.manifest_writer),indent=2))
