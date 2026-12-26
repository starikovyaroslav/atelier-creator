"""Compare exact V66 and idle-only V1+ native decoded skin, no game renderer."""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(sys.argv[sys.argv.index('--')+1]);out=Path(sys.argv[sys.argv.index('--')+2]);role=sys.argv[-1];sys.path.insert(0,str(r.parent/'hive-r15'));from audit_native_skin import Mdl
D=r.parent/'hive-r25/hive-shift-v66-r25-ivo-relaxed-idle-checked-dist/xash/shift/cast';pin={'clerk':('a_8802dd3c9df9934582a4.mdl','8802dd3c9df9934582a4a33219e18f7f41f3fa56f17bd8171e27efde977ff3b1'),'resident':('a_8ae9938b46a272ef6170.mdl','8ae9938b46a272ef617076fb7fe2620c9c6742ade5f6c324ce6a3ebdb7197d57')};fn,expected=pin[role];A=Mdl(D/fn);B=Mdl(out/'worker-weighted.mdl');assert hashlib.sha256(A.b).hexdigest()==expected;assert A.seqs==B.seqs and len(A.parts)==len(B.parts) and np.array_equal(A.bind(),B.bind());assert all(np.array_equal(a['pos'],b['pos']) and np.array_equal(a['w'],b['w']) and np.array_equal(a['idx'],b['idx']) and np.array_equal(a['tri'],b['tri']) and np.array_equal(a['uv'],b['uv']) for a,b in zip(A.parts,B.parts))
names=[x['name'] for x in A.bones];body=A.parts[1];handids={i for i,n in enumerate(names) if 'Hand' in n or 'Finger' in n}
changedVertices=np.sum(np.isin(body['idx'],list(handids))*body['w'],axis=1)>0
regions={}
for side in ['L','R']:
 prefix='Bip01 '+side+' ';regions[side+'hand']={i for i,n in enumerate(names) if n.startswith(prefix) and ('Hand' in n or 'Finger' in n)};regions[side+'arm']={i for i,n in enumerate(names) if n.startswith(prefix) and any(k in n for k in ['UpperArm','Forearm'])};regions[side+'leg']={i for i,n in enumerate(names) if n.startswith(prefix) and any(k in n for k in ['Thigh','Calf','Foot','Toe'])}
regions['torso']=set(range(A.n))-set().union(*regions.values());labs=list(regions);w=np.stack([np.sum(np.isin(body['idx'],list(regions[k]))*body['w'],axis=1)[body['tri']].mean(1) for k in labs]);flags={k:np.argmax(w,axis=0)==i for i,k in enumerate(labs)};flags['lower']=flags['Lleg']|flags['Rleg']
# Within each hand classify actual finger skin versus palm by weight dominance.
for side in ['L','R']:
 ids=[];labels=[]
 for d in range(5):
  labels.append(side+str(d));ids.append({i for i,n in enumerate(names) if n.startswith('Bip01 '+side+' Finger'+str(d))})
 labels.append(side+'palm');ids.append({names.index('Bip01 '+side+' Hand')})
 w=np.stack([np.sum(np.isin(body['idx'],list(g))*body['w'],axis=1)[body['tri']].mean(1) for g in ids]);flags.update({k:(np.argmax(w,axis=0)==i)&flags[side+'hand'] for i,k in enumerate(labels)})
groups={k:body['tri'][v].tolist() for k,v in flags.items()};assert all(groups[k] for k in groups)
base=A.skin(A.bind())[1]/36;weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
pairs=[('Lhand','torso'),('Lhand','lower'),('Lhand','Larm'),('Rhand','torso'),('Rhand','lower'),('Rhand','Rarm'),('Lhand','Rhand'),('Lhand','Rarm'),('Rhand','Larm')]
for s in ['L','R']:
 pairs.extend((s+str(i),s+str(j)) for i in range(5) for j in range(i+1,5));pairs.extend((s+str(i),s+'palm') for i in range(5))
other=[i for i in range(len(A.parts)) if i!=1];labels=[a+'/'+b for a,b in pairs]+[side+'hand/'+A.parts[i]['name'].split('/')[-1] for i in other for side in ['L','R']]
tr=[p['tri'].tolist() for p in A.parts];tree=lambda v,t:BVHTree.FromPolygons([Vector(a) for a in v/36],t,all_triangles=True,epsilon=1e-5)
def contacts(v):
 trees={k:tree(v[1],t) for k,t in groups.items()};o=[set((i,j) for i,j in trees[a].overlap(trees[b]) if not weld[a][i].intersection(weld[b][j])) for a,b in pairs]
 for i in other:
  t=tree(v[i],tr[i]);o += [set(trees[k].overlap(t)) for k in ['Lhand','Rhand']]
 return o
def angle(a,b):return math.degrees(math.acos(np.clip(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)),-1,1)))
def anatomy(g,s):
 hand=names.index('Bip01 '+s+' Hand');fore=names.index('Bip01 '+s+' Forearm');mcp=[names.index('Bip01 '+s+' Finger'+str(d)) for d in range(1,5)];palm=np.mean(g[mcp,:3,3],axis=0)-g[hand,:3,3];f=g[hand,:3,3]-g[fore,:3,3]
 return angle(palm,f),[angle(g[names.index('Bip01 '+s+' Finger'+str(d)+'1'),:3,3]-g[names.index('Bip01 '+s+' Finger'+str(d)),:3,3],g[names.index('Bip01 '+s+' Finger'+str(d)+'2'),:3,3]-g[names.index('Bip01 '+s+' Finger'+str(d)+'1'),:3,3]) for d in range(1,5)]
rows=[];seq=A.seqs[0];maxBodyDelta=0
for f in sorted(set(np.arange(0,seq['frames']-1+.001,.25).tolist()+[(seq['frames']-1)*x for x in [.466383,.564599,.6609195776755884,.6774]])):
 ga=A.globals(A.values(seq,f));gb=B.globals(B.values(seq,f));av=A.skin(ga);bv=B.skin(gb);assert all(np.array_equal(av[i],bv[i]) for i in other);assert np.array_equal(av[1][~changedVertices],bv[1][~changedVertices]);ca,cb=contacts(av),contacts(bv);added=[len(y-x) for x,y in zip(ca,cb)];removed=[len(x-y) for x,y in zip(ca,cb)];delta=[len(y)-len(x) for x,y in zip(ca,cb)]
 rows.append(dict(frame=f,old=[len(x) for x in ca],new=[len(x) for x in cb],added=added,removed=removed,delta=delta,anatomyOld={s:anatomy(ga,s) for s in ['L','R']},anatomyNew={s:anatomy(gb,s) for s in ['L','R']}))
 if len(rows)%40==0:print('frames',len(rows),flush=True)
mx=lambda k:np.asarray([x[k] for x in rows]).max(0).tolist()
summary=[dict(pair=k,oldMax=o,newMax=n,addedMax=a,deltaMax=d) for k,o,n,a,d in zip(labels,mx('old'),mx('new'),mx('added'),mx('delta'))]
result=dict(role=role,status='completed exact native idle contact comparison',sourceSHA=hashlib.sha256(A.b).hexdigest(),candidateSHA=hashlib.sha256(B.b).hexdigest(),frames=len(rows),allNonHandVerticesExact=True,handInfluencedVertices=int(changedVertices.sum()),summary=summary,rows=rows)
(out/'idle-native-contact.proof.json').write_text(json.dumps(result,indent=2)+'\n');print('contact changes',[(x['pair'],x['oldMax'],x['newMax'],x['addedMax'],x['deltaMax']) for x in summary if x['oldMax'] or x['newMax']],flush=True)
