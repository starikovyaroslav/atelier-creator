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

s=m.seqs[13];counts=[score(m.globals(m.values(s,k*.5))) for k in range(2*(s['frames']-1)+1)];t=np.argmax(counts)*.5;g=m.globals(m.values(s,t));v=np.asarray(m.skin(g)[1])/36.;v0=[Vector(a) for a in v];ta=BVHTree.FromPolygons(v0,groups['L'],all_triangles=True,epsilon=1e-5);tb=BVHTree.FromPolygons(v0,groups['R'],all_triangles=True,epsilon=1e-5)
for i,j in ta.overlap(tb):
 if weld['L'][i].intersection(weld['R'][j]):continue
 print('frame',t,'L',v[groups['L'][i]].mean(0).round(3),'R',v[groups['R'][j]].mean(0).round(3),'Lbind',base[groups['L'][i]].mean(0).round(3),'Rbind',base[groups['R'][j]].mean(0).round(3),flush=True)
