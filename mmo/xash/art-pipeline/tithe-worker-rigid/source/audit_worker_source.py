import json,struct,hashlib,sys,math
from pathlib import Path
from collections import Counter
import numpy as np
P=Path(__file__).parent
sys.path.insert(0,str(P.parent))
from check_shift_atmosphere_hulls import Bsp
f=P/'source-import/worker-source.glb';d=f.read_bytes();l=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+l]);b=d[28+l:];s=g['skins'][0]['joints']; bones=[g['nodes'][n]['name'] for n in s]
def a(i):
 x=g['accessors'][i];v=g['bufferViews'][x['bufferView']];ct={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[x['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[x['type']];assert 'byteStride' not in v
 return np.frombuffer(b,dtype=ct,count=x['count']*n,offset=v.get('byteOffset',0)+x.get('byteOffset',0)).reshape(-1,n)
rows=[]
for pr in g['meshes'][0]['primitives']:
 k=pr['attributes'];pos=a(k['POSITION']);weights=a(k['WEIGHTS_0']);js=a(k['JOINTS_0']);ind=a(pr['indices']);assert np.all(ind<len(pos));assert weights.min()>=0 and js.max()<len(bones);assert np.abs(weights.sum(1)-1).max()<1e-5
 weighted=Counter()
 for i in range(len(js)):
  for jj,w in zip(js[i],weights[i]):
   if w>0:weighted[bones[jj]]+=float(w)
 rows.append({'material':g['materials'][pr['material']]['name'],'exportVertices':len(pos),'triangles':len(ind)//3,'boundsMin':pos.min(0).tolist(),'boundsMax':pos.max(0).tolist(),'maxWeightSumError':float(np.abs(weights.sum(1)-1).max()),'weightedBones':dict(weighted.most_common())})
assert sum(r['triangles'] for r in rows)==9498
# actual tool geometry mostly rigidly pelvis/spine weighted; no hand props.
tools=rows[3];assert tools['material']=='m105_tools';assert not any('Hand' in n or 'Finger' in n or 'Forearm' in n for n in tools['weightedBones'])
layout=json.loads((P.parent/'v29-clerk-source/mmo/xash/view/tithe-layout.json').read_text())
lane=[(-8.0-2.8*i/100,-5.0) for i in range(101)]
sep={}
for k,v in layout['heroProps'].items():
 f=v['foundation'];sep[k]=min(math.hypot(max(f['x'][0]-x,0,x-f['x'][1]),max(f['z'][0]-z,0,z-f['z'][1])) for x,z in lane)
for o in layout['actors']:
 if o['id']=='shift-worker':continue
 pos=o.get('position') or next(t['position'] for t in layout['interactions'] if t['id']==o['target']);sep[o['id']]=min(math.dist((x,0,z),pos) for x,z in lane)
maps=[]
for path in sys.argv[1:]:
 bs=Bsp(path);result=[]
 for start in [-7.5,-8.0]:
  for extent in [6,9,12,15]:
   pts=[((start+(-10.8-start)*i/100)*36+dx,5*36+dy) for i in range(101) for dx in range(-extent,extent+1,3) for dy in range(-extent,extent+1,3)]
   for h,z in [(1,36.03),(3,18.03)]:
    blocked=sum(bs.contents((x,y,z),h)!=-1 for x,y in pts);unsupported=sum(bs.contents((x,y,z-.13),h)!=-2 for x,y in pts);result.append({'startX':start,'extentNative':extent,'hull':h,'samples':len(pts),'blocked':blocked,'unsupported':unsupported})
    if start==-8.0:assert blocked==0 and unsupported==0,(path,h,extent,blocked,unsupported)
 maps.append({'sha256':bs.sha256,'samples':result})
out={'status':'source-and-proposed-lane-only-pass','sourceGlbSha256':hashlib.sha256(d).hexdigest(),'materials':rows,'proposedAnchor':[-8.0,0,-5.0],'oldAnchor':[-7.5,0,-5.0],'debugLaneEnd':[-10.8,0,-5.0],'separationM':sep,'maps':maps,'nativeStatus':'not compiled; no renderer used'}
print(json.dumps(out,indent=2))
