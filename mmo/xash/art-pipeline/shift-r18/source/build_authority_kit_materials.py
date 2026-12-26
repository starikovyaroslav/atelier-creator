from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
R=Path('hive-r18');O=R/'kit';O.mkdir(exist_ok=True);S=R/'materials';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rows=[]
for name,source,base in [('graphite','R18_STEEL',[86,98,102]),('bronze','R18_BRASS',[123,103,71]),('inset','R18_IRON',[63,73,75]),('ceramic','R18_VAULT',[133,150,145])]:
 x=np.array(Image.open(S/(source+'.tga')).convert('RGB'),float);l=x.mean(2);m=(l-np.median(l))/max(10,np.quantile(l,.9)-np.quantile(l,.1));rgb=np.uint8(np.clip(np.array(base)[None,None,:]+12*m[...,None],0,255));Image.fromarray(rgb).save(O/(name+'.png'));Image.open(S/(source+'_normal.tga')).save(O/(name+'_normal.png'));rows.append(dict(id=name,source=source,sourceSha256=H(S/(source+'.tga')),albedo=H(O/(name+'.png')),normal=H(O/(name+'_normal.png'))))
(O/'kit-material.proof.json').write_text(json.dumps({'status':'original-source-compatible-Blender-kit-materials','materials':rows},indent=2)+'\n')
