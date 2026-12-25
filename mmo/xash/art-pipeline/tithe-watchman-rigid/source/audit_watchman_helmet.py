"""Native exact mesh helmet/face/neck collar overlap diagnostic.
Original nested components can physically contact and are not assumed disjoint.
Report bind baseline, active per-pose pairs, new cross-part contacts, and severe hand hits."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,fn=map(Path,sys.argv[sys.argv.index('--')+1:]);m=Mdl(fn);he,bo,fa=0,1,2
assert [len(x['tri']) for x in m.parts]==[2279,3314,3052]
helmet=m.parts[he];body=m.parts[bo];face=m.parts[fa];hf={i for i,b in enumerate(m.bones) if b['name']=='Bip01 Head'};hand={i for i,b in enumerate(m.bones) if 'Hand' in b['name'] or 'Finger' in b['name']};hp=(np.isin(helmet['idx'],list(hf))*helmet['w']).sum(1)[helmet['tri']].mean(1);bp=(np.isin(body['idx'],list(hand))*body['w']).sum(1)[body['tri']].mean(1)
offsets=[0,len(helmet['pos']),len(helmet['pos'])+len(body['pos'])]
groups={'shell':helmet['tri'][hp>=.95].tolist(),'collar':helmet['tri'][hp<.95].tolist(),'head':(face['tri']+offsets[2]).tolist(),'body':(body['tri']+offsets[1]).tolist(),'hands':(body['tri'][bp>.5]+offsets[1]).tolist()}
pairs=[('shell','head'),('collar','head'),('shell','body'),('collar','body'),('shell','hands'),('collar','hands')];base=np.vstack(m.skin(m.bind()))/36
weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
def actual(g):
 v=[Vector(a) for a in np.vstack(m.skin(g))/36];tree={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in groups}
 return [set((i,j) for i,j in tree[a].overlap(tree[b]) if not weld[a][i].intersection(weld[b][j])) for a,b in pairs]
bind=actual(m.bind());rr=[];print('bind',list(map(len,bind)),'triangles',{k:len(v) for k,v in groups.items()},flush=True)
for si in [0,1,3,11,12,13]:
 s=m.seqs[si];values=[];new=[];ts=np.arange(0,s['frames']-1+.001,.5).tolist()
 for t in ts:
  sets=actual(m.globals(m.values(s,t)));values.append(list(map(len,sets)));new.append([len(a-b) for a,b in zip(sets,bind)])
 v=np.array(values);n=np.array(new);row=dict(name=s['name'],max=v.max(0).tolist(),min=v.min(0).tolist(),maxNewTrianglePairs=n.max(0).tolist(),times=ts,allFrames=values,allNewFrames=new);rr.append(row);print(s['name'],row['max'],row['maxNewTrianglePairs'],flush=True)
 out.write_text(json.dumps(dict(file=fn.name,pairs=pairs,bindCounts=list(map(len,bind)),trianglesByRegion={k:len(v) for k,v in groups.items()},sequences=rr,scope='Original nested helmet, face and protective collar contact measured at bind and every active native integer/half pose; severe new hand or shell-body intersection must be absent, intentional collar/face contacts require visual review and localized measurement.'),indent=2))
