"""Exact native decoded integer+half-frame anatomical intersection checks.
Cross-part welded seam handling permits contiguous garment UV split, not penetration.
"""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'../hive-r15'));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
P=Path(__file__).resolve().parent;files=[('registrar-V56',P/'../hive-r15/clerk-native/worker-weighted.mdl'),('registrar-R16',P/'clerk-native/worker-weighted.mdl'),('Ivo-V56',P/'../hive-r15/hive-shift-v56-r15-registrar-checked-dist/xash/shift/cast/a_e6b7ad1f7547cb421d01.mdl')]
files.append(('Ivo-R16',P/'ivo/clerk-native/worker-weighted.mdl'))
if '--' in sys.argv:
 sel=sys.argv[sys.argv.index('--')+1:];files=[x for x in files if x[0] in sel]
rows=[]
for label,fn in files:
 m=Mdl(fn);parts=[i for i,p in enumerate(m.parts) if '_body' in p['name'] or 'registrar_uniform' in p['name']];B=m.skin(m.bind());base=np.concatenate([B[i]/36 for i in parts]);N=np.cumsum([0]+[len(B[i]) for i in parts]);tri=np.concatenate([m.parts[i]['tri']+N[j] for j,i in enumerate(parts)]);idx=np.concatenate([m.parts[i]['idx'] for i in parts]);w=np.concatenate([m.parts[i]['w'] for i in parts]);names=[b['name'] for b in m.bones];regions={}
 for side in ['L','R']:
  prefix='Bip01 '+side+' '
  regions[side+'glove']={i for i,n in enumerate(names) if n.startswith(prefix) and ('Hand' in n or 'Finger' in n)}
  regions[side+'arm']={i for i,n in enumerate(names) if n.startswith(prefix) and any(k in n for k in ['UpperArm','Forearm'])}
  regions[side+'leg']={i for i,n in enumerate(names) if n.startswith(prefix) and any(k in n for k in ['Thigh','Calf','Foot','Toe'])}
 regions['torso']=set(range(m.n))-set().union(*regions.values());labs=list(regions);weights=np.stack([np.sum(np.isin(idx,list(regions[k]))*w,axis=1)[tri].mean(1) for k in labs]);flags={k:np.argmax(weights,axis=0)==i for i,k in enumerate(labs)};flags['lower']=flags['Lleg']|flags['Rleg']
 # Separate each digit, palm, by dominant original bone weights. Compare
 # different digit surfaces, not adjacent segments of a single finger.
 for side in ['L','R']:
  ids={side+'palm':{i for i,n in enumerate(names) if n=='Bip01 '+side+' Hand'}}
  for d in range(5):ids[side+str(d)]={i for i,n in enumerate(names) if n.startswith('Bip01 '+side+' Finger'+str(d))}
  ll=list(ids);ww=np.stack([np.sum(np.isin(idx,list(ids[k]))*w,axis=1)[tri].mean(1) for k in ll]);dominant=np.argmax(ww,axis=0)
  for k,i in zip(ll,range(len(ll))):flags[k]=(dominant==i)&flags[side+'glove']
 groups={k:tri[v].tolist() for k,v in flags.items()};assert all(groups[k] for k in groups),[k for k in groups if not groups[k]]
 weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()};pairs=[('Lglove','torso'),('Lglove','lower'),('Larm','torso'),('Rglove','torso'),('Rglove','lower'),('Rarm','torso'),('Lleg','Rleg')];dp=[]
 for side in ['L','R']:
  digits=[side+str(i) for i in range(5)];dp.extend((a,b) for i,a in enumerate(digits) for b in digits[i+1:]);dp.extend((side+'palm',b) for b in digits)
 pairs+=dp;data=[]
 for si in [0,1,3,11,12,13]:
  s=m.seqs[si];values=[];toe=[];wrist=[];times=np.arange(0,s['frames']-1+.001,.5).tolist()
  for t in times:
   g=m.globals(m.values(s,t));skin=m.skin(g);v=[Vector(a) for a in np.concatenate([skin[i]/36 for i in parts])];trees={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in groups};c=[sum(not weld[a][i].intersection(weld[b][j]) for i,j in trees[a].overlap(trees[b])) for a,b in pairs];values.append(c);toe.append([(g[names.index('Bip01 '+side+' Toe0'),:3,3]/36).tolist() for side in ['L','R']]);wrist.append([(g[names.index('Bip01 '+side+' Hand'),:3,3]/36).tolist() for side in ['L','R']])
  a=np.array(values);r=dict(seq=si,name=s['name'],times=times,bodyMax=a[:,:7].max(0).tolist(),digitMax=a[:,7:].max(0).tolist(),digitsTotalMax=a[:,7:].sum(1).max().item(),digitsTotal=a[:,7:].sum().item(),allFrames=values,toes=toe,wrists=wrist);data.append(r);print(label,s['name'],r['bodyMax'],'digits',r['digitsTotalMax'],r['digitsTotal'],flush=True)
 row=dict(label=label,sha=hashlib.sha256(fn.read_bytes()).hexdigest(),pairs=pairs,sequences=data);rows.append(row);(P/('native-hands-and-worker-'+label+'.proof.json')).write_text(json.dumps(rows,indent=2))
