from pathlib import Path, PurePosixPath
import hashlib,json,os,zipfile,shutil,re
root=Path(__file__).resolve().parent
H=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def inv(root,skip=()):
    return [dict(path=p.relative_to(root).as_posix(),bytes=p.stat().st_size,sha256=H(p)) for p in sorted(root.rglob('*')) if p.is_file() and p.relative_to(root).as_posix() not in skip]
def dump(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def verify(root):
    m=json.load(open(root/'hive-build-manifest.json')); actual=sorted(inv(root,['hive-build-manifest.json']),key=lambda x:x['path']);assert actual==m['files'],[(a,b) for a,b in zip(actual,m['files']) if a!=b][:3]
    assert len(actual)==m['fileCount'] and sum(x['bytes'] for x in actual)==m['totalBytes']
    by_path={r['path']:r for r in actual}
    p=json.load(open(root/'xash/transport/material-packs.json'))
    logical={}
    sizes=[]
    for group in p['groups']:
        path=group['archive'];archive=root/path;assert H(archive)==group['sha256'] and archive.stat().st_size==group['bytes']; sizes.append(group['bytes'])
        with zipfile.ZipFile(archive) as z:
            assert set(z.namelist())=={x['name'] for x in group['members']},(path,z.namelist()[:3],group['members'][0])
            assert len(z.namelist())==len(group['members'])
            for e in group['members']:
                b=z.read(e['name']); assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256']; full=group['prefix']+e['name']; assert full not in logical and full not in by_path;logical[full]=e
    assert len(logical)==173 and sum(x['bytes'] for x in logical.values())==154420827 and sum(sizes)==64727923
    by_path.update(logical)
    n=0
    def visit(value,parent):
        nonlocal n
        if isinstance(value,list):
            for x in value:visit(x,parent)
        if isinstance(value,dict):
            sha=value.get('sha256',value.get('sha'))
            if sha is not None:
                file=value.get('file',value.get('name'));assert file and re.fullmatch('[0-9a-f]{64}',sha)
                target= str(PurePosixPath('xash/art')/file) if parent=='xash/shift/lore' and value.get('kind')=='original-native-art' else str(PurePosixPath(parent)/file)
                assert target in by_path and by_path[target]['sha256']==sha,(parent,target,sha)
                if 'bytes' in value:assert value['bytes']==by_path[target]['bytes']
                n+=1
            for child in value.values():
                if isinstance(child,(list,dict)):visit(child,parent)
    for x in m['files']:
        name=x['path']
        if name.startswith('xash/') and name.endswith('/manifest.json'):visit(json.load(open(root/name)),str(PurePosixPath(name).parent))
    assert n==m['declaredAssetHashesVerified'],n
    assert m['materialTransport']=={'profile':'xash/transport/material-packs.json','groups':6,'logicalMaterialsVerified':173,'logicalMaterialBytes':154420827,'physicalArchiveBytes':64727923}
    return {'physicalFiles':len(actual)+1,'physicalBytes':sum(x.stat().st_size for x in root.rglob('*') if x.is_file()),'manifest':H(root/'hive-build-manifest.json'),'shiftManifest':H(root/'shift-lab-manifest.json'),'nested':n,'logical':len(logical)}
