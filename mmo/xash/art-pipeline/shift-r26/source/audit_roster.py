"""Read-only V66 exact native character anatomical audit; no model edits."""
import sys,math,json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parent;W=R.parent;sys.path.insert(0,str(W/'hive-r15'));from audit_native_skin import Mdl
D=W/'hive-r25/hive-shift-v66-r25-ivo-relaxed-idle-checked-dist';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert H(D/'hive-build-manifest.json')=='bb3853ed7ca74758c287fa3c87447014e7fb130d59d0649646e6f7c2e1c25404'
def unit(x):return x/np.linalg.norm(x)
def angle(a,b):return math.degrees(math.acos(np.clip(np.dot(unit(a),unit(b)),-1,1)))
def agg(x):
 x=np.asarray(x);return dict(median=np.median(x,axis=0).tolist(),min=np.min(x,axis=0).tolist(),max=np.max(x,axis=0).tolist())
def audit(p,item):
 m=Mdl(p);assert H(p)==item['sha'];names=[b['name'] for b in m.bones];bind=m.bind();rocket='Bip01 L Hand' in names
 def indices(side):
  if rocket:
   pre='Bip01 '+side+' ';return names.index(pre+'Hand'),names.index(pre+'Forearm'),[[names.index(pre+'Finger'+str(d)+s) for s in ['','1','2']] for d in range(1,5)]
  return names.index('wrist.'+side),names.index('lowerarm01.'+side),[[names.index('finger'+str(d)+'-'+str(k)+'.'+side) for k in range(1,4)] for d in range(2,6)]
 def get(g,side):
  h,e,digit=indices(side);mcp=[d[0] for d in digit];palm=unit(np.mean(g[mcp,:3,3],axis=0)-g[h,:3,3]);fore=unit(g[h,:3,3]-g[e,:3,3]);lr=unit(g[mcp[3],:3,3]-g[mcp[0],:3,3]);pn=unit(np.cross(palm,lr));ss=unit(np.cross(pn,palm));w=[angle(fore,palm),math.degrees(math.atan2(np.dot(fore,pn),np.dot(fore,palm))),math.degrees(math.atan2(np.dot(fore,ss),np.dot(fore,palm)))];fg=[]
  for a,b,c in digit:
   v1=g[b,:3,3]-g[a,:3,3];v2=g[c,:3,3]-g[b,:3,3];l=g[b,:3,:3].T@g[c,:3,:3];bl=bind[b,:3,:3].T@bind[c,:3,:3];dip=math.degrees(Rotation.from_matrix(bl.T@l).magnitude());fg.append([angle(v1,palm),angle(v1,v2),dip])
  return w,fg
 result=dict(style=item['style'],path=p.relative_to(D).as_posix(),sha256=H(p),rig='Rocketbox80' if rocket else 'MakeHuman',bones=m.n,vertices=sum(len(p['pos']) for p in m.parts),bind={s:get(bind,s) for s in ['L','R']},clips=[])
 for k in (0,1,3,11,12,13,14):
  sq=m.seqs[k];rr={s:[] for s in ['L','R']}
  for f in np.arange(0,sq['frames']-1+.001,.5):
   g=m.globals(m.values(sq,f))
   for s in rr:rr[s].append(get(g,s))
  row=dict(index=k,name=sq['name'],frames=sq['frames'],fps=sq['fps'],samples=len(rr['L']))
  for s,x in rr.items():row[s]=dict(wristSwingPalmNormalSide=agg([k[0] for k in x]),digitsMcpPipDip=agg([k[1] for k in x]))
  result['clips'].append(row)
 return result
out=[]
for mp in [D/'xash/shift/cast/manifest.json',D/'xash/worlds/hive/tithe/cast/manifest.json']:
 for a in json.load(open(mp)):
  if a['style']=='default':continue
  row=audit(mp.parent/a['file'],a);out.append(row);print(row['style'],row['rig'],[(x['name'],*[round(x[s]['wristSwingPalmNormalSide']['median'][0],1) for s in ['L','R']],*[round(np.median(np.array(x[s]['digitsMcpPipDip']['median'])[:,1]),1) for s in ['L','R']]) for x in row['clips'][:3]],flush=True)
(R/'exact-v66-roster-anatomy.json').write_text(json.dumps(dict(status='read-only V66 exact source-native anatomy',manifest=H(D/'hive-build-manifest.json'),method='anatomical wrist swing forearm→wrist to wrist→four MCP centroid, independent of pronation; midfinger joint PIP bend, distal local rotation from bind, source rig-specific digit names',actors=out),indent=2)+'\n')
