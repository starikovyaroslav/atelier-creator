"""Acquire actual MIT role source geometry/colors from the pinned Rocketbox
tree, not reuploads. Check listed Git blob hash on download then record
actual SHA-256 and retain original MIT license. Candidate provenance only."""
import pathlib,json,sys,hashlib,subprocess,concurrent.futures
T,O=map(pathlib.Path,sys.argv[1:3]);names=sys.argv[3:];revision='0943055db6ec570bcef9f2c8b41c9e5467c808f9'
j=json.loads(T.read_text());assert j['sha']==revision and not j['truncated'];tree=j['tree'];base='https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/'+revision+'/'
def get(row,dest):
 p=dest/pathlib.Path(row['path']).name
 if not p.exists():subprocess.run(['curl','-fLsS','--max-time','90','--retry','1','-o',str(p),base+row['path']],check=True)
 b=p.read_bytes();assert len(b)==row['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==row['sha'],p
 return dict(path=row['path'],sha256=hashlib.sha256(b).hexdigest(),size=len(b),gitBlob=row['sha'])
for role in names:
 prefix=f'Assets/Avatars/Professions/{role}/';dest=O/role;dest.mkdir(parents=True,exist_ok=True)
 files=[r for r in tree if (r['path']==prefix+'Export/'+role+'.fbx') or (r['path'].startswith(prefix+'Textures/') and (r['path'].endswith('_color.tga') or '_color_' in pathlib.Path(r['path']).name and r['path'].endswith('.tga'))) or r['path']=='LICENSE.md']
 # Some repository versions put the original maps under Unity assets.
 # Select exact canonical source path, never duplicate material names.
 if len(files)<3:
  files=[r for r in tree if r['path'].startswith(prefix) and (r['path']==prefix+'Export/'+role+'.fbx' or (r['path'].endswith('_color.tga') or '_color_' in pathlib.Path(r['path']).name and r['path'].endswith('.tga')))]+[r for r in tree if r['path']=='LICENSE.md']
  unique={pathlib.Path(r['path']).name:r for r in files};files=list(unique.values())
 assert len(files)>=3 and any(r['path']=='LICENSE.md' for r in files)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(lambda r:get(r,dest),files))
 m=dict(source='https://github.com/microsoft/Microsoft-Rocketbox',revision=revision,license='MIT',role=role,files=rows)
 (dest/'source.json').write_text(json.dumps(m,indent=2)+'\n');print(role,[(r['path'],r['size']) for r in rows],flush=True)
