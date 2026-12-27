"""Deterministic original Blender watershed export. Source only, verified reviewed model bytes."""
from pathlib import Path
import tempfile,subprocess,sys,os,shutil
from arrakis_r35_package import verified_arrakis_r35_files
XASH=Path(__file__).resolve().parent
out=Path(os.environ.get('ARRAKIS_R35_OUT',XASH/'.build/arrakis/watershed')).resolve()
with tempfile.TemporaryDirectory(prefix='arrakis-r35-') as tmp:
    subprocess.run([sys.executable,str(XASH/'art-pipeline/arrakis-r35/tools/export_native.py'),tmp],check=True)
    files=verified_arrakis_r35_files(Path(tmp));out.mkdir(parents=True,exist_ok=True)
    for path,name in files:shutil.copyfile(path,out/name)
print('Verified original R35 watershed assets:',out)
