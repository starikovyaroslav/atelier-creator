"""Rebuild R41 roles from pinned original R37B2 donor Blender sources and V79 native bytes."""
import argparse,tempfile,subprocess,shutil,os
from pathlib import Path
from r41_roles_package import verified_r41_files
XASH=Path(__file__).resolve().parent;source=XASH/'art-pipeline/r41-roles';kit=XASH/'art-pipeline/r37b-late-motion/kit'
parser=argparse.ArgumentParser();parser.add_argument('--base-dist',required=True,type=Path,help='Exact verified V79 native distribution (published checked parent).');args=parser.parse_args();base=args.base_dist.resolve();out=Path(os.environ.get('R41_ROLES_OUT',XASH/'.build/chapters/r41-roles')).resolve()
with tempfile.TemporaryDirectory(prefix='hive-r41-role-rebuild-') as name:
 d=Path(name);shutil.copytree(source/'tools',d/'tools');env={**os.environ,'R41_BASE_DIST':str(base),'R41_DONOR_KIT':str(kit)};subprocess.run(['bash','tools/rebuild.sh'],cwd=d,env=env,check=True)
 files=verified_r41_files(d/'native',base/'xash/worlds/hive/vox/hive_vox.bsp',base/'xash/worlds/hive/verdict/hive_verdict.bsp');out.mkdir(parents=True,exist_ok=True)
 if any(p.name not in {n for _,n in files} for p in out.iterdir()):raise SystemExit('R41 output contains unrelated files; use a clean directory')
 for p,n in files:shutil.copyfile(p,out/n)
 verified_r41_files(out,base/'xash/worlds/hive/vox/hive_vox.bsp',base/'xash/worlds/hive/verdict/hive_verdict.bsp')
 print('R41 native exact role package:',out)
