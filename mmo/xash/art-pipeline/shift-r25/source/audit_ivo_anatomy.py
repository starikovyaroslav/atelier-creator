"""Read-only exact V65 source motion diagnosis. No candidate edits."""
import sys,math,json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r.parent/'hive-r15'));from audit_native_skin import Mdl
p=r.parent/'hive-r24-ivo/hive-shift-v65-r24-ivo-foundry-checked-dist/xash/shift/cast/a_5399e67aed6233e65977.mdl';m=Mdl(p);sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha=='5399e67aed6233e65977a0a1e4143469309e9136fd7e5debe0920732175b3742';names=[b['name'] for b in m.bones];bind=m.bind()
def unit(x):return x/np.linalg.norm(x)
def angle(a,b):return math.degrees(math.acos(np.clip(np.dot(unit(a),unit(b)),-1,1)))
def ori(g,i):return g[i,:3,:3]
def pos(g,i):return g[i,:3,3]
def bone(s,n):return names.index('Bip01 '+s+' '+n)
def get(g,s):
 hand=bone(s,'Hand');elbow=bone(s,'Forearm');mcp=[bone(s,'Finger'+str(d)) for d in range(1,5)]
 palm=unit(np.mean(g[mcp,:3,3],axis=0)-pos(g,hand));fore=unit(pos(g,hand)-pos(g,elbow));lr=unit(pos(g,mcp[3])-pos(g,mcp[0]));pn=unit(np.cross(palm,lr));side=unit(np.cross(pn,palm))
 # wrist swing is direct anatomical axis misalignment, independent of pronation.
 # Signed local projections measure bend toward palm plane and side, not Euler angle.
 swing=angle(fore,palm);sag=math.degrees(math.atan2(np.dot(fore,pn),np.dot(fore,palm)));rad=math.degrees(math.atan2(np.dot(fore,side),np.dot(fore,palm)))
 rows=[]
 for d in range(1,5):
  ids=[bone(s,'Finger'+str(d)+suf) for suf in ['', '1','2']];v1=pos(g,ids[1])-pos(g,ids[0]);v2=pos(g,ids[2])-pos(g,ids[1]);local=ori(g,ids[1]).T@ori(g,ids[2]);bl=ori(bind,ids[1]).T@ori(bind,ids[2]);dip=math.degrees(Rotation.from_matrix(bl.T@local).magnitude())
  rows.append([angle(v1,palm),angle(v1,v2),dip])
 return [swing,sag,rad],rows
def agg(x):
 x=np.asarray(x);return {'median':np.median(x,axis=0).tolist(),'min':np.min(x,axis=0).tolist(),'max':np.max(x,axis=0).tolist()}
result={'status':'read-only exact V65 native anatomy','sha256':sha,'method':'forearm elbow→wrist relative to wrist→four MCP centroid; anatomical swing plus palm-normal and across-palm projections; digit MCP palm axis, PIP bend, DIP local rotation from bind. Wrist total deviation from bind mixes pronation and bend, not itself flexion.','bind':{s:get(bind,s) for s in ['L','R']},'clips':[]}
for i,sq in enumerate(m.seqs):
 rr={s:[] for s in ['L','R']}
 for f in np.arange(0,sq['frames']-1+.001,.5):
  g=m.globals(m.values(sq,f))
  for s in rr:rr[s].append(get(g,s))
 row={'index':i,'name':sq['name'],'frames':sq['frames'],'fps':sq['fps'],'samples':len(rr['L'])}
 for s,x in rr.items():row[s]={'wristSwingPalmNormalSide':agg([k[0] for k in x]),'digitsMcpPipDip':agg([k[1] for k in x])}
 result['clips'].append(row)
(r/'ivo-anatomy-v65.proof.json').write_text(json.dumps(result,indent=2)+'\n')
for q in result['clips']:
 print(q['index'],q['name'],'wrist swing',*[round(q[s]['wristSwingPalmNormalSide']['median'][0],1) for s in ['L','R']],'MCP/PIP',*[np.round(q[s]['digitsMcpPipDip']['median'],1).tolist() for s in ['L','R']])
