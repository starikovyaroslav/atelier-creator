"""Download only the pinned authored worker mesh and color maps; verify both
the SHA-256 and Git blob hash. The MIT notice stays beside the manifest."""
import argparse,pathlib,json,hashlib,urllib.request,urllib.parse
p=argparse.ArgumentParser(description=__doc__);p.add_argument('destination',type=pathlib.Path);a=p.parse_args()
a.destination.mkdir(parents=True,exist_ok=True)
manifest=json.loads((pathlib.Path(__file__).parent/'rocketbox-worker.provenance.json').read_text())
base='https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/'+manifest['revision']+'/'
for item in manifest['files']:
 path=a.destination/pathlib.Path(item['path']).name
 if path.exists():data=path.read_bytes()
 else:
  with urllib.request.urlopen(base+urllib.parse.quote(item['path']),timeout=120) as response:data=response.read()
 assert len(data)==item['size']
 assert hashlib.sha256(data).hexdigest()==item['sha256']
 assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==item['gitBlob']
 if not path.exists():path.write_bytes(data)
 print(path.name,item['sha256'])
