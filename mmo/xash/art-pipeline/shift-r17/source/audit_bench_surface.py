"""Independent native triangle vs exact BSP physical bench AABB, all integer
and half frames of active sit/stand and native standing pose. No synthetic poses."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'../hive-r15'));from audit_native_skin import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;m=Mdl(P/'clerk-native/worker-weighted.mdl');part=next(i for i,x in enumerate(m.parts) if 'f101_body' in x['name']);tri=m.parts[part]['tri'].tolist();box=[(-220,-295,0),(-198,-295,0),(-198,-212,0),(-220,-212,0),(-220,-295,20),(-198,-295,20),(-198,-212,20),(-220,-212,20)];faces=[(0,3,2),(0,2,1),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)];obb=BVHTree.FromPolygons([Vector(a) for a in box],faces,all_triangles=True,epsilon=1e-4);rr=[]
for si in [0,14,15,16]:
 s=m.seqs[si];rows=[]
 for f in np.arange(0,s['frames']-1+.001,.5):
  p=m.skin(m.globals(m.values(s,float(f))))[part];w=np.c_[p[:,1]-187.2,-p[:,0]-255.6,p[:,2]];tree=BVHTree.FromPolygons([Vector(a) for a in w],tri,all_triangles=True,epsilon=1e-4);o=tree.overlap(obb);inside=((w[:,0]>-220.001)&(w[:,0]<-197.999)&(w[:,1]>-295.001)&(w[:,1]<-211.999)&(w[:,2]>-.001)&(w[:,2]<19.999)).sum();rows.append(dict(frame=float(f),surfaceIntersectionPairs=len(o),insideVertices=int(inside)))
 r=dict(name=s['name'],frames=len(rows),surfaceMax=max(x['surfaceIntersectionPairs'] for x in rows),insideMax=max(x['insideVertices'] for x in rows),rows=rows);rr.append(r);print({k:v for k,v in r.items() if k!='rows'},flush=True)
(P/'bench-surface-native.proof.json').write_text(json.dumps(rr,indent=2))
