"""Read exact old rendered stock native-model bounds and original anchor
placements. Confirm root bone X +90° and yaw +90°, hence world(x,y,h) =
anchor + old local(z,x,y). No use of old geometry as authored new model."""
import struct,hashlib,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];parent=R.parent/'hive-r18/hive-shift-v59-r18-authority-axis-checked-dist'
B=(parent/'xash/shift/hive_shift_vii_art.bsp').read_bytes();assert hashlib.sha256(B).hexdigest()=='93d65efab7282e2e7aa9ce1276efe03331b8b7366986349e55623da2a3a96ea3'
def read(path):
 raw=path.read_bytes();assert raw[:4]==b'IDST' and struct.unpack_from('<i',raw,4)[0]==10
 nb,off=struct.unpack_from('<2i',raw,140);assert nb==1
 v=struct.unpack_from('<6f',raw,off+64);assert abs(v[3]-np.pi/2)<.00001 and max(abs(x) for i,x in enumerate(v) if i!=3)<.00001
 n,off=struct.unpack_from('<2i',raw,204);p=[]
 for i in range(n):
  num,_,mo=struct.unpack_from('<3i',raw,off+i*76+64)
  for j in range(num):
   m=mo+j*112;nv=struct.unpack_from('<i',raw,m+80)[0];vp=struct.unpack_from('<i',raw,m+88)[0];p.extend(np.frombuffer(raw[vp:vp+nv*12],'<f4').reshape(nv,3))
 vtx=np.array(p,float)/36
 return dict(sha256=hashlib.sha256(raw).hexdigest(),localMin=vtx.min(0).tolist(),localMax=vtx.max(0).tolist(),vertices=len(vtx),rootXRotationRad=v[3]),vtx
placements=[
 ('lower_records_cabinet',36,'gallery/ph_commode.mdl',[-16.9,-12.2,.15],[18024,16252]),
 ('upper_records_cabinet_A',18,'ready-props/ph_cabinet.mdl',[-16.95,1.6,3.],[15982]),
 ('upper_records_cabinet_B',17,'ready-props/ph_cabinet.mdl',[-16.95,4.8,3.],[8875,15982])]
rows=[]
for id,slot,file,c,faces in placements:
 record,p=read(parent/'xash/shift'/file)
 world=np.c_[p[:,2],p[:,0],p[:,1]]+np.array(c)
 rows.append(dict(id=id,slot=slot,sourceFile=file,anchorNativeM=c,oldBodyWorldMin=world.min(0).tolist(),oldBodyWorldMax=world.max(0).tolist(),originalNativeFootprintSourceFaces=faces,**record))
(R/'original-cabinet-footprints.proof.json').write_text(json.dumps(dict(status='exact-stock-native-world-bounds-v59-source',baseBspSha=hashlib.sha256(B).hexdigest(),placements=rows),indent=2)+'\n')
for a in rows:print(a['id'],a['oldBodyWorldMin'],a['oldBodyWorldMax'])
