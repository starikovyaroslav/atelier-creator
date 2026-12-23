"""Recreate the static proof-of-concept model from the actual Atelier source."""
from pathlib import Path
from PIL import Image
import argparse, subprocess, shutil
root=Path(__file__).resolve().parents[1];src=root/'wasm-lab/source'
p=argparse.ArgumentParser();p.add_argument('--studiomdl',required=True,type=Path);p.add_argument('--blender',default='blender');a=p.parse_args()
src.mkdir(parents=True,exist_ok=True)
subprocess.run(['node',str(root/'tools/wasm-character.mjs')],check=True,cwd=root)
for name in ['suit','ponytail01','eyes']:
    im=Image.open(root/'src/assets'/f'{name}.webp').convert('RGB').resize((256,256))
    im.quantize(colors=256).save(src/f'{name}.bmp')
subprocess.run([a.blender,'-b','-t','2','-P',str(root/'tools/wasm-character-blender.py')],check=True,cwd=root)
subprocess.run([str(a.studiomdl.resolve()),'atelier_statue.qc'],check=True,cwd=src)
dest=root/'wasm-lab/game/models';dest.mkdir(parents=True,exist_ok=True)
shutil.copy2(src/'atelier_statue.mdl',dest/'atelier_statue.mdl')
