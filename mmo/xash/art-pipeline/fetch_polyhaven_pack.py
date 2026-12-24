"""Acquire CC0 source materials via official Poly Haven file API. Store
source provenance checksums; no generated replacements, no private assets."""
import argparse,pathlib,urllib.request,json,hashlib,concurrent.futures
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Atelier art pipeline (asset licensing/provenance)'})
 with urllib.request.urlopen(req,timeout=35) as r:return r.read()
def asset(name,root):
 d=root/name;d.mkdir(parents=True,exist_ok=True)
 meta=json.loads(fetch('https://api.polyhaven.com/files/'+name))
 files=[]
 for key,alias in [('Diffuse','diff'),('nor_gl','normal'),('Rough','rough'),('Metal','metal'),('AO','ao'),('Displacement','disp')]:
  if key not in meta:continue
  a=meta[key].get('1k',{}).get('jpg')
  if not a:continue
  url=a['url']
  if not url.startswith('https://dl.polyhaven.org/file/ph-assets/'):raise ValueError('untrusted download url')
  data=fetch(url)
  if len(data)!=a['size'] or hashlib.md5(data).hexdigest()!=a['md5']:raise ValueError('source integrity mismatch')
  p=d/(alias+'.jpg');p.write_bytes(data)
  files.append({'map':alias,'file':p.name,'url':url,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'md5':a['md5']})
 if not {'diff','normal'} <= {r['map'] for r in files}:raise ValueError('missing source maps '+name)
 provenance={'asset':name,'license':'CC0','source':'https://polyhaven.com/a/'+name,'files':files}
 (d/'provenance.json').write_text(json.dumps(provenance,indent=2))
 return name,len(files),sum(r['bytes'] for r in files)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=pathlib.Path);p.add_argument('assets',nargs='+');args=p.parse_args()
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
  for x in ex.map(lambda n:asset(n,args.root),args.assets):print(x,flush=True)
