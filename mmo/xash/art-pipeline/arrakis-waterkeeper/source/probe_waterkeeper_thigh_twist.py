import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
m=Mdl(Path('waterkeeper-native/worker-weighted.mdl'));bi={b['name']:i for i,b in enumerate(m.bones)};part=m.parts[1];base=m.skin(m.bind())[1]/36;tri=part['tri']
regions={s:{i for i,b in enumerate(m.bones) if b['name'].startswith('Bip01 '+s+' ') and any(k in b['name'] for k in ['Thigh','Calf','Foot','Toe'])} for s in ['L','R']}
tw=lambda side:(np.isin(part['idx'],list(regions[side]))*part['w']).sum(1)[tri].mean(1)
flags={s:tw(s)>.5 for s in ['L','R']};groups={s:tri[flags[s]].tolist() for s in ['L','R']};weld={s:[{tuple(round(v,5) for v in base[i]) for i in t} for t in groups[s]] for s in ['L','R']}
def score(g):
 v=[Vector(a) for a in m.skin(g)[1]/36];ta=BVHTree.FromPolygons(v,groups['L'],all_triangles=True,epsilon=1e-5);tb=BVHTree.FromPolygons(v,groups['R'],all_triangles=True,epsilon=1e-5)
 return sum(not weld['L'][i].intersection(weld['R'][j]) for i,j in ta.overlap(tb))
def twist(g,side,deg):
 t=bi['Bip01 '+side+' Thigh'];c=bi['Bip01 '+side+' Calf'];axis=g[c,:3,3]-g[t,:3,3];axis/=np.linalg.norm(axis);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);a=math.radians(deg);rot=np.eye(3)+K*math.sin(a)+K@K*(1-math.cos(a));gg=g.copy();gg[t,:3,:3]=rot@g[t,:3,:3];return gg
rows=[]
for k in [1,13]:
 s=m.seqs[k];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)]
 for a in [0,-3,3,-5,5,-8,8,-12,12]:
  vals=[score(twist(twist(g,'L',a),'R',-a)) for g in gs]
  row=dict(sequence=s['name'],left=a,right=-a,max=max(vals),sum=sum(vals));rows.append(row);print(row,flush=True)
Path('waterkeeper-native/thigh-probe.json').write_text(json.dumps(rows,indent=2))
