"""Clerk specific body region BVH, exact weighted native decoded skin at integer+half poses."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,fn=map(Path,sys.argv[sys.argv.index('--')+1:]);m=Mdl(fn);bi=next(i for i,p in enumerate(m.parts) if 'm016_body' in p['name']) if any('m016_body' in p['name'] for p in m.parts) else 1;base=m.skin(m.bind())[bi]/36;part=m.parts[bi];tri=part['tri'];center=base[tri].mean(1);x,y,z=center.T
# Weight-derived hand triangles rather than male-specific arbitrary x cutoff alone.
# Assign each surface triangle to one anatomical region according to aggregated weights.
# This rejects actual self-intersection without comparing the same hand/sleeve surface to itself.
regions={}
for side in ['L','R']:
 prefix='Bip01 '+side+' '
 regions[side+'glove']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and ('Hand' in b['name'] or 'Finger' in b['name'])}
 regions[side+'arm']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and any(k in b['name'] for k in ['UpperArm','Forearm'])}
 regions[side+'leg']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and any(k in b['name'] for k in ['Thigh','Calf','Foot','Toe'])}
regions['torso']={i for i,b in enumerate(m.bones) if i not in set().union(*regions.values())}
labels=list(regions);weights=np.stack([np.sum(np.isin(part['idx'],list(regions[k]))*part['w'],axis=1)[tri].mean(1) for k in labels]);assert np.allclose(weights.sum(0),1)
classed=np.argmax(weights,axis=0);flags={k:classed==i for i,k in enumerate(labels)};flags['lower']=flags['Lleg']|flags['Rleg']
assert all(v.sum()>0 for v in flags.values()),{k:int(v.sum()) for k,v in flags.items()};groups={k:tri[v].tolist() for k,v in flags.items()};weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
rr=[]
for si in [0,1,3,11,12,13]:
 s=m.seqs[si];values=[];times=np.arange(0,s['frames']-1+.001,.5).tolist()
 for t in times:
  skin=m.skin(m.globals(m.values(s,t)))[bi]/36.;v=[Vector(a) for a in skin];trees={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in groups};pairs=[('Lglove','torso'),('Lglove','lower'),('Larm','torso'),('Rglove','torso'),('Rglove','lower'),('Rarm','torso'),('Lleg','Rleg')];c=[sum(not weld[a][i].intersection(weld[b][j]) for i,j in trees[a].overlap(trees[b])) for a,b in pairs];values.append(c)
 vals=np.array(values);row=dict(name=s['name'],pairs=pairs,max=vals.max(0).tolist(),sum=vals.sum(0).tolist(),times=times,allFrames=values);rr.append(row);print(s['name'],row['max'],row['sum'],flush=True)
 out.write_text(json.dumps(dict(file=fn.name,bodyPart=bi,trianglesByRegion={k:int(v.sum()) for k,v in flags.items()},sequences=rr),indent=2))
