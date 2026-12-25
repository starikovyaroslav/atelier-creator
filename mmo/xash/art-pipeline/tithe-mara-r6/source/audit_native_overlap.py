"""Actual decoded skin triangle BVH articulation checks, no render."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);rows=[]
for fn in args[1:]:
 m=Mdl(Path(fn));base=m.skin(m.bind())[1]/36.;tri=m.parts[1]['tri'];center=base[tri].mean(1);x,y,z=center.T
 flags={'torso':(abs(x)<.205)&(.72<z)&(z<1.44),'lower':(.09<z)&(z<.85),'Lglove':(x>.46)&(z>.72),'Rglove':(x<-.46)&(z>.72),'Larm':(x>.235)&(.72<z)&(z<1.45),'Rarm':(x<-.235)&(.72<z)&(z<1.45),'Lleg':(x>.028)&(z<.82),'Rleg':(x<-.028)&(z<.82)}
 groups={k:tri[v].tolist() for k,v in flags.items()};weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
 rr=[]
 for si in [0,1,3,11,12,13]:
  s=m.seqs[si];values=[]
  for t in range(s['frames']):
   skin=m.skin(m.globals(m.values(s,t)))[1]/36.;v=[Vector(a) for a in skin];trees={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in groups}
   pairs=[('Lglove','torso'),('Lglove','lower'),('Larm','torso'),('Rglove','torso'),('Rglove','lower'),('Rarm','torso'),('Lleg','Rleg')]
   c=[sum(not weld[a][i].intersection(weld[b][j]) for i,j in trees[a].overlap(trees[b])) for a,b in pairs]
   values.append(c)
  vals=np.array(values);row=dict(name=s['name'],pairs=pairs,max=vals.max(0).tolist(),sum=vals.sum(0).tolist(),allFrames=values);rr.append(row);print(Path(fn).name,s['name'],row['max'],row['sum'],flush=True)
 rows.append(dict(file=Path(fn).name,sequences=rr));out.write_text(json.dumps(rows,indent=2))
