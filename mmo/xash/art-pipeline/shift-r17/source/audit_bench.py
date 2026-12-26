"""Read-only exact native seated geometry against existing BSP bench top
bounds x[-220,-198], y[-295,-212], z20 at slot5 node origin[-187.2,-255.6,0]
and actual bench yaw -90. Compare old model and authored candidate."""
from pathlib import Path
import sys,json,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'../hive-r15'));from audit_native_skin import Mdl
p=Path(__file__).resolve().parent;files=[('old',p/'../hive-r16/hive-shift-v57-r16-registration-traffic-checked-dist/xash/shift/cast/a_7c8e7a5cda05c7bf7b18.mdl'),('candidate',p/'clerk-native/worker-weighted.mdl')];R=[]
for label,fn in files:
 m=Mdl(fn);names=[b['name'] for b in m.bones];rows=[]
 for seq in [0,14,15,16]:
  ss=m.seqs[seq];samples=[]
  for f in np.arange(0,ss['frames']-1+.001,.5):
   g=m.globals(m.values(ss,float(f)));v=m.skin(g);body=[];feet=[];hips=[]
   for part,pts in zip(m.parts,v):
    pts=np.c_[pts[:,1]-187.2,-pts[:,0]-255.6,pts[:,2]];k=np.isin(part['idx'],[i for i,n in enumerate(names) if 'pelvis' in n.lower() or 'spine05' in n.lower() or 'thigh' in n.lower() or 'upperleg' in n.lower()]);w=(k*part['w']).sum(1);h=pts[w>.55];hips.extend(h.tolist());feet.extend(pts.tolist());q=(pts[:,0]>=-220)&(pts[:,0]<=-198)&(pts[:,1]>=-295)&(pts[:,1]<=-212);body.extend(pts[q].tolist())
   h=np.array(hips);b=np.array(body);feet=np.array(feet);q=(h[:,0]>=-220)&(h[:,0]<=-198)&(h[:,1]>=-295)&(h[:,1]<=-212);hs=h[q];samples.append(dict(frame=float(f),bodyTopFootprintPoints=len(b),hipInSeatFootprint=len(hs),hipSeatMinZ=float(hs[:,2].min()) if len(hs) else None,hipSeatMaxZ=float(hs[:,2].max()) if len(hs) else None,bodySeatMinZ=float(b[:,2].min()) if len(b) else None,minBodyZ=float(feet[:,2].min()),hipsBounds=[h.min(0).tolist(),h.max(0).tolist()]))
  row=dict(seq=seq,name=ss['name'],duration=(ss['frames']-1)/ss['fps'],samples=samples);rows.append(row);print(label,ss['name'],samples[0],samples[-1],flush=True)
 R.append(dict(label=label,sequences=rows))
(p/'bench-native-raw.proof.json').write_text(json.dumps(R,indent=2))
