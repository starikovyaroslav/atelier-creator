import sys,json,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'../hive-r15'));from audit_native_skin import Mdl
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;m=Mdl(P/'clerk-native/worker-weighted.mdl');pi=next(i for i,x in enumerate(m.parts) if 'f101_body' in x['name']);tri=m.parts[pi]['tri'];box=np.array([[-220,-295,0],[-198,-212,20]],float);bverts=[(-220,-295,0),(-198,-295,0),(-198,-212,0),(-220,-212,0),(-220,-295,20),(-198,-295,20),(-198,-212,20),(-220,-212,20)];faces=[(0,3,2),(0,2,1),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)];obb=BVHTree.FromPolygons([Vector(a) for a in bverts],faces,all_triangles=True,epsilon=1e-4)
def clip(poly,axis,bound,sign):
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  ina=(a[axis]-bound)*sign>=0;inb=(b[axis]-bound)*sign>=0
  if ina:out.append(a)
  if ina!=inb:
   f=(bound-a[axis])/(b[axis]-a[axis]);out.append(a+(b-a)*f)
 return np.array(out)
rr=[]
for k in [14,15,16]:
 s=m.seqs[k];rows=[]
 for f in np.arange(0,s['frames']-1+.001,.5):
  v=m.skin(m.globals(m.values(s,float(f))))[pi];w=np.c_[v[:,1]-187.2,-v[:,0]-255.6,v[:,2]];tree=BVHTree.FromPolygons([Vector(a) for a in w],tri.tolist(),all_triangles=True,epsilon=1e-4);o=tree.overlap(obb);pts=[];bounds=[]
  for i in set(a for a,b in o):
   poly=w[tri[i]]
   for axis in range(3):
    for sign,bound in [(1,box[0,axis]),(-1,box[1,axis])]:
     if len(poly):poly=clip(poly,axis,bound,sign)
   if len(poly):pts.extend(poly.tolist());bounds.append({'tri':int(i),'points':poly.tolist()})
  if pts:
   pts=np.array(pts);z=float(pts[:,2].min());dep=20-z;rr.append(dict(seq=k,frame=float(f),pairs=len(o),points=len(pts),depth=dep,worldMin=pts.min(0).tolist(),worldMax=pts.max(0).tolist(),triangles=bounds));rows.append(dep)
 print(s['name'],'maxDepthUnits',max(rows,default=0),flush=True)
(P/'bench-intersection-depth.proof.json').write_text(json.dumps(rr,indent=2))
