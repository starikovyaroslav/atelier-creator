import sys,json,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path('../clerk-rigid-next').resolve()));from audit_native_skin import Mdl
base=Path('../hive-r14/hive-shift-v55-r14-gallery-checked-dist/xash/shift/cast')
rows=[]
for role,f in [('registrar','a_c21ec3651897707971d5.mdl'),('Rem','a_672169c2f14a16993adb.mdl')]:
 m=Mdl(base/f);names={b['name']:i for i,b in enumerate(m.bones)};print(role,list(names)[:18])
 hand=[names[k] for k in (['wrist.L','wrist.R'] if role=='registrar' else ['Bip01 L Hand','Bip01 R Hand'])]
 head=names['head' if role=='registrar' else 'Bip01 Head']
 pelvis=names['spine05' if role=='registrar' else 'Bip01 Pelvis']
 # The exact native bone names and height references remain in proof.
 bind=m.bind();rest=m.skin(bind);edges=[np.linalg.norm(v[p['tri']]-np.roll(v[p['tri']],1,axis=1),axis=2) for v,p in zip(rest,m.parts)]
 clips=[]
 for k in (0,1,3,11,12,13):
  seq=m.seqs[k];data=[]
  for t in np.arange(0,seq['frames']-1,.5):
   g=m.globals(m.values(seq,float(t)));v=m.skin(g)
   ph=g[pelvis,:3,3];hh=g[head,:3,3];hands=g[hand,:3,3]
   handHeight=(hands[:,2]-ph[2])/36;handToHead=np.linalg.norm(hands-hh,axis=1)/36
   growth=max(float((np.linalg.norm(x[p['tri']]-np.roll(x[p['tri']],1,axis=1),axis=2)-e).max()) for x,p,e in zip(v,m.parts,edges))
   data.append({'frame':float(t),'wristAbovePelvisM':handHeight.tolist(),'wristToHeadM':handToHead.tolist(),'maxEdgeGrowthNative':growth,'wrists':(hands/36).tolist()})
  h=np.array([d['wristAbovePelvisM'] for d in data]);dist=np.array([d['wristToHeadM'] for d in data]);clip={'sequence':k,'label':seq['name'],'duration':(seq['frames']-1)/seq['fps'],'samples':len(data),'wristHeightRangeM':[[float(h[:,i].min()),float(h[:,i].max())] for i in range(2)],'wristHeadMinM':dist.min(0).tolist(),'worstEdgeGrowthNative':max(d['maxEdgeGrowthNative'] for d in data),'wristHighFraction':float(np.mean(np.max(h,axis=1)>.33)),'data':data}
  print(role,k,clip['wristHeightRangeM'],clip['wristHighFraction'],clip['worstEdgeGrowthNative']);clips.append(clip)
 rows.append({'role':role,'sha':hashlib.sha256((base/f).read_bytes()).hexdigest(),'bones':m.n,'pelvisBone':m.bones[pelvis]['name'],'handBones':[m.bones[i]['name'] for i in hand],'clips':clips})
Path('current-native-motion-audit.json').write_text(json.dumps({'status':'native-decode-baseline-not-visual-gait-proof','actors':rows},indent=2)+'\n')
