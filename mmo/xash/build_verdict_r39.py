"""Deterministic original Blender R39 tribunal exporter, source-only."""
from pathlib import Path
import argparse,os,shutil,subprocess,sys,tempfile,hashlib
from verdict_r39_package import verified_verdict_r39_files
XASH=Path(__file__).resolve().parent;source=XASH/'art-pipeline/verdict-r39'
p=argparse.ArgumentParser();p.add_argument('--regenerate-blender',action='store_true',help='Reauthor all model meshes and original maps with Blender scripts')
a=p.parse_args()
out=Path(os.environ.get('VERDICT_R39_OUT',XASH/'.build/chapters/verdict/r39-tribunal')).resolve()
with tempfile.TemporaryDirectory(prefix='verdict-r39-') as tmp:
    tmp=Path(tmp)
    for folder in ('art','kit','tools','native'):(tmp/folder).mkdir()
    for name in ('materials.py','model.py','studio.py','export.py'):shutil.copyfile(source/'tools'/name,tmp/'tools'/name)
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PWD':str(tmp)}
    if a.regenerate_blender:
        font=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
        if not font.is_file() or hashlib.sha256(font.read_bytes()).hexdigest()!='a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890':raise SystemExit('Original DejaVu Sans Bold font required for exact R39 authoring (see FONT-LICENSE.txt)')
        subprocess.run([sys.executable,'tools/materials.py'],cwd=tmp,env=env,check=True)
        subprocess.run(['blender','-b','-t','2','--factory-startup','--python-exit-code','1','-P',str(tmp/'tools/model.py')],cwd=tmp,env=env,check=True)
    else:
        for name in (*source.glob('kit/*.npz'),source/'kit/scene.json',*source.glob('art/*.png')):
            shutil.copyfile(name,tmp/name.relative_to(source))
    subprocess.run([sys.executable,'tools/export.py'],cwd=tmp,env=env,check=True)
    files=verified_verdict_r39_files(tmp/'native')
    out.mkdir(parents=True,exist_ok=True)
    for path,name in files:shutil.copyfile(path,out/name)
print('Verified original R39 tribunal assets:',out)
