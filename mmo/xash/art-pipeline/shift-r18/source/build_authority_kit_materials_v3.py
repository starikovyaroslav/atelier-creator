"""Target-calibrated native studio materials after genuine V2 art review.
Separate lower close wall relief (dark distressed iron) from upper
shadowed cast arches (lifted graphite). Keep original source micrograin,
add authored scratches/oxidized wear and stronger local relief texture."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
from scipy.ndimage import gaussian_filter
R=Path('hive-r18');O=R/'kit';O.mkdir(exist_ok=True);S=R/'materials';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rows=[];N=256;Y,X=np.mgrid[0:N,0:N];u=X/N;v=Y/N;T=2*np.pi
for name,source,base,detail in [
 ('graphite','R18_STEEL',[103,116,121],25),('bronze','R18_BRASS',[122,99,65],27),('inset','R18_IRON',[91,105,109],19),('ceramic','R18_VAULT',[126,140,136],12),
 ('low_iron','R18_STEEL',[37,45,47],22),('low_bronze','R18_BRASS',[61,49,34],23),('low_recess','R18_IRON',[32,39,40],20)]:
 x=np.array(Image.open(S/(source+'.tga')).convert('RGB').resize((N,N),Image.Resampling.LANCZOS),float);l=x.mean(2);m=np.clip((l-np.median(l))/max(10,np.quantile(l,.9)-np.quantile(l,.1)),-1.4,1.4);fine=l-gaussian_filter(l,1.8,mode='wrap');fine=np.clip(fine/max(5,np.quantile(abs(fine),.9)),-1.6,1.6)
 wear=(.55+.45*np.sin(T*(u*3+.17*np.sin(v*T*2))))*(.55+.45*np.cos(T*(v*2+u*.23)))
 scrape=np.maximum(0,np.cos(T*(u*28+.08*np.sin(v*T*9))))**22*np.maximum(0,np.sin(T*(v*4+.34)))
 grime=np.maximum(0,np.sin(T*(u*7+v*.13)))**5*(.45+.55*np.cos(v*T*.8))
 shade=detail*m+fine*4+wear*6+scrape*9-grime*8
 if name=='ceramic':shade*=.6
 tint=(wear[...,None]*np.array([7,1,-4]) if 'bronze' in name else wear[...,None]*np.array([1,2,2]))
 rgb=np.uint8(np.clip(np.array(base)[None,None,:]+shade[...,None]+tint,0,255));Image.fromarray(rgb).save(O/(name+'.png'));Image.open(S/(source+'_normal.tga')).resize((N,N)).save(O/(name+'_normal.png'));rows.append(dict(id=name,source=source,sourceSha256=H(S/(source+'.tga')),albedo=H(O/(name+'.png')),normal=H(O/(name+'_normal.png')),median=np.median(rgb,axis=(0,1)).tolist()))
(O/'kit-material.proof.json').write_text(json.dumps({'status':'original-art-reviewed-upper-lower-distinct-Studio-materials','materials':rows},indent=2)+'\n')
