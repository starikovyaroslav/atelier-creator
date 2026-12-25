from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import numpy as np,hashlib,struct,json
P=Path('.');S=P/'sources/Gardener_Male_01';O=P/'waterkeeper-native';O.mkdir(exist_ok=True)
d=(P/'source-import/worker-source.glb').read_bytes();l=struct.unpack_from('<I',d,12)[0];g0=json.loads(d[20:20+l]);buf=d[28+l:];bones=[g0['nodes'][n]['name'] for n in g0['skins'][0]['joints']]
def acc(i):
 a=g0['accessors'][i];v=g0['bufferViews'][a['bufferView']];ct={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 return np.frombuffer(buf,dtype=ct,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
p=next(p for p in g0['meshes'][0]['primitives'] if g0['materials'][p['material']]['name']=='m106_body');k=p['attributes'];uv=acc(k['TEXCOORD_0']);js=acc(k['JOINTS_0']);weight=acc(k['WEIGHTS_0']);tris=acc(p['indices']).reshape(-1,3)
proof=[]
for name in ['m106_body','m106_head','m106_opacity']:
 src=S/(name+'_color.tga');image=Image.open(src);orig=np.array(image);a=orig.copy();scope={}
 if name=='m106_body':
  z=orig.astype(float);r,g,b=z.transpose(2,0,1);lum=.25*r+.55*g+.2*b;h,w=lum.shape;y,x=np.mgrid[:h,:w];weave=1.6*np.sin((x+y)*2*np.pi/13)+.8*np.sin((x-y)*2*np.pi/21)
  # Maintain source dark cloth folds, seams, scratches and sewn pockets.
  # Deep olive/taupe garment warmed by sand, softened brighter fold peaks.
  band=(r>g*1.04)&(g>b*1.32)&(lum>65)&((r-b)>30)
  cloth=(r>g*1.015)&(g>b*1.045)&(r-b>7)&(lum>19)&~band
  soft=np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=3))).astype(float)
  base=.85*lum+.15*soft;dust=4+3*np.sin(x*.021+y*.009)+2*np.sin(x*.008-y*.015)
  for i,t in enumerate([1.13,1.08,.87]):a[:,:,i][cloth]=np.clip(base*t+9+dust+weave,0,255).astype(np.uint8)[cloth]
  # Muted blue/green service bands associate the keeper with water machinery,
  # no protected emblem and no neon safety palette. Preserve local contrast.
  for i,t in enumerate([.50,.72,.68]):a[:,:,i][band]=np.clip(lum*t+7+dust,0,255).astype(np.uint8)[band]
  guard=Image.new('L',(w,h));gd=ImageDraw.Draw(guard)
  counts={}
  for label,ids in [('glove',[i for i,n in enumerate(bones) if 'Hand' in n or 'Finger' in n]),('shoe',[i for i,n in enumerate(bones) if 'Foot' in n or 'Toe' in n])]:
   wt=(weight*np.isin(js,ids)).sum(1);hit=0
   for t in tris[wt[tris].mean(1)>.45]:
    gd.polygon([tuple(np.rint(q*[w-1,h-1]).astype(int)) for q in uv[t]],fill=255);hit+=1
   counts[label]=hit
  protect=np.asarray(guard.filter(ImageFilter.MaxFilter(11)))>0;a[protect]=orig[protect];assert np.array_equal(a[protect],orig[protect])
  scope={'originalGloveShoeUvProtectedPixels':int(protect.sum()),'protectedChangedPixels':0,'protectedTriangleCounts':counts,'clothChangedPixels':int((cloth&~protect).sum()),'serviceBandChangedPixels':int((band&~protect).sum()),'palette':'dusty olive/taupe workwear and muted water-teal service bands; original geometry not altered'}
 elif name=='m106_opacity':
  assert image.mode=='RGBA' and np.array_equal(a,orig);alpha=a[:,:,3]
  scope={'sourceAlphaExact':True,'sourceTransparentPixels':int((alpha==0).sum()),'sourceOpaquePixels':int((alpha==255).sum()),'sourcePartialPixels':int(((alpha>0)&(alpha<255)).sum()),'nativeMaskedRequired':True}
 else:
  assert np.array_equal(a,orig);scope={'headPixelExact':True}
 out=O/(name+'-authored.png');Image.fromarray(a).save(out);proof.append(dict(material=name,changedPixels=int(np.any(a!=orig,axis=2).sum()),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),authoredSHA256=hashlib.sha256(out.read_bytes()).hexdigest(),**scope))
(O/'garment-proof.json').write_text(json.dumps(proof,indent=2))
