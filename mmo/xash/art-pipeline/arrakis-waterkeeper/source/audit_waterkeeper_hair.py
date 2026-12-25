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
bind=actual(m.bind());rr=[];print('bind',list(map(len,bind)),flush=True)
for k in [0,1,3,11,12,13]:
 s=m.seqs[k];values=[];new=[];local=[];times=np.arange(0,s['frames']-1+.001,.5).tolist()
 for t in times:
  g=m.globals(m.values(s,t));sets=actual(g);values.append(list(map(len,sets)));new.append([len(a-b) for a,b in zip(sets,bind)]);v=m.skin(g)[0];local.append((v-g[hi,:3,3])@g[hi,:3,:3]/36.)
 a=np.array(values);b=np.array(new);ll=np.array(local);err=float(np.max(np.linalg.norm(ll-ll[0],axis=2)));assert err<1e-6
 row=dict(name=s['name'],max=a.max(0).tolist(),min=a.min(0).tolist(),maxNewTrianglePairs=b.max(0).tolist(),hairLocalRigidMaxDeviationMeters=err,times=times,allFrames=values,allNewFrames=new);rr.append(row);print(s['name'],row['max'],row['maxNewTrianglePairs'],flush=True)
 out.write_text(json.dumps(dict(status='native-hair-attachment-proof',file=fn.name,pairs=pairs,bindCounts=list(map(len,bind)),hairVertices=len(hair['pos']),hairHeadWeight=1.0,sequences=rr,scope='Original alpha hair cards form scalp layers; geometric head/hair baseline intersections intentional, no new hair/body contact. Full native active integer/half poses; original opaque head and garment neckline baseline reported separately.'),indent=2))
