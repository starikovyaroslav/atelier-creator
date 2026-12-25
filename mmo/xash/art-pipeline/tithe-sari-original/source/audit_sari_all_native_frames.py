"""Audit every decoded native frame and midpoint, including exact failure phases."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from audit_native_skin import Mdl
def audit(path):
 m=Mdl(path);bind=m.bind();bv=m.skin(bind);base=[np.linalg.norm(v[p['tri']]-np.roll(v[p['tri']],1,axis=1),axis=2) for p,v in zip(m.parts,bv)]
 rest=np.array([np.linalg.norm(b['value'][:3]) for b in m.bones]);active=np.array([b['parent']>=0 and b['name']!='spine05' for b in m.bones]);rows=[]
 for k,s in enumerate(m.seqs):
  ts=sorted(set([x*.5 for x in range(2*(s['frames']-1)+1)]+[(s['frames']-1)*f for f in [.466383,.564599,.6609195776755884,.6774]]));growth=(-1,None);ratio=(-1,None);bone=(-1,None);wr=[];target=[]
  for t in ts:
   values=m.values(s,t);delta=abs(np.array([np.linalg.norm(x[0]) for x in values])-rest);delta[~active]=0;j=int(delta.argmax())
   if delta[j]>bone[0]:bone=(float(delta[j]),dict(bone=m.bones[j]['name'],frame=t,rest=float(rest[j]),posed=float(np.linalg.norm(values[j][0]))))
   g=m.globals(values);vs=m.skin(g)
   for pi,(p,v,e) in enumerate(zip(m.parts,vs,base)):
    tri=v[p['tri']];le=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2);d=le-e;r=le/np.maximum(e,.1)
    for arr,cur,typ in [(d,growth,'growth'),(r,ratio,'ratio')]:
     a,b=np.unravel_index(arr.argmax(),arr.shape);val=float(arr[a,b])
     if val>cur[0]:
      row=dict(frame=t,part=pi,triangle=int(a),edge=int(b),bind=float(e[a,b]),posed=float(le[a,b]),growth=float(d[a,b]),ratio=float(r[a,b]))
      if typ=='growth':growth=(val,row)
      else:ratio=(val,row)
    if pi==1 and len(le)>2790 and (any(abs(t-(s['frames']-1)*f)<1e-8 for f in [.466383,.564599,.6609195776755884,.6774])):
     i=2790;target.append(dict(frame=t,triangle=i,bind=e[i].tolist(),posed=le[i].tolist()))
   for hand in ['wrist.L','wrist.R']:
    j=next((j for j,b in enumerate(m.bones) if b['name']==hand),None)
    if j is not None:wr.append(dict(bone=hand,frame=t,length=float(np.linalg.norm(values[j][0])),bind=float(rest[j])))
  row=dict(index=k,name=s['name'],frames=s['frames'],tested=len(ts),maxEdgeGrowth=growth[1],maxEdgeRatio=ratio[1],maxSegmentDeviationUnits=bone[0],worstBone=bone[1],maxHandSegmentDeviationUnits=max((abs(x['length']-x['bind']) for x in wr),default=0),targetTriangle=target)
  rows.append(row);print(path.name,s['name'], 'growth',round(growth[0],3),'bone',round(bone[0],5),'hand',round(row['maxHandSegmentDeviationUnits'],5),flush=True)
 return dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),framesTested=sum(r['tested'] for r in rows),sequences=rows)
out=Path(sys.argv[1]);res=[]
for fn in sys.argv[2:]:
 res.append(audit(Path(fn)));out.write_text(json.dumps(res,indent=2))
