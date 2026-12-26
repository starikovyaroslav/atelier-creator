from pathlib import Path
import json,hashlib,os,shutil,sys,subprocess,difflib
r=Path(__file__).resolve().parent;root=r.parent;base=r/'qa-r23-v63';src=r/'work/source';work=r/'work-v2/source';out=r/'qa-r23-v63-v2';assert not out.exists()
sys.path.insert(0,str(root/'hive-transport-shards'));from production_manifest import verify_manifest,write_manifest
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();prior=json.load(open(r/'stage-r23-v63.proof.json'));assert H(base/'hive-build-manifest.json')==prior['manifest']
for p in src.rglob('*'):
 if p.is_file() and not p.is_symlink() and 'node_modules' not in p.parts:
  q=work/p.relative_to(src);assert q.is_file()
  if p.name!='shift-vii-runtime.mjs':assert H(p)==H(q),p
a=(src/'mmo/xash/view/shift-vii-runtime.mjs').read_text();b=(work/'mmo/xash/view/shift-vii-runtime.mjs').read_text()
changes=list(difflib.unified_diff(a.splitlines(),b.splitlines(),n=0));removed=[x for x in changes if x.startswith('-') and not x.startswith('---')];added=[x for x in changes if x.startswith('+') and not x.startswith('+++')];assert len(removed)==2 and len(added)==1 and 'rationAllocation' in removed[0] and 'openJournal' in removed[1] and 'openJournal' in added[0];assert 'Собранные материалы и источник каждого наблюдения.' in added[0]
vv=work/'mmo/xash/view';(vv/'runtime/hive.js').unlink()
expr="import {build} from 'esbuild';await build({entryPoints:[process.argv[1]],bundle:true,format:'esm',platform:'browser',outfile:process.argv[2],logLevel:'error'});"
subprocess.run(['node','--input-type=module','-e',expr,'mmo/xash/view/loader.mjs','mmo/xash/view/runtime/hive.js'],cwd=work,check=True)
# Exact source-only UI delta should remain two bundle hunks, no other code changes.
a2=(src/'mmo/xash/view/runtime/hive.js').read_text();b2=(vv/'runtime/hive.js').read_text();hunks=[x for x in difflib.unified_diff(a2.splitlines(),b2.splitlines(),n=0) if x.startswith('@@')]
assert len(hunks)==2,hunks
shutil.copytree(base,out,copy_function=os.link);f=out/'xash/runtime/hive.js';f.unlink();os.link(vv/'runtime/hive.js',f)
m=json.load(open(out/'shift-lab-manifest.json'));(out/'shift-lab-manifest.json').unlink();(out/'hive-build-manifest.json').unlink();m.update(kind='private-r23-v2-journal-top-summary-v63-candidate',r23V1ActualCandidateManifest=prior['manifest'],r23ActualStatus='V1 both native branches pass; V2 UI-only actual pending');m['files']=[dict(path=f.relative_to(out).as_posix(),bytes=f.stat().st_size,sha256=H(f)) for f in sorted(out.rglob('*')) if f.is_file()]
(out/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(out,prior['base']);v=verify_manifest(out)
a={f.relative_to(base).as_posix():H(f) for f in base.rglob('*') if f.is_file()};b={f.relative_to(out).as_posix():H(f) for f in out.rglob('*') if f.is_file()};assert set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'xash/runtime/hive.js','hive-build-manifest.json','shift-lab-manifest.json'};assert v['declaredAssetHashesVerified']==252 and v['materialTransport']['logicalMaterialsVerified']==173
proof={**prior,'status':'R23_V2_UI_ONLY_TOP_JOURNAL_SUMMARY_OFFLINE','manifest':b['hive-build-manifest.json'],'shiftManifest':b['shift-lab-manifest.json'],'runtime':b['xash/runtime/hive.js'],'v1ActualCandidateManifest':prior['manifest'],'v1ActualRuntime':prior['runtime'],'v1SourceVsV2OnlyJournalTwoHunks':hunks,'v1SourceVsV2OnlyJournalSummary':True,'oldNoChoiceJournalExact':True,'expandedBytes':sum(x.stat().st_size for x in out.rglob('*') if x.is_file())}
proof['sourceModules']['mmo/xash/view/shift-vii-runtime.mjs']=H(vv/'shift-vii-runtime.mjs')
(r/'stage-r23-v63-v2.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
