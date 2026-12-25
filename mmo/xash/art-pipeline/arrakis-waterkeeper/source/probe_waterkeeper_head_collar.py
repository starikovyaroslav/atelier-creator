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

prior=json.load(open(str(Path('waterkeeper-native/hair-proof.json'))))
for k in [1,13]:
 s=m.seqs[k];r=next(q for q in prior['sequences'] if q['name']==s['name']);t=r['times'][int(np.argmax(np.array(r['allFrames'])[:,2]))]
 g=m.globals(m.values(s,t));v=np.vstack(m.skin(g))/36;sets=actual(g)[2];a,b=pairs[2];q=np.array([v[groups[a][i]].mean(0) for i,j in sets]);r0=np.array([base[groups[a][i]].mean(0) for i,j in sets]);print(s['name'],t,len(sets),'posed',q.min(0).round(3),q.max(0).round(3),'bind',r0.min(0).round(3),r0.max(0).round(3))
