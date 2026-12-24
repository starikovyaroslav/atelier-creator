"""Three measured CC0 surfaces for the civic shrine. Optional candidate only;
original sixteen surfaces and ZIP inventory are preserved byte-for-byte.
"""
import argparse,json,hashlib,shutil
from pathlib import Path
from PIL import Image,ImageEnhance
from overlay_polyhaven_materials import verify
SPECS={'AT_MARBLE':('marble_01',1500,.67,.48,(1.03,.94,.83)),
       'AT_MOSAIC':('marble_mosaic_tiles',2000,.65,.55,(1.02,.96,.86)),
       'AT_MEDIEVAL':('medieval_blocks_03',2000,.69,.50,(.94,1.,1.04))}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extend(base,assets,out):
 assert not out.exists();shutil.copytree(base,out);rows=json.loads((out/'manifest.json').read_text());prov={}
 for name,(asset,mm,brightness,saturation,gain) in SPECS.items():
  d=assets/asset;p=verify(d);prov[asset]=p;files=[]
  im=Image.open(d/'diff.jpg').convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
  im=ImageEnhance.Color(im).enhance(saturation);im=ImageEnhance.Brightness(im).enhance(brightness)
  im=Image.merge('RGB',tuple(ch.point([min(255,round(v*g)) for v in range(256)]) for ch,g in zip(im.split(),gain)))
  im.save(out/(name+'.tga'));Image.open(d/'normal.jpg').convert('RGB').resize((512,512),Image.Resampling.LANCZOS).save(out/(name+'_normal.tga'))
  for f in [out/(name+'.tga'),out/(name+'_normal.tga')]:files.append({'name':f.name,'sha256':sha(f),'bytes':f.stat().st_size})
  rows.append(dict(material=name,sourceSha256=sha(d/'diff.jpg'),size=512,files=files,normalMethod='Measured Poly Haven OpenGL normal, downsample only',sourceAsset=asset,sourceUrl=p['source'],license='CC0',textureScale=round(mm/1000*36/128,6)))
 (out/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'polyhaven-shrine-provenance.json').write_text(json.dumps(prov,indent=2)+'\n');print('added',list(SPECS),'original unchanged',len(rows)-3)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('assets',type=Path);p.add_argument('out',type=Path);a=p.parse_args();extend(a.base,a.assets,a.out)
