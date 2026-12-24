"""Verified CC0 measured texture replacement, opt-in isolated candidate.
Preserves actual photogrammetry normal maps (OpenGL +Y), not height-derived
synthetic normals. Diffuse art grade only; roughness/metal are not read by Xash.
"""
from pathlib import Path
from PIL import Image,ImageEnhance,ImageChops
import argparse,json,hashlib,shutil
SETS={
 'AT_STONE':('concrete_block_wall_03',1809,1024,.82,.65,(.96,1.,1.03)),
 'AT_RIB':('concrete_block_wall_03',1809,512,.68,.65,(.98,1.,.98)),
 'AT_FLOOR':('metal_plate',500,512,.84,.75,(.94,1.02,1.01)),
 'AT_GRATE':('metal_grate_rusty',500,512,.70,.43,(.86,1.02,1.10)),
 'AT_STEEL':('rusty_metal_sheet',2000,1024,.55,.35,(.90,1.02,1.06)),
 'AT_IRON':('rusty_metal_sheet',2000,256,.38,.25,(.94,1.02,1.04)),
 'AT_PAINT':('green_metal_rust',1000,512,.9,.75,(.95,1.02,1.05)),
 'AT_SERVICE':('green_metal_rust',1000,512,.72,.75,(.94,1.02,1.06)),
 'AT_RAIL':('rusty_metal_sheet',2000,256,.54,.25,(.93,1.02,1.06)),
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(root):
 p=json.loads((root/'provenance.json').read_text());assert p['license']=='CC0'
 for e in p['files']:
  f=root/(e.get('file') or e['path']);assert f.stat().st_size==e['bytes'] and sha(f)==e['sha256'],f
 return p
def overlay(base,industrial,plate,out,macro=False):
 assert not out.exists(),'Material overlay must not overwrite base'
 shutil.copytree(base,out,ignore=shutil.ignore_patterns('textures.zip'))
 rows=json.loads((out/'manifest.json').read_text());sources={}
 for row in rows:
  name=row['material']
  if name not in SETS:continue
  asset,mm,size,brightness,saturation,gain=SETS[name];root=plate if asset=='metal_plate' else industrial/asset
  prov=verify(root);sources[asset]=prov
  d=Image.open(root/('Diffuse.jpg' if asset=='metal_plate' else 'diff.jpg')).convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
  d=ImageEnhance.Color(d).enhance(saturation);d=ImageEnhance.Brightness(d).enhance(brightness)
  channels=d.split();d=Image.merge('RGB',tuple(ch.point([min(255,round(v*g)) for v in range(256)]) for ch,g in zip(channels,gain)))
  normal=Image.open(root/('nor_gl.jpg' if asset=='metal_plate' else 'normal.jpg')).convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
  # Native screenshot at physical scan repeat lost macro structural legibility:
  # real material as detail layer over existing authored panel/vent/framing
  # texture. Preserve original scene-level repeat and normalize vector blend.
  if macro:
   from math import sqrt
   old=Image.open(base/(name+'.tga')).convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
   oldn=Image.open(base/(name+'_normal.tga')).convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
   # 2x2 scan detail embedded in authored structural tile, not stretched
   # into a huge featureless sheet. Stone retains geological color variation.
   def tiled(im):
    half=im.resize((size//2,size//2),Image.Resampling.LANCZOS);out=Image.new('RGB',(size,size))
    for x in (0,size//2):
     for y in (0,size//2):out.paste(half,(x,y))
    return out
   d=Image.blend(old,tiled(d),.38 if name in ('AT_FLOOR','AT_GRATE','AT_RIB','AT_SERVICE') else .52)
   n1,n2=oldn,tiled(normal);pixels=[]
   for a,b in zip(n1.getdata(),n2.getdata()):
    x=(a[0]-127.5)*.75+(b[0]-127.5)*.5;y=(a[1]-127.5)*.75+(b[1]-127.5)*.5;z=(a[2]-127.5)*.75+(b[2]-127.5)*.5
    L=max(1,sqrt(x*x+y*y+z*z));pixels.append(tuple(max(0,min(255,round(127.5+127.5*v/L))) for v in (x,y,z)))
   normal=Image.new('RGB',(size,size));normal.putdata(pixels)
  d.save(out/(name+'.tga'));normal.save(out/(name+'_normal.tga'))
  # Remove fabricated relief from the source inventory (not used by native).
  old=out/(name+'_height.png')
  if old.exists():old.unlink()
  row['files']=[]
  for f in [out/(name+'.tga'),out/(name+'_normal.tga')]:
   row['files'].append({'name':f.name,'sha256':sha(f),'bytes':f.stat().st_size})
  row.update(size=size,sourceSha256=sha(root/('Diffuse.jpg' if asset=='metal_plate' else 'diff.jpg')),normalMethod='Poly Haven measured tangent normals +Y (OpenGL), downsample only',sourceAsset=asset,sourceUrl=prov['source'],license='CC0',textureScale=1.0 if macro else round(mm/1000*36/128,6))
  if macro:row['normalMethod']='Normalized mixture of measured Poly Haven normal + existing authored macro panel relief; visual art candidate, not purely measured'
 (out/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n')
 (out/'polyhaven-provenance.json').write_text(json.dumps(sources,indent=2)+'\n')
 print('Measured surfaces:',len(SETS),'source packs',len(sources))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ['base','industrial','plate','out']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--macro',action='store_true');a=p.parse_args();overlay(a.base,a.industrial,a.plate,a.out,a.macro)
