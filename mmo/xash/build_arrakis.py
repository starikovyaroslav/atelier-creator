#!/usr/bin/env python3
'''Current native Arrakis R6: generate pinned R5 exact materials/sky/base map,
then compile R6 original distant macro terrain; no unrelated game state.
Backward compatible --output PATH [--tools VHLT_BIN_DIR] [--assets PATH].'''
import argparse,subprocess,sys,shutil,tempfile
from pathlib import Path
from fetch_arrakis_r5_assets import acquire
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--tools',type=Path);p.add_argument('--assets',type=Path);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
 assets=a.assets.resolve() if a.assets else acquire(ROOT/'.build/arrakis-r5-source-assets');
 with tempfile.TemporaryDirectory(prefix='arrakis-r5-base-',dir=out.parent) as tmp:
  base=Path(tmp);subprocess.run([sys.executable,str(ROOT/'build_arrakis_r5.py'),'--output',str(base),'--assets',str(assets)],check=True)
  args=[sys.executable,str(ROOT/'build_arrakis_r6.py'),'--base',str(base),'--output',str(out)]
  if a.tools:args+=['--tools',str(a.tools.resolve())]
  subprocess.run(args,check=True)
  for name in ('materials','sky'):shutil.copytree(base/name,out/name,dirs_exist_ok=True)
