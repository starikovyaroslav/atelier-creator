"""Deterministic Blender-authored R37B late variants using exact approved source role MDLs; source-only."""
from pathlib import Path
import argparse,os,shutil,subprocess,sys,tempfile,json
from epilogue_r37b_package import verified_epilogue_r37b_files
XASH=Path(__file__).resolve().parent;source=XASH/'art-pipeline/r37b-late-motion'
parser=argparse.ArgumentParser();parser.add_argument('--base-dist',required=True,type=Path,help='Existing authorized staged distribution with exact approved Shift/Tithe role MDLs; inputs validated by SHA/format.');parser.add_argument('--regenerate-blender',action='store_true',help='Reauthor seven exact action clips from original editable rig with deterministic Blender script; otherwise reopen reviewed edited Blender action stacks.');args=parser.parse_args();base=args.base_dist.resolve();out=Path(os.environ.get('EPILOGUE_R37B_OUT',XASH/'.build/chapters/epilogue/r37b-late')).resolve()
with tempfile.TemporaryDirectory(prefix='epilogue-r37b-') as name:
 d=Path(name)
 for folder in ('source','kit','tools','brief','work','native','proof'):(d/folder).mkdir()
 for f in ('extract.py','skin.py','blender.py','readblend.py','encode.py'):shutil.copyfile(source/'tools'/f,d/'tools'/f)
 for f in ('native-cast-audit.json','source-pins.json'):shutil.copyfile(source/'brief'/f,d/'brief'/f)
 env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PWD':str(d)}
 subprocess.run([sys.executable,'tools/extract.py',str(base)],cwd=d,env=env,check=True)
 if args.regenerate_blender:
  for f in sorted((source/'source').glob('*.blend')):shutil.copyfile(f,d/'source'/f.name)
  subprocess.run(['blender','-b','-t','2','--factory-startup','--python-exit-code','1','-P',str(d/'tools/blender.py')],cwd=d,env=env,check=True)
 else:
  for f in sorted((source/'kit').iterdir()):
   if f.suffix in ('.blend','.json'):shutil.copyfile(f,d/'kit'/f.name)
 subprocess.run(['blender','-b','-t','2','--factory-startup','--python-exit-code','1','-P',str(d/'tools/readblend.py')],cwd=d,env=env,check=True)
 subprocess.run([sys.executable,'tools/encode.py',str(base)],cwd=d,env=env,check=True)
 refs=json.loads((source/'proof/references.json').read_text());manifest=json.loads((d/'native/manifest.json').read_text())
 for row in manifest['models']:
  style=row['sourceStyle'];original=refs[style];assert original['sha']==row['sourceSHA'] and original['draw']==row['draw'];row['hash']=row['sha'][:20]
  row['profiles']={k:{q:v[q] for q in ['distance','heading']} for k,v in json.loads((d/'kit'/f'{style}.json').read_text()).items()};row['sourceURI']=original['uri']
 (d/'native/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 files=verified_epilogue_r37b_files(d/'native',base/'xash/worlds/hive/epilogue/hive_epilogue.bsp');out.mkdir(parents=True,exist_ok=True)
 for path,name in files:shutil.copyfile(path,out/name)
print('Verified original Blender late-only role exports:',out)
