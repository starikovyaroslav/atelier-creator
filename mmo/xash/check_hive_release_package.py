"""Fail closed on missing original release content; optional native receipts.
This verifies package integrity and required files, not hardware performance
or artistic quality. Browser traces must still be run separately.
"""
import argparse,json,hashlib,struct
from pathlib import Path
from production_manifest import verify_manifest
MAPS=('xash/atrium/hive_atrium_vii.bsp','xash/worlds/hive/tithe/hive_tithe.bsp',
      'xash/worlds/hive/vox/hive_vox.bsp','xash/worlds/hive/verdict/hive_verdict.bsp',
      'xash/worlds/hive/epilogue/hive_epilogue.bsp','xash/worlds/arrakis/basin/arrakis_basin.bsp')
def check(root):
    data=verify_manifest(root);files={e['path']:e for e in data['files']}
    for name in MAPS:
        raw=(root/name).read_bytes()
        assert len(raw)>=124 and struct.unpack_from('<i',raw,0)[0]==30,name+' BSP version'
        for i in range(15):
            offset,length=struct.unpack_from('<ii',raw,4+i*8)
            assert offset>=0 and length>=0 and offset+length<=len(raw),name+' invalid lump'
    for name in ('xash/runtime/xash.wasm','xash/runtime/hive_client.wasm','xash/runtime/hive_arrival_server.wasm','xash/runtime/libref_webgl2.wasm'):
        assert (root/name).read_bytes()[:4]==b'\0asm',name+' WASM signature'
    required=['licenses/VALVE-HLSDK-LICENSE.txt','licenses/GPL-3.0.txt','licenses/THIRD_PARTY.md',
        'xash/worlds/arrakis/basin/materials/AR_ROCK_normal.tga',
        'xash/worlds/arrakis/basin/worm/arrakis_worm_head.mdl',
        'xash/worlds/arrakis/basin/worm/arrakis_worm_body.mdl',
        'xash/worlds/arrakis/basin/hero/manifest.json']
    required += [f'xash/worlds/arrakis/basin/sky/arrakis{face}.tga' for face in ('bk','dn','ft','lf','rt','up')]
    assert not set(required)-files.keys(),str(set(required)-files.keys())
    avatars=json.loads((root/'xash/avatars/manifest.json').read_text())
    styles={a['style'] for a in avatars};assert {'default','prefect','merchant','guard','enginseer','felinid','worker','arrakis-guide','arrakis-waterkeeper','arrakis-surveyor'}<=styles,'Incomplete resident assets'
    for a in avatars:assert (root/'xash/avatars'/a['file']).read_bytes()[:4]==b'IDST'
    home=(root/'index.html').read_text();assert '/xash/?world=arrakis' in home and '/xash/?atrium=1&amp;story=1' in home,'Missing world selector'
    return {'sourceCommit':data['sourceCommit'],'files':data['fileCount'],'bytes':data['totalBytes'],'nestedHashes':data['declaredAssetHashesVerified'],'manifestSha256':hashlib.sha256((root/'hive-build-manifest.json').read_bytes()).hexdigest()}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('distribution',type=Path);p.add_argument('--receipt',action='append',type=Path,default=[]);a=p.parse_args()
    result=check(a.distribution);receipts=[]
    for path in a.receipt:
        r=json.loads(path.read_text());assert r.get('status','pass')=='pass' and r.get('errors')==[] and r.get('external')==[] and r.get('sockets')==0,str(path)
        receipts.append({'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    result['receipts']=receipts;print(json.dumps(result,ensure_ascii=False,indent=2))
