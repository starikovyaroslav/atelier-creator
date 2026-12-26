"""All 17 native clip integer+half frames: exact ABI, source matrices, retained skin and contact.
New contacts measured against exact licensed actor. Existing shared welded seams excluded.
"""
import sys,json,hashlib,time
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();V=sys.argv[-1];sys.path.insert(0,str(R.parent/'hive-r15'));from audit_native_skin import Mdl
A=Mdl(R.parent/'hive-r16/ivo/clerk-native/worker-weighted.mdl');B=Mdl(R/V/'worker-weighted.mdl');assert len(A.bones)==len(B.bones)==80 and len(A.seqs)==len(B.seqs)==17 and len(A.parts)==4 and len(B.parts)==5
assert np.array_equal(A.bind(),B.bind());assert all(a['name']==b['name'] and a['parent']==b['parent'] and np.array_equal(a['pose'],b['pose']) and np.array_equal(a['scale'],b['scale']) and np.array_equal(a['value'],b['value']) for a,b in zip(A.bones,B.bones))
for i,(a,b) in enumerate(zip(A.parts,B.parts)):
 assert a['name']==b['name'] and np.array_equal(a['tri'],b['tri']) and np.array_equal(a['idx'],b['idx']) and np.array_equal(a['w'],b['w']) and np.array_equal(a['uv'],b['uv'])
 if i in [0,2]:assert np.array_equal(a['pos'],b['pos'])
names=[b['name'] for b in A.bones];body=A.parts[1];changed=np.where(np.any(body['pos']!=B.parts[1]['pos'],axis=1))[0];assert len(changed)>20;assert np.all(body['pos'][changed,2]/36>1.05)
armids={i for i,n in enumerate(names) if any(x in n for x in ('UpperArm','Forearm','Hand','Finger'))};legids={i for i,n in enumerate(names) if any(x in n for x in ('Thigh','Calf','Foot','Toe'))};handids={i for i,n in enumerate(names) if any(x in n for x in ('Hand','Finger'))};assert not np.any(np.sum(np.isin(body['idx'][changed],list(handids|legids))*body['w'][changed],axis=1)>.01)
regions={}
for side in ['L','R']:
 prefix='Bip01 '+side+' ';regions[side+'hand']={i for i,n in enumerate(names) if n.startswith(prefix) and ('Hand' in n or 'Finger' in n)};regions[side+'arm']={i for i,n in enumerate(names) if n.startswith(prefix) and any(k in n for k in ['UpperArm','Forearm'])};regions[side+'leg']={i for i,n in enumerate(names) if n.startswith(prefix) and any(k in n for k in ['Thigh','Calf','Foot','Toe'])}
regions['torso']=set(range(A.n))-set().union(*regions.values());labs=list(regions);weights=np.stack([np.sum(np.isin(body['idx'],list(regions[k]))*body['w'],axis=1)[body['tri']].mean(1) for k in labs]);flags={k:np.argmax(weights,axis=0)==i for i,k in enumerate(labs)};flags['lower']=flags['Lleg']|flags['Rleg']
groups={k:body['tri'][v].tolist() for k,v in flags.items()};assert all(groups[k] for k in groups)
base=A.skin(A.bind())[1]/36;weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
pairs=[('Lhand','torso'),('Lhand','lower'),('Larm','torso'),('Rhand','torso'),('Rhand','lower'),('Rarm','torso'),('Lleg','Rleg')];labels=[a+'/'+b for a,b in pairs]+['head/body','cap/head','tools/body','new cap fittings/head','new cap fittings/body','new cap fittings/tools']
tr=[p['tri'].tolist() for p in A.parts];tree=lambda v,t:BVHTree.FromPolygons([Vector(a) for a in v/36],t,all_triangles=True,epsilon=1e-5)
def contacts(verts):
 trees={k:tree(verts[1],t) for k,t in groups.items()};out=[set((i,j) for i,j in trees[a].overlap(trees[b]) if not weld[a][i].intersection(weld[b][j])) for a,b in pairs];head=tree(verts[2],tr[2]);cap=tree(verts[3],tr[3]);tools=tree(verts[0],tr[0]);bodytree=tree(verts[1],tr[1]);out += [set(head.overlap(bodytree)),set(cap.overlap(head)),set(tools.overlap(bodytree))];
 if len(verts)==5:
  fit=tree(verts[4],B.parts[4]['tri'].tolist());out.extend([set(fit.overlap(head)),set(fit.overlap(bodytree)),set(fit.overlap(tools))])
 else:out.extend([set(),set(),set()])
 return out
rows=[];globalFrames=0
for si,(a,b) in enumerate(zip(A.seqs,B.seqs)):
 assert all(a[k]==b[k] for k in ('name','frames','fps','flags','blends','group','motiontype','motionbone'));allframes=[];maxdisp=0
 for t in ((a['frames']-1)*f for f in [.466383,.564599,.6609195776755884,.6774]):
  ga=A.globals(A.values(a,t));gb=B.globals(B.values(b,t));assert np.array_equal(ga,gb),(si,t)
  av=A.skin(ga);bv=B.skin(gb);assert np.array_equal(av[0],bv[0]) and np.array_equal(av[2],bv[2]);assert np.array_equal(np.delete(av[1],changed,axis=0),np.delete(bv[1],changed,axis=0))
  ca=contacts(av);cb=contacts(bv);added=[len(y-x) for x,y in zip(ca,cb)];removed=[len(x-y) for x,y in zip(ca,cb)];delta=[len(y)-len(x) for x,y in zip(ca,cb)];allframes.append(dict(frame=t,old=[len(x) for x in ca],new=[len(x) for x in cb],added=added,removed=removed,delta=delta));maxdisp=max(maxdisp,float(np.max(np.linalg.norm(av[1]-bv[1],axis=1))/36));globalFrames+=1
 row=dict(name=a['name'],samples=len(allframes),oldMax=np.array([f['old'] for f in allframes]).max(0).tolist(),newMax=np.array([f['new'] for f in allframes]).max(0).tolist(),addedMax=np.array([f['added'] for f in allframes]).max(0).tolist(),deltaMax=np.array([f['delta'] for f in allframes]).max(0).tolist(),maxClothDisplacementM=maxdisp,frames=allframes);rows.append(row);print(row['name'],row['samples'],'added',row['addedMax'],'delta',row['deltaMax'],flush=True)
 (R/('native-contact-'+V+'-fractional.proof.json')).write_text(json.dumps(dict(status='complete decoded comparison' if si==16 else 'running',source=hashlib.sha256(A.b).hexdigest(),candidate=hashlib.sha256(B.b).hexdigest(),pairs=labels,frames=globalFrames,exactNativeMotionWeightsRigAndABI=True,exactFaceHandsFeetAndNonClothGeometry=True,changedClothNativeVertices=len(changed),rows=rows),indent=2))
