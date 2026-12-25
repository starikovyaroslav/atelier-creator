import json,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,fn=map(Path,sys.argv[sys.argv.index('--')+1:]);m=Mdl(fn);assert [len(x['tri']) for x in m.parts]==[380,4006,3084]
hair,body,head=m.parts;hi=next(i for i,b in enumerate(m.bones) if b['name']=='Bip01 Head');assert np.allclose((hair['w']*(hair['idx']==hi)).sum(1),1)
off=[0,len(hair['pos']),len(hair['pos'])+len(body['pos'])];groups={'hair':hair['tri'].tolist(),'body':(body['tri']+off[1]).tolist(),'head':(head['tri']+off[2]).tolist()};pairs=[('hair','body'),('hair','head'),('head','body')]
base=np.vstack(m.skin(m.bind()))/36;weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
def actual(g):
 v=[Vector(a) for a in np.vstack(m.skin(g))/36];tree={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in groups}
 return [set((i,j) for i,j in tree[a].overlap(tree[b]) if not weld[a][i].intersection(weld[b][j])) for a,b in pairs]

ids=[next(i for i,b in enumerate(m.bones) if b['name']==n) for n in ['Bip01 Neck','Bip01 Head']]
rows=[]
for k in [1,13]:
 s=m.seqs[k];ts=np.arange(0,s['frames']-1+.001,.5).tolist()
 for f in [1,.75,.5,.25,0]:
  ss=[]
  for t in ts:
   val=m.values(s,t)
   for i in ids:val[i]=(val[i][0],slerp(quat(m.bones[i]['value'][3:]),val[i][1],f))
   ss.append(len(actual(m.globals(val))[2]))
  row=dict(sequence=s['name'],neckHeadLocalDamp=f,max=max(ss),sum=sum(ss));rows.append(row);print(row,flush=True)
  if row['max']==0:break
out.write_text(json.dumps(rows,indent=2))
