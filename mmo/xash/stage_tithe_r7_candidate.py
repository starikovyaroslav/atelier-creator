#!/usr/bin/env python3
"""Strict isolated native QA staging: no publication and no map/cast changes."""
import argparse,hashlib,json,shutil,struct
from pathlib import Path
BASE_COMMIT='726e5230a261874e8533565d3073558d7c119bf0'
BASE_MANIFEST='2d3ad0a7098939ff6f9e8ec8c8464bbc9e6c0ec323ad2ad92bd6975b0c63a0e0'
BASE_RUNTIME='17abf4064fdd1db9322b6357781a7591e2e134a33e380880ee43ed88e5928a0b'
R7_RUNTIME='c030acff5c84a2c09a50c0761693ae2d6c21667032a6195d567e0fcffd5078c9'
BSP='053297cb1b937e1ef0214000285c2c61a8e40f84d9cc27cdfceccf1ca44e77d9'
MODES={'scale':['idle','zeroed','reading','recorded','report','redistribute','negotiated'],'ledger':['pending','report','redistribute','negotiated']};ANCHORS={'scale':[-12,1.47,-.05],'ledger':[0,1.47,-11.3]};PREFIX='xash/worlds/hive/tithe/r7-visuals/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def inventory(d,exclude):return [{'path':p.relative_to(d).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(d.rglob('*'),key=lambda p:p.relative_to(d).as_posix()) if p.is_file() and p.relative_to(d).as_posix() not in exclude]
def check_manifest(base):
 p=base/'hive-build-manifest.json';assert sha(p)==BASE_MANIFEST;m=read(p);assert m['sourceCommit']==BASE_COMMIT;actual=inventory(base,{'hive-build-manifest.json'});assert actual==m['files'] and len(actual)==429;assert sha(base/'xash/runtime/hive.js')==BASE_RUNTIME;assert sha(base/'xash/worlds/hive/tithe/hive_tithe.bsp')==BSP
 n=read(base/'shift-lab-manifest.json');assert {x['path']:x for x in n['files']}=={x['path']:x for x in inventory(base,{'hive-build-manifest.json','shift-lab-manifest.json'})};return m,n
def check_art(props):
 m=read(props/'manifest.json');assert m['zone']=='tithe' and m['version']==1;entries=m['entries'];assert len(entries)==11;assert {(e['kind'],e['mode']) for e in entries}=={(k,v) for k,vs in MODES.items() for v in vs};assert len({e['sha256'] for e in entries})==11;assert {p.name for p in props.iterdir()}=={'manifest.json',*(e['file'] for e in entries)}
 for e in entries:
  kind,mode=e['kind'],e['mode'];ident=f'hive_tithe_r7_{kind}_{mode}';assert e['id']==ident and e['file']==ident+'.mdl';assert len(e['anchor'])==3 and all(abs(v-a)<=.001 for v,a in zip(e['anchor'],ANCHORS[kind]));assert 1<=e['triangles']<=16000
  p=props/e['file'];b=p.read_bytes();assert len(b)==e['bytes'] and 244<len(b)<=2*1024*1024;assert sha(p)==e['sha256'];assert b[:4]==b'IDST' and struct.unpack_from('<i',b,4)[0]==10 and struct.unpack_from('<i',b,72)[0]==len(b)
  lo=struct.unpack_from('<3f',b,88);hi=struct.unpack_from('<3f',b,100);assert all(-180<=l<h<=180 and h-l>.001 for l,h in zip(lo,hi))
  for count,offset,stride,maxn in [(140,144,112,128),(164,168,176,32),(172,176,104,4),(180,184,80,64),(204,208,76,32)]:n,o=struct.unpack_from('<i',b,count)[0],struct.unpack_from('<i',b,offset)[0];assert 0<n<=maxn and o>=244 and o+n*stride<=len(b)
 return entries
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',required=True,type=Path);p.add_argument('--runtime',required=True,type=Path);p.add_argument('--props',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--css',type=Path);a=p.parse_args();assert not a.out.exists();m,n=check_manifest(a.base);assert sha(a.runtime)==R7_RUNTIME;entries=check_art(a.props)
 shutil.copytree(a.base,a.out);shutil.copy2(a.runtime,a.out/'xash/runtime/hive.js');shutil.copytree(a.props,a.out/PREFIX);
 if a.css:
  original=(a.base/'xash/campaign.css').read_bytes();assert a.css.read_bytes().startswith(original), 'Tithe CSS must only append scoped rule';shutil.copy2(a.css,a.out/'xash/campaign.css')
 candidate={'base':BASE_COMMIT,'runtimeSha256':R7_RUNTIME,'nativeQa':'pending'};n['kind']='private-r7-tithe-native-qa-candidate-NOT-RELEASED';n['r7IsolatedCandidate']=candidate;n['changedFiles']['xash/runtime/hive.js']=R7_RUNTIME;
 if a.css:n['changedFiles']['xash/campaign.css']=sha(a.css)
 n['changedFiles'].update({PREFIX+e['file']:e['sha256'] for e in entries});n['changedFiles'][PREFIX+'manifest.json']=sha(a.props/'manifest.json');n['files']=inventory(a.out,{'hive-build-manifest.json','shift-lab-manifest.json'});write(a.out/'shift-lab-manifest.json',n)
 m['r7IsolatedCandidate']=candidate;m['files']=inventory(a.out,{'hive-build-manifest.json'});m['fileCount']=len(m['files']);m['totalBytes']=sum(x['bytes'] for x in m['files']);write(a.out/'hive-build-manifest.json',m)
 base={x['path']:x['sha256'] for x in inventory(a.base,set())};actual={x['path']:x['sha256'] for x in inventory(a.out,set())};changed=[k for k in base if base[k]!=actual.get(k)];added=set(actual)-set(base);assert set(changed)==({'hive-build-manifest.json','shift-lab-manifest.json','xash/runtime/hive.js'}|({'xash/campaign.css'} if a.css else set()));assert added=={PREFIX+'manifest.json',*(PREFIX+e['file'] for e in entries)};assert len(actual)==442
 print(json.dumps({'status':'static-candidate-pass','nativeQa':'pending','fileCount':len(actual),'changed':changed,'added':sorted(added),'manifestSha256':sha(a.out/'hive-build-manifest.json'),'runtimeSha256':R7_RUNTIME,'bspSha256':BSP,'artSha256':sha(a.props/'manifest.json')},indent=2))
if __name__=='__main__':main()
