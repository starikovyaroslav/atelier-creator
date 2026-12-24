"""Download official 1K glTF model and exact dependency checksums. CC0.
No proprietary franchise models, no procedural geometry replacement."""
import argparse,pathlib,json,hashlib,urllib.request,concurrent.futures
def get(url):
 if not (url.startswith('https://dl.polyhaven.org/file/ph-assets/') or url.startswith('https://api.polyhaven.com/files/')):raise ValueError('unexpected host')
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Atelier art pipeline (asset licensing/provenance)'}),timeout=60) as r:return r.read()
def asset(root,name):
 directory=root/name;directory.mkdir(exist_ok=True,parents=True)
 a=json.loads(get('https://api.polyhaven.com/files/'+name))['gltf']['1k']['gltf'];entries={name+'_1k.gltf':a,**a['include']};rows=[]
 for key,data in entries.items():
  p=pathlib.PurePosixPath(key);assert not p.is_absolute() and '..' not in p.parts
  out=directory/key;out.parent.mkdir(parents=True,exist_ok=True)
  raw=out.read_bytes() if out.exists() else get(data['url'])
  assert len(raw)==data['size'] and hashlib.md5(raw).hexdigest()==data['md5'],key
  out.write_bytes(raw);rows.append({'file':key,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'md5':data['md5'],'url':data['url']})
 (directory/'provenance.json').write_text(json.dumps({'license':'CC0','asset':name,'source':'https://polyhaven.com/a/'+name,'files':rows},indent=2))
 print(name,len(rows),sum(r['bytes'] for r in rows),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=pathlib.Path);p.add_argument('names',nargs='+');a=p.parse_args()
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(lambda n:asset(a.root,n),a.names))
