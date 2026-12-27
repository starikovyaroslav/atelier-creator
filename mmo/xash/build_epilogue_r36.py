"""Deterministic Blender-original R36 district native export, source-only."""
from pathlib import Path
import argparse,os,shutil,subprocess,sys,tempfile
from epilogue_r36_package import verified_epilogue_r36_files
XASH=Path(__file__).resolve().parent;source=XASH/'art-pipeline/epilogue-r36'
p=argparse.ArgumentParser();p.add_argument('--regenerate-blender',action='store_true',help='Reauthor all evaluated meshes and procedural maps from deterministic original Blender/atlas scripts')
a=p.parse_args()
out=Path(os.environ.get('EPILOGUE_R36_OUT',XASH/'.build/chapters/epilogue/r36-district')).resolve()
with tempfile.TemporaryDirectory(prefix='epilogue-r36-') as tmp:
    tmp=Path(tmp)
    for folder in ('art','kit','base','tools','native'):(tmp/folder).mkdir()
    for name in ('native-audit.json','epilogue-native-faces.json'):shutil.copyfile(source/'base'/name,tmp/'base'/name)
    for name in ('atlas.py','model.py','studio.py','export.py','check_native.py'):shutil.copyfile(source/'tools'/name,tmp/'tools'/name)
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PWD':str(tmp)}
    if a.regenerate_blender:
        subprocess.run([sys.executable,'tools/atlas.py'],cwd=tmp,env=env,check=True)
        subprocess.run(['blender','-b','-t','2','--factory-startup','--python-exit-code','1','-P',str(tmp/'tools/model.py')],cwd=tmp,env=env,check=True)
    else:
        for name in (*source.glob('kit/*.npz'),source/'kit/scene.json',*source.glob('art/*.png')):
            shutil.copyfile(name,tmp/name.relative_to(source))
    subprocess.run([sys.executable,'tools/export.py'],cwd=tmp,env=env,check=True)
    subprocess.run([sys.executable,'tools/check_native.py','native'],cwd=tmp,env=env,check=True,stdout=subprocess.DEVNULL)
    files=verified_epilogue_r36_files(tmp/'native');out.mkdir(parents=True,exist_ok=True)
    for path,name in files:shutil.copyfile(path,out/name)
print('Verified original R36 district assets:',out)
