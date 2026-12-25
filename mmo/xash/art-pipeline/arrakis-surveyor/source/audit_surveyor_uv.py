import json,struct
from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np
P=Path('.').resolve();p=P/'source-import/worker-source.glb';d=p.read_bytes();l=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+l]);b=d[28+l:];s=g['skins'][0]['joints'];bones=[g['nodes'][n]['name'] for n in s]
def a(i):
 x=g['accessors'][i];v=g['bufferViews'][x['bufferView']];ct={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[x['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[x['type']]
 return np.frombuffer(b,dtype=ct,count=x['count']*n,offset=v.get('byteOffset',0)+x.get('byteOffset',0)).reshape(-1,n)
pr=g['meshes'][0]['primitives'][0];k=pr['attributes'];uv=a(k['TEXCOORD_0']);js=a(k['JOINTS_0']);w=a(k['WEIGHTS_0']);tri=a(pr['indices']).reshape(-1,3)
handIds=[i for i,n in enumerate(bones) if 'Hand' in n or 'Finger' in n];footIds=[i for i,n in enumerate(bones) if 'Foot' in n or 'Toe' in n]
original=np.array(Image.open(P.parent/'arrakis-r4/roles/sources/Construction_Male_03/m102_body_color.tga').convert('RGB'));authored=np.array(Image.open(P/'worker-native/m102_body-authored.png'));h,ww=original.shape[:2];delta=np.any(original!=authored,axis=2);out=[]
for ids,label in [(handIds,'hands'),(footIds,'shoes')]:
 wt=(w*np.isin(js,ids)).sum(1)
 for threshold in [.95,.5]:
  fs=tri[wt[tri].mean(1)>threshold];mask=Image.new('L',(ww,h));dr=ImageDraw.Draw(mask)
  for t in fs:dr.polygon([tuple(np.rint(q*[ww-1,h-1]).astype(int)) for q in uv[t]],fill=255)
  px=np.array(mask)>0;changed=int(np.count_nonzero(px&delta));out.append(dict(region=label,weightThreshold=threshold,triangles=len(fs),pixels=int(px.sum()),changedPixels=changed))
print(json.dumps(out,indent=2));(P/'worker-native/uv-preservation-proof.json').write_text(json.dumps(out,indent=2))
