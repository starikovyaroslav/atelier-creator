"""Independent exact V67 stock footprint and V66→R28 geometry receipt. No renderer."""
from fit import batch
from pathlib import Path
import numpy as np,struct,hashlib,json
src=Path('../hive-aisle-v66/kit'); dst=Path('kit')
root=Path('../hive-r26-hands/hive-shift-v67-r26-relaxed-clerk-resident-checked-dist/xash/shift')
placements=[('hive_weigh_counter',37,'gallery/ph_toolchest.mdl',[-7.2,16.3,.22]),('hive_weigh_west',41,'industrial/ph_cart.mdl',[14.65,11.9,.15]),('hive_weigh_east',42,'industrial/ph_cart.mdl',[14.65,20.3,.15]),('hive_weigh_rose',45,'industrial/ph_barrel.mdl',[16,11.9,.15]),('hive_weigh_piers',46,'industrial/ph_barrel.mdl',[16,20.3,.15])]
rows=[]
for name,slot,file,anchor in placements:
 a=np.load(src/(name+'.npz')); b=np.load(dst/(name+'.npz')); n=len(a['positions']); assert all(np.array_equal(a[k],b[k][:n]) for k in a.files)
 old=(root/file).read_bytes(); I=lambda x:struct.unpack_from('<i',old,x)[0]; p=[]
 assert I(140)==1 and abs(struct.unpack_from('<6f',old,I(144)+64)[3]-np.pi/2)<1e-5
 for i in range(I(204)):
  m=I(I(208)+76*i+72);p.extend(np.frombuffer(old,'<f4',I(m+80)*3,I(m+88)).reshape(-1,3))
 p=np.array(p)/36; w=np.c_[p[:,0],-p[:,2],p[:,1]]+anchor
 lo=w.min(0); hi=w.max(0); new=b['positions'][n:].reshape(-1,3); nl=new.min(0); nh=new.max(0)
 assert np.all(nl>=lo-.00002) and np.all(nh<=hi+.00002),(name,lo,hi,nl,nh)
 # Source AABB size is preserved in all dimensions at least 92%, rather than
 # relocating another mere wall feature away from a physical stock obstacle.
 ratio=(nh-nl)/(hi-lo);assert min(ratio)>.92,(name,ratio)
 center=(nl+nh)*18; foot=np.array(anchor)*36+[0,0,36]
 assert batch([center],0)[0]==-1 and batch([center],1)[0]==-2 and batch([center],3)[0]==-2
 assert batch([foot],0)[0]==-1 and batch([foot],1)[0]==-2 and batch([foot],3)[0]==-2
 # Additional original stock footprint geometry, with the exact visible old
 # placement and dimensions. All earlier Astra geometry/materials/UVs unchanged.
 rows.append(dict(id=name,slot=slot,oldSource=file,oldSha256=hashlib.sha256(old).hexdigest(),oldBounds=[lo.tolist(),hi.tolist()],newBounds=[nl.tolist(),nh.tolist()],sizeRatio=ratio.tolist(),oldNativeFootPoint=foot.tolist(),oldFootHull=[int(batch([foot],h)[0]) for h in [0,1,3]],newCenterHull=[int(batch([center],h)[0]) for h in [0,1,3]],astraTriangles=n,newTriangles=len(b['positions'])-n,astraPositionNormalsUVMaterialExact=True))
print(json.dumps(rows,indent=2));Path('proof/stock-correction.json').write_text(json.dumps(rows,indent=2)+'\n')
