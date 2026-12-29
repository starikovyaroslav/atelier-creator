"""Pack the owner-private standalone web build, without any Valve game archive."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from production_manifest import write_manifest, verify_manifest

ROOT = Path(__file__).resolve().parents[2]
XASH = ROOT / 'mmo' / 'xash'
parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True, type=Path)
parser.add_argument('--include-lab', action='store_true', help='Add isolated P1 lab, never include external game archive')
parser.add_argument('--include-atrium', action='store_true', help='Add experimental P2 atrium blockout')
parser.add_argument('--include-story', action='store_true', help='Adds experimental Atrium native story SDK')
parser.add_argument('--include-standalone-spike', action='store_true', help='Compatibility alias; now included with every story build')
parser.add_argument('--include-campaign-worlds', action='store_true', help='Include tested original Hive/Arrakis zones and separate world launcher')
parser.add_argument('--production-preview', action='store_true', help='Experimental launcher rather than stable game redirect')
parser.add_argument('--renderer-candidate', type=Path, help='Experimental local WebGL2 WASM for isolated lab builds')
args = parser.parse_args()
if args.include_campaign_worlds and not args.include_story:
    parser.error('--include-campaign-worlds requires --include-story')
if args.include_story and not args.include_atrium:
    parser.error('--include-story requires --include-atrium')
if args.include_standalone_spike and not args.include_story:
    parser.error('--include-standalone-spike requires --include-story')
if args.production_preview and not (args.include_lab and args.include_atrium):
    parser.error('--production-preview requires --include-lab and --include-atrium')
if args.renderer_candidate and not (args.include_lab or args.include_atrium):
    parser.error('--renderer-candidate requires --include-lab or --include-atrium')
if args.renderer_candidate:
    candidate = args.renderer_candidate.resolve()
    if candidate.read_bytes()[:4] != b'\0asm':
        parser.error('Not a WASM renderer candidate')
def require_verified_wind_client(client, proof_file):
    proof = json.loads(proof_file.read_text())
    actual = hashlib.sha256(client.read_bytes()).hexdigest()
    if proof.get('status') != 'pass' or not proof.get('cleanRebuildByteIdentical') or actual != proof.get('newClient'):
        raise SystemExit('Rebuild the pinned Hive client SDK with the accepted Arrakis wind source before packaging campaign worlds')
    return actual

def require_verified_compound_bsp(bsp, proof_file):
    proof=json.loads(proof_file.read_text())
    actual=hashlib.sha256(bsp.read_bytes()).hexdigest()
    if proof.get('status')!='pass' or not proof.get('deterministicClipRebuild') or actual!=proof.get('newBsp'):
        raise SystemExit('Rebuild and verify the accepted Blender-derived Arrakis roof clip merge before packaging campaign worlds')
    return actual

def require_verified_geological_sky(root, proof_file, rebuild_file):
    p=json.loads(proof_file.read_text());r=json.loads(rebuild_file.read_text())
    faces=('bk','dn','ft','lf','rt','up')
    if p.get('status')!='original-blender-evaluated-native-direction-sky-bake' or p.get('edgeRgbMaxDifference')!=0 or p.get('edgePairs')!=6120 or p.get('cornerTriples')!=8 or r.get('status')!='pass' or not r.get('identicalAllSixTgaBytes') or set(p.get('faces',{}))!=set(faces):
        raise SystemExit('Rebuild and verify all six native Blender geological sky faces before packaging')
    for face in faces:
        name='arrakis'+face+'.tga';raw=(root/name).read_bytes();h=hashlib.sha256(raw).hexdigest()
        if len(raw)!=786476 or h!=p['faces'][face]['sha256'] or h!=r['faceHashes'][name]:raise SystemExit('Unverified or stale geological sky face '+name)
    return faces

def require_verified_rear_bsp(base, root):
    import struct
    r=json.loads((root/'native-remap.proof.json').read_text())
    o=json.loads((root/'rear-union-oracle.proof.json').read_text())
    old=base.read_bytes();new=(root/'arrakis_basin.bsp').read_bytes()
    digest=lambda raw:hashlib.sha256(raw).hexdigest()
    if digest(old)!=r.get('baseSha256') or digest(new)!=r.get('newSha256') or digest(new)!=o.get('newBsp') or r.get('status')!='root-first-native-hulls-semantic-exact' or not r.get('allCanonicalHullsExactV1') or not r.get('physicalOldFallbackGraphExact') or not r.get('noCycles') or o.get('status')!='pass' or o.get('nonBoundaryOracleDifferences')!=0 or o.get('removedExistingSolid')!=0 or o.get('outsideEnvelopeDifferences')!=0 or o.get('routeDifferences')!=0 or o.get('roleDifferences')!=0 or o.get('deterministicSecondIndependentBsp')!='byte-identical':
        raise SystemExit('Rebuild and verify native rear geology clip union before packaging')
    def lump(raw,i):
        p,n=struct.unpack_from('<ii',raw,4+8*i);return raw[p:p+n]
    if not lump(new,1).startswith(lump(old,1)) or any(lump(new,i)!=lump(old,i) for i in range(15) if i not in (1,9,14)):
        raise SystemExit('Rear geology altered accepted visual BSP data')
    clip=list(struct.iter_unpack('<Ihh',lump(new,9)))
    model=struct.unpack('<9f7i',lump(new,14))
    for i in range(1,4):
        row=r['proofs'][str(i)];start=row['root'];end=row['last']
        if model[9+i]!=start or not (0<=start<end<len(clip)):
            raise SystemExit('Rear geometry invalid hull bounds')
        for j in range(start,end+1):
            if any(ch>=0 and not j<ch<=end for ch in clip[j][1:]):
                raise SystemExit('Rear geometry invalid native clip child order')
    rebuilt=json.loads((root/'rear-rebuild.proof.json').read_text());winding=json.loads((root/'rear-outward-winding.proof.json').read_text())
    if rebuilt.get('status')!='pass' or not rebuilt.get('allEightEvaluatedNPZAndNativeMDLByteExact') or not winding.get('allOriginalVisibleTriangleVertexUVSetsExact') or not winding.get('allTrianglesOutwardMatchedOriginalConvexCorePlane'):
        raise SystemExit('Rear geometry missing reproducible outward orientation proof')
    smooth=json.loads((root/'rear-smooth-normals.proof.json').read_text());continuity=json.loads((root/'rear-v4-continuity.proof.json').read_text())
    if smooth.get('minCrossGroupNormalDot',0)<.999 or not continuity.get('allTriangleVertexAndUVOrderExactV3') or not continuity.get('allSevenDecodedStudioTextureSharedEdgesExact') or continuity.get('nativeBspUnchanged')!=digest(new):
        raise SystemExit('Rear geometry is missing native material/normal continuity proof')
    m=json.loads((root/'rear/manifest.json').read_text());assert m['version']==1 and not m['prototype'] and [e['slot'] for e in m['entries']]==list(range(8,16))
    for e in m['entries']:
        raw=(root/'rear'/e['file']).read_bytes()
        if e['bspSha256']!=digest(new) or len(raw)!=e['bytes'] or digest(raw)!=e['sha256'] or rebuilt['hashes']['rear/'+e['file']]!=digest(raw):
            raise SystemExit('Rear geometry asset not matched to accepted BSP')
    return digest(new)

if args.include_campaign_worlds:
    require_verified_geological_sky(XASH/'art-pipeline/arrakis-r12/sky',XASH/'art-pipeline/arrakis-r12/sky-bake.proof.json',XASH/'art-pipeline/arrakis-r12/independent-rebuild.proof.json')
    require_verified_compound_bsp(XASH / 'art-pipeline/arrakis-r11/arrakis_basin.bsp', XASH / 'art-pipeline/arrakis-r11/clip-rebuild.proof.json')
    require_verified_rear_bsp(XASH/'art-pipeline/arrakis-r11/arrakis_basin.bsp',XASH/'art-pipeline/arrakis-r13')
    require_verified_wind_client(XASH / 'view/runtime/hive_client.wasm', XASH / 'art-pipeline/arrakis-r10/native-build.proof.json')

out = args.output.resolve()
if out.exists() and any(out.iterdir()):
    raise SystemExit('Output must be empty; use a new build directory')
# Prevent stale JS from a previous prepared runtime entering a deploy.
# This local bundle step never downloads or changes the WASM candidates.
subprocess.run(['node', str(XASH / 'bundle_runtime.mjs')], cwd=ROOT, check=True)
out.mkdir(parents=True, exist_ok=True)
def put(source, destination):
    dest = out / destination
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)

# Link to a real full-viewport Xash client, not an iframe or simulator.
(out / 'index.html').write_text('<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>УЛЕЙ</title><meta http-equiv="refresh" content="0;url=/xash/?solo=1&amp;campaign=1"><a href="/xash/?solo=1&amp;campaign=1">Играть</a></html>', encoding='utf-8')
if args.production_preview:
    put(XASH / 'view/production-preview.html','index.html')
put(XASH / 'view/index.html', 'xash/index.html')
put(XASH / 'view/campaign.css', 'xash/campaign.css')
put(ROOT / 'index.html', 'atelier/v10/index.html')
shutil.copytree(ROOT / 'src', out / 'atelier/v10/src', ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(ROOT / 'mmo/client', out / 'assets/v10', ignore=shutil.ignore_patterns('test_*', '__pycache__'))
for name in ('hive_sector_07.bsp', 'hive_sector_07_art.bsp', 'hive_sector_07_rpg.bsp'):
    put(XASH / '.build' / name, 'xash/' + name)
shutil.copytree(XASH / '.build/art', out / 'xash/art', ignore=shutil.ignore_patterns('*.log'))
if (XASH / '.build/avatars/manifest.json').is_file():
    shutil.copytree(XASH / '.build/avatars', out / 'xash/avatars')
for name in ('hive.js','model-export.js','hive_client.wasm','xash.wasm','filesystem_stdio.wasm','libref_webgl2.wasm','libmenu.wasm','hl_emscripten_wasm32.wasm','extras.pk3'):
    put(candidate if args.renderer_candidate and name == 'libref_webgl2.wasm' else XASH / 'view/runtime' / name, 'xash/runtime/' + name)
if args.include_story:
    server=XASH / 'view/runtime/hive_arrival_server.wasm'
    if b'HIVE_ORIGINAL_BOOTSTRAP_NATIVE' not in server.read_bytes():raise SystemExit('Build patched original-data story server first')
    put(server,'xash/runtime/hive_arrival_server.wasm')
    if args.production_preview:
        entry = out/'index.html'
        entry.write_text(entry.read_text().replace(
            '<a class="primary" href="/xash/?atrium=1&amp;perf=1">Исследовать атриум</a>',
            '<a class="primary" href="/xash/?atrium=1&amp;story=1&amp;perf=1">Играть: «Прибытие»</a><a href="/xash/?atrium=1&amp;perf=1">Исследовать атриум</a>'
        ).replace('Сюжет пока не добавлен.', 'Открыт первый сюжетный срез о получении допуска (два решения).'),encoding='utf8')
if args.include_lab:
    lab=XASH / '.build/lab'
    put(lab/'hive_material_lab.bsp','xash/lab/hive_material_lab.bsp')
    put(lab/'lab-layout.json','xash/lab/lab-layout.json')
    for texture in sorted((lab/'lab-materials').glob('*.tga')):
        put(texture,'xash/lab/materials/'+texture.name)
if args.include_atrium:
    atrium=XASH / '.build/atrium'
    put(atrium/'hive_atrium_vii.bsp','xash/atrium/hive_atrium_vii.bsp')
    put(atrium/'atrium-layout.json','xash/atrium/atrium-layout.json')
    put(atrium/'atrium-materials/manifest.json','xash/atrium/materials/manifest.json')
    for texture in sorted((atrium/'atrium-materials').glob('*.tga')):
        put(texture,'xash/atrium/materials/'+texture.name)
    hero=XASH / '.build/atrium-hero'
    if not (hero/'manifest.json').is_file():raise SystemExit('Build Atrium hero props first: npm run hive:build:atrium-hero')
    shutil.copytree(hero,out/'xash/atrium/hero')
    subprocess.run(['python3',str(XASH/'build_atrium_fx.py')],cwd=ROOT,check=True)
    shutil.copytree(XASH/'.build/atrium-fx',out/'xash/atrium/fx')
    subprocess.run(['node',str(XASH/'build_atrium_decor.mjs')],cwd=ROOT,check=True)
    shutil.copytree(XASH/'.build/atrium-decor',out/'xash/atrium/decor')
    if args.include_story:
        subprocess.run(['node',str(XASH/'build_arrival_permit.mjs')],cwd=ROOT,check=True)
        shutil.copytree(XASH/'.build/arrival-permit',out/'xash/atrium/permit')
if args.include_story:
    subprocess.run(['python3',str(XASH/'build_bootstrap_font.py'),str(out/'xash/bootstrap')],cwd=ROOT,check=True)
if args.include_campaign_worlds:
    put(XASH/'view/production-index.html','index.html')
    for zone in ('tithe','vox','verdict','epilogue'):
        bsp=XASH/'.build/tithe/hive_tithe.bsp' if zone=='tithe' else XASH/'.build/chapters'/zone/('hive_'+zone+'.bsp')
        dest='xash/worlds/hive/'+zone
        put(bsp,dest+'/'+bsp.name)
        hero=XASH/'.build/chapter-hero'/zone
        import json
        m=json.loads((hero/'manifest.json').read_text())
        put(hero/'manifest.json',dest+'/hero/manifest.json')
        for entry in m['entries']:put(hero/entry['file'],dest+'/hero/'+entry['file'])
    # R33 is isolated to the legacy Vox chapter; never copy undeclared files.
    from vox_r33_package import verified_vox_r33_files
    for source,name in verified_vox_r33_files(XASH/'.build/chapters/vox/r33-machine'):
        put(source,'xash/worlds/hive/vox/r33-machine/'+name)
    # R39 adds only the shared Verdict tribunal art; original BSP and collision stay exact.
    from verdict_r39_package import verified_verdict_r39_files
    for source,name in verified_verdict_r39_files(XASH/'.build/chapters/verdict/r39-tribunal',XASH/'.build/chapters/verdict/hive_verdict.bsp'):
        put(source,'xash/worlds/hive/verdict/tribunal/'+name)
    # R36 is isolated to the shared legacy/Shift epilogue, with pinned actual-tested native assets.
    from epilogue_r36_package import verified_epilogue_r36_files
    for source,name in verified_epilogue_r36_files(XASH/'.build/chapters/epilogue/r36-district',XASH/'.build/chapters/epilogue/hive_epilogue.bsp'):
        put(source,'xash/worlds/hive/epilogue/district/'+name)
    # R37B changes only late NPC native animations, never their original chapter files.
    from epilogue_r37b_package import verified_epilogue_r37b_files
    for source,name in verified_epilogue_r37b_files(XASH/'.build/chapters/epilogue/r37b-late',XASH/'.build/chapters/epilogue/hive_epilogue.bsp'):
        put(source,'xash/worlds/hive/epilogue/r37b/'+name)
    # Original deterministic non-musical Vox effects only, source package and map pinned.
    from vox_r52_audio_package import verified_vox_r52_audio
    for source,name in verified_vox_r52_audio(XASH/'.build/vox-r52-audio',XASH/'.build/chapters/vox/hive_vox.bsp'):
        put(source,'xash/worlds/hive/vox/r52-audio/'+name)
    from r41_roles_package import verified_r41_files
    for source,name in verified_r41_files(XASH/'.build/chapters/r41-roles',XASH/'.build/chapters/vox/hive_vox.bsp',XASH/'.build/chapters/verdict/hive_verdict.bsp'):
        put(source,'xash/worlds/hive/r41/'+name)
    arr=XASH/'.build/arrakis-textured'
    put(XASH/'art-pipeline/arrakis-r13/arrakis_basin.bsp','xash/worlds/arrakis/basin/arrakis_basin.bsp')
    for f in sorted((arr/'materials').iterdir()):
        if f.suffix in ('.tga','.json'):put(f,'xash/worlds/arrakis/basin/materials/'+f.name)
    for face in ('bk','dn','ft','lf','rt','up'):
        f=XASH/'art-pipeline/arrakis-r12/sky'/('arrakis'+face+'.tga');put(f,'xash/worlds/arrakis/basin/sky/'+f.name)
    for d,source in [('worm',XASH/'.build/arrakis/worm'),('hero',XASH/'.build/chapter-hero/basin'),('r4-objects',XASH/'art-pipeline/arrakis-r4/objects')]:
        m=json.loads((source/'manifest.json').read_text())
        put(source/'manifest.json','xash/worlds/arrakis/basin/'+d+'/manifest.json')
        for entry in m['models'] if d in ('worm','cast') else m['entries']:put(source/entry['file'],'xash/worlds/arrakis/basin/'+d+'/'+entry['file'])
    # Three distinct exact role assets; composite manifest preserves the two accepted entries.
    surveyor=XASH/'art-pipeline/arrakis-surveyor/asset'
    waterkeeper=XASH/'art-pipeline/arrakis-waterkeeper/asset'
    guide=XASH/'art-pipeline/arrakis-guide/asset'
    first=json.loads((surveyor/'manifest.json').read_text())
    previous=json.loads((waterkeeper/'manifest.json').read_text())
    cast=json.loads((guide/'manifest.json').read_text())
    assert previous['version']==1 and previous['models'][0]==first['models'][0]
    assert cast['version']==1 and [e['id'] for e in cast['models']]==['surveyor','waterkeeper','guide'] and cast['models'][:2]==previous['models']
    put(guide/'manifest.json','xash/worlds/arrakis/basin/cast/manifest.json')
    for entry,source in zip(cast['models'],[surveyor,waterkeeper,guide]):
        put(source/entry['file'],'xash/worlds/arrakis/basin/cast/'+entry['file'])
    rocks=XASH/'art-pipeline/arrakis-r7/rocks'
    m=json.loads((rocks/'manifest.json').read_text())
    assert m['version']==1 and not m['prototype'] and [e['slot'] for e in m['entries']]==list(range(32,38))
    put(rocks/'manifest.json','xash/worlds/arrakis/basin/rocks/manifest.json')
    for e in m['entries']:put(rocks/e['file'],'xash/worlds/arrakis/basin/rocks/'+e['file'])
    depot=XASH/'art-pipeline/arrakis-r9/water-depot'
    m=json.loads((depot/'manifest.json').read_text())
    assert m['version']==1 and not m['prototype'] and [e['slot'] for e in m['entries']]==[42,43]
    put(depot/'manifest.json','xash/worlds/arrakis/basin/water-depot/manifest.json')
    for e in m['entries']:put(depot/e['file'],'xash/worlds/arrakis/basin/water-depot/'+e['file'])
    wind=XASH/'art-pipeline/arrakis-r10/wind'
    m=json.loads((wind/'manifest.json').read_text())
    assert m['version']==1 and m['file']=='arrakis_wind.spr' and m['frames']==3 and m['size']==[128,32]
    put(wind/'manifest.json','xash/worlds/arrakis/basin/wind/manifest.json')
    put(wind/m['file'],'xash/worlds/arrakis/basin/wind/'+m['file'])
    compound=XASH/'art-pipeline/arrakis-r11/compound'
    m=json.loads((compound/'manifest.json').read_text())
    assert m['version']==1 and [e['slot'] for e in m['entries']]==[38,39,40,41]
    put(compound/'manifest.json','xash/worlds/arrakis/basin/compound/manifest.json')
    for e in m['entries']:put(compound/e['file'],'xash/worlds/arrakis/basin/compound/'+e['file'])
    rear=XASH/'art-pipeline/arrakis-r13/rear'
    m=json.loads((rear/'manifest.json').read_text())
    put(rear/'manifest.json','xash/worlds/arrakis/basin/rear/manifest.json')
    for e in m['entries']:put(rear/e['file'],'xash/worlds/arrakis/basin/rear/'+e['file'])
    from arrakis_r35_package import verified_arrakis_r35_files
    for source,name in verified_arrakis_r35_files(XASH/'.build/arrakis/watershed'):
        put(source,'xash/worlds/arrakis/basin/watershed/'+name)
    for f in sorted((XASH/'licenses').iterdir()):
        if f.is_file():put(f,'licenses/'+f.name)
    # R55d: old .build BSP remains the exact original for R41/R52 guards.
    # Apply only the verified lightmap recipe to the fresh packaged Vox copy.
    from vox_r55d_light_package import apply_vox_r55d_light_to_output
    apply_vox_r55d_light_to_output(out, XASH/'.build/chapters/vox/hive_vox.bsp')
assert not list(out.rglob('*.zip')), 'Game data must never be bundled'
source_commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
manifest = write_manifest(out, source_commit)
verify_manifest(out)
print('Solo site prepared:', out, manifest['fileCount'], 'files;', manifest['declaredAssetHashesVerified'], 'declared asset hashes verified')


