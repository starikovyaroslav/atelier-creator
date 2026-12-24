"""Compile the already exported real CC0 props with the existing upstream
Studio compiler. Native static body, 1 rigid root / 1 idle frame pair.
Verify format and bounds; do not activate until placement acceptance."""
import pathlib,argparse,hashlib,struct,subprocess,json
from gltf_units import convert
def compile(root,compiler):
 rows=json.loads((root/'props-export.json').read_text())
 for row in rows:
  d=root/row['id'];name=row['id'];convert(d/'ref.glb',d/'ref-goldsrc.glb',force_png=True);convert(d/'idle.glb',d/'idle-goldsrc.glb',force_png=True)
  qc=f'$modelname "{name}.mdl"\n$cd "."\n$cdtexture "."\n$scale 1.0\n$origin 0 0 0 90\n$body "prop" "ref-goldsrc.glb"\n$sequence "idle" "idle-goldsrc.glb" fps 24 loop\n'
  (d/'prop.qc').write_text(qc)
  process=subprocess.run([str(compiler.resolve()),'prop.qc'],cwd=d.resolve(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
  (d/'compile.log').write_bytes(process.stdout);process.check_returncode()
  if b'Error:' in process.stdout or b'unable to decode' in process.stdout:raise RuntimeError(f'{name}: compiler emitted asset error despite success exit')
  p=d/(name+'.mdl');b=p.read_bytes();i=lambda off:struct.unpack_from('<i',b,off)[0]
  assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b) and i(140)==1 and i(164)==1,(name,i(140),i(164))
  # Check actual output world bounds from the single rigid part, not just source.
  body=i(208);mdl=i(body+72);n=i(mdl+80);off=i(mdl+88);v=[struct.unpack_from('<3f',b,off+j*12) for j in range(n)];assert n<=16384
  tx=i(184);nt=i(180);assert nt>=1
  for j in range(nt):
   off=tx+j*80;assert i(off+68)>=64 and i(off+72)>=64,(name,'placeholder texture',i(off+68),i(off+72))
  row.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),nativeVertices=n,nativeBounds=[[min(x[k] for x in v) for k in range(3)],[max(x[k] for x in v) for k in range(3)]],file=p.name)
  print(name,n,len(b),row['nativeBounds'],flush=True)
 (root/'props-compile.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=pathlib.Path);p.add_argument('compiler',type=pathlib.Path);a=p.parse_args();compile(a.root,a.compiler)
