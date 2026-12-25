"""Exact worker active native frames; include independently weighted tool belt."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'clerk-rigid-next'));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,fn=map(Path,sys.argv[sys.argv.index('--')+1:]);m=Mdl(fn)
bi=1;ti=0;assert len(m.parts[bi]['tri'])==3886 and len(m.parts[ti]['tri'])==1604
part=m.parts[bi];bind=m.skin(m.bind());base=bind[bi]/36;tri=part['tri']
regions={}
for side in ['L','R']:
 prefix='Bip01 '+side+' '
 regions[side+'glove']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and ('Hand' in b['name'] or 'Finger' in b['name'])}
 regions[side+'arm']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and any(k in b['name'] for k in ['UpperArm','Forearm'])}
 regions[side+'leg']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and any(k in b['name'] for k in ['Thigh','Calf','Foot','Toe'])}
regions['torso']={i for i,b in enumerate(m.bones) if i not in set().union(*regions.values())}
labels=list(regions);weights=np.stack([np.sum(np.isin(part['idx'],list(regions[k]))*part['w'],axis=1)[tri].mean(1) for k in labels]);assert np.allclose(weights.sum(0),1)
classed=np.argmax(weights,axis=0);flags={k:classed==i for i,k in enumerate(labels)};flags['lower']=flags['Lleg']|flags['Rleg']
groups={k:tri[v].tolist() for k,v in flags.items()};groups['tools']=(m.parts[ti]['tri']+len(base)).tolist();base=np.vstack([base,bind[ti]/36])
weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
pairs=[('Lglove','torso'),('Lglove','lower'),('Lglove','tools'),('Larm','torso'),('Larm','tools'),('Rglove','torso'),('Rglove','lower'),('Rglove','tools'),('Rarm','torso'),('Rarm','tools'),('Lleg','Rleg')]
rr=[]
for si in [0,1,3,11,12,13]:
 s=m.seqs[si];values=[];times=np.arange(0,s['frames']-1+.001,.5).tolist()
 for t in times:
  skin=m.skin(m.globals(m.values(s,t)));v=[Vector(a) for a in np.vstack([skin[bi],skin[ti]])/36];trees={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in groups}
  values.append([sum(not weld[a][i].intersection(weld[b][j]) for i,j in trees[a].overlap(trees[b])) for a,b in pairs])
 vals=np.array(values);row=dict(name=s['name'],pairs=pairs,max=vals.max(0).tolist(),sum=vals.sum(0).tolist(),times=times,allFrames=values);rr.append(row);print(s['name'],row['max'],row['sum'],flush=True)
 out.write_text(json.dumps(dict(file=fn.name,bodyPart=bi,toolsPart=ti,trianglesByRegion={k:len(v) for k,v in groups.items()},sequences=rr),indent=2))
