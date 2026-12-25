import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent));from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,fn=map(Path,sys.argv[sys.argv.index('--')+1:]);m=Mdl(fn);assert len(m.parts) in (1,4);offset=0;tri0=[]
for part in m.parts:
 tri0.append(part['tri']+offset);offset+=len(part['pos'])
p={'tri':np.vstack(tri0),'idx':np.vstack([part['idx'] for part in m.parts]),'w':np.vstack([part['w'] for part in m.parts]),'skins':sum([part['skins'] for part in m.parts],[])};base=np.vstack(m.skin(m.bind()))/36;tri=p['tri'];skin=np.array(p['skins'])
assert np.sum(skin==6)==896
regions={}
for side in ('L','R'):
 regions[side+'hand']={i for i,b in enumerate(m.bones) if b['name'].endswith('.'+side) and ('wrist' in b['name'] or 'finger' in b['name'])}
 regions[side+'arm']={i for i,b in enumerate(m.bones) if b['name'].endswith('.'+side) and ('upperarm' in b['name'] or 'lowerarm' in b['name'])}
 regions[side+'leg']={i for i,b in enumerate(m.bones) if b['name'].endswith('.'+side) and any(k in b['name'] for k in ('upperleg','lowerleg','foot','toe'))}
regions['tailDistal']={i for i,b in enumerate(m.bones) if b['name'] in ['tail_%02d'%j for j in range(3,8)]}
regions['head']={i for i,b in enumerate(m.bones) if b['name']=='head'}
def tw(name):return np.sum(np.isin(p['idx'],list(regions[name]))*p['w'],axis=1)[tri].mean(1)
flags={k:(tw(k)>.5)&np.isin(skin,[0,3,4,5]) for k in ['Lhand','Rhand','Larm','Rarm','Lleg','Rleg']}
# Torso excludes arm sleeves and hand surfaces; includes original rigid
# merchant kit belt pieces. Lower may include waistband, source tail root
# attachment is expected there but the moving distal tail must stay outside.
flags['bodyCore']=np.isin(skin,[0,3,7,8,9])&~(flags['Lhand']|flags['Rhand']|flags['Larm']|flags['Rarm'])&(tw('head')<.5)
flags['lower']=np.isin(skin,[4,5])
flags['tailDistal']=(skin==6)&(tw('tailDistal')>.5)
flags['tailProximal']=(skin==6)&~flags['tailDistal']
flags['head']=(skin==0)&(tw('head')>.7)
flags['earUpper']=flags['head']&(base[tri].mean(1)[:,2]>1.59)
flags['hair']=skin==2
groups={k:tri[v].tolist() for k,v in flags.items()}
assert all(groups.values()),{k:len(v) for k,v in groups.items()}
pairs=[('Lhand','bodyCore'),('Rhand','bodyCore'),('Lhand','lower'),('Rhand','lower'),('Lleg','Rleg'),('Larm','bodyCore'),('Rarm','bodyCore'),('tailDistal','bodyCore'),('tailDistal','lower'),('tailDistal','Lhand'),('tailDistal','Rhand'),('tailProximal','bodyCore'),('tailProximal','lower'),('earUpper','hair'),('head','bodyCore')]
weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
def actual(g):
 v=[Vector(a) for a in np.vstack(m.skin(g))/36];trees={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in groups}
 return [set((i,j) for i,j in trees[a].overlap(trees[b]) if not weld[a][i].intersection(weld[b][j])) for a,b in pairs]
bind=actual(m.bind());rr=[];print('bind',list(map(len,bind)),'triangles',{k:len(v) for k,v in groups.items()},flush=True)
for si in [0,1,3,11,12,13]:
 s=m.seqs[si];values=[];new=[];ts=np.arange(0,s['frames']-1+.001,.5).tolist()
 for t in ts:
  sets=actual(m.globals(m.values(s,t)));values.append(list(map(len,sets)));new.append([len(a-b) for a,b in zip(sets,bind)])
 v=np.array(values);n=np.array(new);row=dict(name=s['name'],max=v.max(0).tolist(),min=v.min(0).tolist(),maxNewTrianglePairs=n.max(0).tolist(),times=ts,allFrames=values,allNewFrames=new);rr.append(row);print(s['name'],row['max'],row['maxNewTrianglePairs'],flush=True)
 out.write_text(json.dumps(dict(file=fn.name,pairs=pairs,bindCounts=list(map(len,bind)),trianglesByRegion={k:len(v) for k,v in groups.items()},sequences=rr,scope='Original root-tail attachment, ear/hair and garment contact differentiated from distal-tail or limbs contacts. Native integer+half-frame active clips. Not game visual acceptance.'),indent=2))
