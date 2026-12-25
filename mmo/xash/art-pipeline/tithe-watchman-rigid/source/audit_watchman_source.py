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
assert sum(r['triangles'] for r in rows)==8645
assert rows[2]['material']=='m134_helmet' and set(rows[2]['weightedBones'])<={'Bip01 Head','Bip01 Spine2','Bip01 MJaw','Bip01 Neck'}
layout=json.loads((P.parent/'v31-worker-source/mmo/xash/view/tithe-layout.json').read_text())
lane=[(16,3,-17+4*i/100) for i in range(101)]
sep={}
for k,v in layout['heroProps'].items():
 f=v['foundation'];sep[k]=min(math.sqrt(max(f['x'][0]-x,0,x-f['x'][1])**2+max(f['z'][0]-z,0,z-f['z'][1])**2+max(f['y'][0]-y,0,y-f['y'][1])**2) for x,y,z in lane)
for o in layout['actors']:
 if o['id']=='watchman':assert o['position']==[16,3,-17];continue
 pos=o.get('position') or next(t['position'] for t in layout['interactions'] if t['id']==o['target']);sep[o['id']]=min(math.dist(p,pos) for p in lane)
maps=[]
for path in sys.argv[1:]:
 bs=Bsp(path);result=[]
 for extent in [6,9,12,15]:
  pts=[(x*36+dx,-z*36+dy) for x,y,z in lane for dx in range(-extent,extent+1,3) for dy in range(-extent,extent+1,3)]
  for h,z in [(1,144.03),(3,126.03)]:
   blocked=sum(bs.contents((x,y,z),h)!=-1 for x,y in pts);unsupported=sum(bs.contents((x,y,z-.13),h)!=-2 for x,y in pts);result.append({'extentNative':extent,'hull':h,'samples':len(pts),'blocked':blocked,'unsupported':unsupported});assert blocked==0 and unsupported==0,(path,h,extent,blocked,unsupported)
 # Upper deck viewer route from exact stair top [14,3,-11] stays on deck
 # before viewing the patrol at x16. Avoid rail and do not claim actual stair climb.
 views=[(14,-11),(14,-12.5),(13.5,-15),(13.5,-17)];np=0
 for (x,z),(xx,zz) in zip(views,views[1:]):
  for i in range(101):
   for dx in [-6,0,6]:
    for dy in [-6,0,6]:
     q=((x+(xx-x)*i/100)*36+dx,-(z+(zz-z)*i/100)*36+dy,144.03);assert bs.contents(q,1)==-1 and bs.contents((q[0],q[1],143.9),1)==-2;np+=1
 maps.append({'sha256':bs.sha256,'samples':result,'viewerUpperDeckSamples':np})
out={'status':'source-and-existing-elevated-lane-only-pass','sourceGlbSha256':hashlib.sha256(d).hexdigest(),'materials':rows,'anchor':[16,3,-17],'laneEnd':[16,3,-13],'separationM':sep,'maps':maps,'nativeStatus':'not compiled; no renderer used; actual stair approach pending'}
print(json.dumps(out,indent=2))
