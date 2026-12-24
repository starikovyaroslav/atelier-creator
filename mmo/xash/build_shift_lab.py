"""Rebuild R1 internal QA from a verified earlier standalone release.

No external game data, no deployment, no new runtime binary. The supplied
release is never modified. Requires the pinned VHLT tools, original JS glue
prepared and npm ci, and the release from an authorized local checkout.
"""
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from build_shift_vii import generate, compile_map
from build_movement_lab import build as movement
from production_manifest import verify_manifest, digest

ROOT=Path(__file__).resolve().parent

def build(release, output, tools, native_sdk_build=None, art=False, cast_dir=None):
    release=release.resolve()
    output=output.resolve()
    tools=tools.resolve()
    if output.exists() or release==output or release in output.parents:
        raise ValueError('New independent lab directory required')
    if cast_dir and not art:raise ValueError("Cast requires art pass")
    old=verify_manifest(release)
    subprocess.run(['node',str(ROOT/'bundle_runtime.mjs')],check=True)
    # Stage in a sibling directory; no partially generated output on failure.
    with tempfile.TemporaryDirectory(dir=output.parent,prefix='shift-lab-') as tmp:
        staging=Path(tmp)/'dist'
        native=Path(tmp)/'shift'
        motion=Path(tmp)/'movement'
        story=Path(tmp)/'story'
        panel=Path(tmp)/'panel'
        ration=Path(tmp)/'ration'
        generate(native,release/'xash/atrium/materials')
        compile_map(native,tools)
        generate(story,release/'xash/atrium/materials',True)
        compile_map(story,tools,True)
        if art:
            from shift_materials import generate as generate_materials
            art_materials=Path(tmp)/'art-materials';art_bsp=Path(tmp)/'art-bsp';hero=Path(tmp)/'hero'
            generate_materials(art_materials)
            from pack_shift_materials import pack as pack_materials
            pack_materials(art_materials)
            generate(art_bsp,art_materials,True,True)
            compile_map(art_bsp,tools,True,True)
            subprocess.run(['node',str(ROOT/'build_shift_hero.mjs')],cwd=ROOT.parent.parent,env={**os.environ,'HIVE_SHIFT_HERO_OUT':str(hero)},check=True)
        movement(motion,native/'shift-vii.wad',tools)
        subprocess.run(['node',str(ROOT/'build_shift_panel.mjs')],cwd=ROOT.parent.parent,env={**os.environ,'HIVE_SHIFT_PANEL_OUT':str(panel)},check=True)
        subprocess.run(['node',str(ROOT/'build_shift_ration.mjs')],cwd=ROOT.parent.parent,env={**os.environ,'HIVE_SHIFT_RATION_OUT':str(ration)},check=True)
        shutil.copytree(release,staging)
        # A lab must not carry a stale production manifest.
        (staging/'hive-build-manifest.json').unlink()
        dest=staging/'xash/shift'
        dest.mkdir(exist_ok=True)
        shutil.copy2(ROOT/'art-source/shift-title-v1.webp',dest/'shift-title-v1.webp')
        shutil.copytree(panel,dest/'panel')
        shutil.copytree(ration,dest/'ration')
        if art:
            shutil.copy2(art_bsp/'hive_shift_vii_art.bsp',dest/'hive_shift_vii_art.bsp')
            shutil.copytree(art_materials,dest/'materials')
            shutil.copytree(hero,dest/'hero')
            if cast_dir:
                cast=json.loads((cast_dir/'manifest.json').read_text())
                expected={'default','shift-clerk','shift-ivo','shift-witness','shift-rem','shift-guard','shift-resident','shift-ration'}
                if {m['style'] for m in cast}!=expected or len(cast)!=8:raise ValueError('Invalid Shift cast roster')
                for m in cast:
                    name=m['file'];p=cast_dir/name
                    if name!='a_'+m['hash']+'.mdl' or Path(name).name!=name or not p.is_file() or p.stat().st_size>2**21 or p.read_bytes()[:8]!=b'IDST\x0a\x00\x00\x00' or digest(p)!=m['sha']:raise ValueError('Invalid Shift cast '+name)
                shutil.copytree(cast_dir,dest/'cast')
        for p in (native/'hive_shift_vii_r1.bsp',story/'hive_shift_vii_story.bsp',motion/'hive_movement_lab.bsp'):
            shutil.copy2(p,dest/p.name)
        for p in (ROOT/'view/runtime/hive.js',ROOT/'view/runtime/model-export.js'):
            shutil.copy2(p,staging/'xash/runtime'/p.name)
        if native_sdk_build:
            for source,name in (('cl_dll/client_emscripten_wasm32.wasm','hive_client.wasm'),('dlls/hl_emscripten_wasm32.wasm','hive_arrival_server.wasm')):
                binary=native_sdk_build/source
                if not binary.is_file() or binary.read_bytes()[:4]!=b'\0asm':raise ValueError('Expected compiled native WASM '+source)
                if name=='hive_arrival_server.wasm' and any(marker not in binary.read_bytes() for marker in (b'HIVE_ORIGINAL_BOOTSTRAP_NATIVE',b'HIVE_SHIFT_GATE_NATIVE')):raise ValueError('Server missing authored original-data or Shift gate adapter')
                shutil.copy2(binary,staging/'xash/runtime'/name)
        for name in ('campaign.css','index.html'):
            shutil.copy2(ROOT/'view'/name,staging/'xash'/name)
        files=('xash/shift/shift-title-v1.webp','xash/shift/hive_shift_vii_r1.bsp','xash/shift/hive_shift_vii_story.bsp','xash/shift/hive_movement_lab.bsp','xash/runtime/hive.js','xash/runtime/model-export.js','xash/campaign.css','xash/index.html')
        if art:files+=('xash/shift/hive_shift_vii_art.bsp',)+tuple(p.relative_to(staging).as_posix() for p in sorted(list((dest/'materials').glob('*'))+list((dest/'hero').glob('*'))))
        if cast_dir:files+=tuple(p.relative_to(staging).as_posix() for p in sorted((dest/'cast').glob('*')))
        if native_sdk_build:files+=('xash/runtime/hive_client.wasm','xash/runtime/hive_arrival_server.wasm')
        files=files+tuple(p.relative_to(staging).as_posix() for p in sorted(list((dest/'panel').glob('*'))+list((dest/'ration').glob('*'))))
        report={'kind':'internal-native-QA-not-production','baseSourceCommit':old['sourceCommit'],
                'baseManifestSha256':digest(release/'hive-build-manifest.json'),'nativeGateAdapterCandidate':bool(native_sdk_build),
                'changedFiles':{p:digest(staging/p) for p in files},
                'files':[{'path':p.relative_to(staging).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(staging.rglob('*')) if p.is_file()]}
        (staging/'shift-lab-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
        staging.rename(output)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--release',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--tools',required=True,type=Path)
    p.add_argument('--art',action='store_true',help='Include isolated R3 art-pass materials and BSP')
    p.add_argument('--native-sdk-build',type=Path,help='Pinned SDK build directory with the compiled Shift gate adapter')
    p.add_argument('--cast-dir',type=Path,help='Verified prebaked Shift player and seven-role cast')
    a=p.parse_args()
    print(json.dumps(build(a.release,a.output,a.tools,a.native_sdk_build,a.art,a.cast_dir),indent=2))
