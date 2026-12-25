#!/usr/bin/env python3
'''Current native Arrakis R8. Generate exact pinned R5 materials/sky/base,
R6 distant macro terrain, R7 physical flank rocks, R8 exact material-only floor. CLI compatibility:
--output PATH [--tools VHLT_BIN_DIR] [--assets PATH].'''
import argparse,subprocess,sys,shutil,tempfile,json,hashlib
from pathlib import Path
from fetch_arrakis_r5_assets import acquire
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--tools',type=Path);p.add_argument('--assets',type=Path);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
 assets=a.assets.resolve() if a.assets else acquire(ROOT/'.build/arrakis-r5-source-assets')
 with tempfile.TemporaryDirectory(prefix='arrakis-native-bases-',dir=out.parent) as tmp:
  base5=Path(tmp)/'r5';base6=Path(tmp)/'r6';subprocess.run([sys.executable,str(ROOT/'build_arrakis_r5.py'),'--output',str(base5),'--assets',str(assets)],check=True)
  subprocess.run([sys.executable,str(ROOT/'build_arrakis_r6.py'),'--base',str(base5),'--output',str(base6)],check=True)
  args=[sys.executable,str(ROOT/'build_arrakis_r7.py'),'--base',str(base6),'--output',str(out)]
  if a.tools:args+=['--tools',str(a.tools.resolve())]
  subprocess.run(args,check=True)
  for name in ('materials','sky'):shutil.copytree(base5/name,out/name,dirs_exist_ok=True)
  floor=Path(tmp)/'r8-floor';subprocess.run([sys.executable,str(ROOT/'art-pipeline/arrakis-r8/build_floor_material.py'),'--assets',str(assets),'--out',str(floor),'--base-bsp',str(out/'arrakis_basin.bsp')],check=True)
  for name in ('arrakis_basin.bsp','AR_FLOOR.tga','AR_FLOOR_normal.tga'):
   target=out/name if name.endswith('.bsp') else out/'materials'/name
   shutil.copy2(floor/name,target)
  manifest=out/'materials/manifest.json';rows=json.loads(manifest.read_text())
  for e in rows:
   if e['file'] in ('AR_FLOOR.tga','AR_FLOOR_normal.tga'):
    f=out/'materials'/e['file'];e.update(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
  manifest.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
