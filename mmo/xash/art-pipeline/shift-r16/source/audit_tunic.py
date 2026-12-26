import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'../hive-r15'));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
p=Path(__file__).resolve().parent;m=Mdl(p/'clerk-native/worker-weighted.mdl');i=next(i for i,x in enumerate(m.parts) if 'registrar_uniform' in x['name']);j=next(i for i,x in enumerate(m.parts) if 'm005_body' in x['name']);base=m.skin(m.bind());x=m.parts[i];y=m.parts[j];rr=[]
# Real two surface intersection, plus native garment edge growth measured against bind.
# Front and back skin can touch lower/taper seam intentionally; any intersecting
# central front chest triangles indicate old lapels can poke through.
center=base[i][x['tri']].mean(1)/36;print('bind extent',center.min(0),center.max(0));uv=x['uv'].mean(1);core=(uv[:,0]>512*.41)&(uv[:,0]<512*.59)&(uv[:,1]>512*.15)&(uv[:,1]<512*.85)
for si in [0,1,3,11,12,13]:
 s=m.seqs[si];vls=[];edge=[];core_intersect=[]
 rest=base[i][x['tri']];edges=np.linalg.norm(rest-np.roll(rest,1,axis=1),axis=2)
 for f in np.arange(0,s['frames']-1+.0001,.5):
  v=m.skin(m.globals(m.values(s,float(f))));a=BVHTree.FromPolygons([Vector(k/36) for k in v[i]],x['tri'].tolist(),all_triangles=True,epsilon=1e-5);b=BVHTree.FromPolygons([Vector(k/36) for k in v[j]],y['tri'].tolist(),all_triangles=True,epsilon=1e-5);o=a.overlap(b);vls.append(len(o));core_intersect.append(sum(core[u] for u,w in o));q=v[i][x['tri']];edge.append(float((np.linalg.norm(q-np.roll(q,1,axis=1),axis=2)-edges).max()))
 r=dict(seq=si,name=s['name'],intersectionsMax=max(vls),centralIntersectionsMax=int(max(core_intersect)),maxEdgeGrowthNative=max(edge));rr.append(r);print(r,flush=True)
(p/'tunic-native.proof.json').write_text(json.dumps(rr,indent=2))
