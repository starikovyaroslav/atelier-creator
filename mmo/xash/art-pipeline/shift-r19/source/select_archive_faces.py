"""Source-scoped west records material selection; sight-only audit, no gameplay."""
import json,numpy as np,struct,hashlib
from pathlib import Path
from collections import defaultdict,deque
R=Path(__file__).resolve().parents[1];D=json.load(open(R/'archive-source.json'))
p=R.parent/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp';B=p.read_bytes();assert hashlib.sha256(B).hexdigest()==D['bspSha256']
l=lambda i:B[(q:=struct.unpack_from('<ii',B,4+i*8))[0]:q[0]+q[1]]
planes=np.array(list(struct.iter_unpack('<4fi',l(1))),float);nodes=np.array([n[:3] for n in struct.iter_unpack('<i2h6h2H',l(5))],np.int32);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(10))),np.int32)[:,0];models=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),models[0][9],np.int32)
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=nodes[n[ix]];pl=planes[cur[:,0]];n[ix]=np.where((pl[:,:3]*q[ix]).sum(1)>=pl[:,3],cur[:,1],cur[:,2])
 return leaf[-n-1]
oldreg=json.load(open(R.parent/'hive-r18/authority-visible-faces.json'));r18={r['face'] for rows in oldreg['groups'].values() for r in rows};assert len(r18)==oldreg['selected']
stationsM=[(-10.3,-13,1.78),(-9.5,-9,1.78),(-14.8,-9,1.78),(-14.8,-7,2.53),(-14.8,-5,3.53),(-15,-2.8,4.53),(-15,-1.3,4.78),(-12.7,0,4.78),(-12,1.1,4.78),(-11.9,3.25,4.78),(-9.5,3.2,4.78),(-15,5.2,4.78),(-10.3,-3.8,1.78)]
stations=np.array(stationsM)*36;valid=batch(stations)==-1
print('station clear',list(zip(stationsM,valid.tolist())))
stations=stations[valid];assert len(stations)>=10
material={'AT_STONE':'R19_STONE','AT_FLOOR':'R19_FLOOR','AT_STEEL':'R19_STEEL','AT_IRON':'R19_IRON','AT_RIB':'R19_RIB','AT_BRASS':'R19_BRASS','AT_ARCHIVE':'R19_FOLIO','AT_PAINT':'R19_PAINT','AT_RAIL':'R19_RAIL','AT_MEDIEVAL':'R19_ARCH'}
cands=[]
for a in D['faces']:
 mn,mx,c,n=[np.array(a[k]) for k in ['mn','mx','center','normal']]
 # Entire west public gallery, stop at the exact native -7.19 partition;
 # never retexture central processional R18 or ration region.
 if mn[0]<-648.01 or mx[0]>-258.9 or mn[1]<-864.1 or mx[1]>282.1:continue
 if a['face'] in r18:raise AssertionError('R18 overlap!')
 if a['texture'] not in material:continue
 tag=material[a['texture']]
 # West tall native source members are architecture, not book covers.
 # Distinguish supporting piers from the folio/rack surface.
 if a['texture']=='AT_ARCHIVE' and mn[0]<-620 and (mx[2]-mn[2])>64.8 and a['areaM2']>1.10:tag='R19_RIB'
 cands.append((tag,a))
matches=[]
for i in range(0,len(cands),64):
 rows=cands[i:i+64];rays=[];owners=[]
 for j,(tag,a) in enumerate(rows):
  c=np.array(a['center']);n=np.array(a['normal']);corners=np.array(a['vertices'])
  pts=[c]+([c*.6+corners[0]*.4,c*.6+corners[len(corners)//2]*.4] if a['areaM2']>1. else [])
  for q in pts:
   dst=q+n*1.0
   for k,src in enumerate(stations):
    if np.dot(src-dst,n)<.1 or np.linalg.norm(src-dst)>1050:continue
    t=np.linspace(0,1,141);rays.append(src[None,:]+t[:,None]*(dst-src)[None,:]);owners.append((j,k))
 if not rays:continue
 vis=(batch(np.array(rays)).reshape(-1,141)==-1).all(1);by={}
 for (j,k),yes in zip(owners,vis):
  if yes:by.setdefault(j,set()).add(k)
 for j,ks in by.items():
  tag,a=rows[j];matches.append(dict(face=a['face'],old=a['texture'],new=tag,uv=a['uv'],normal=a['normal'],mn=a['mn'],mx=a['mx'],center=a['center'],areaM2=a['areaM2'],visibleStations=sorted(ks)))
# Connected same material expansion retains whole coherent construction.
byedge=defaultdict(list);bf={a['face']:(tag,a) for tag,a in cands}
for tag,a in cands:
 v=[tuple(x) for x in a['vertices']]
 for p,q in zip(v,v[1:]+v[:1]):byedge[(tag,tuple(sorted((p,q))))].append(a['face'])
neighbor=defaultdict(set)
for ids in byedge.values():
 for i in ids:neighbor[i].update(j for j in ids if i!=j)
sel={a['face'] for a in matches};init=len(sel);queue=deque(sel)
while queue:
 i=queue.popleft()
 for j in neighbor[i]:
  if j not in sel:sel.add(j);queue.append(j)
for i in sorted(sel-{a['face'] for a in matches}):
 tag,a=bf[i];matches.append(dict(face=i,old=a['texture'],new=tag,uv=a['uv'],normal=a['normal'],mn=a['mn'],mx=a['mx'],center=a['center'],areaM2=a['areaM2'],visibleStations=[],connectedSourceSurface=True))
assert not (r18&sel) and len(sel)==len(matches)
groups={}
for a in matches:groups.setdefault(a['new'],[]).append(a)
report=dict(status='exact-V58-west-gallery-visibility-material-scoped',baseSHA=D['bspSha256'],R18FaceIDs=len(r18),R18Overlap=len(r18&sel),stationsNative=stations.tolist(),candidateCount=len(cands),directVisible=init,connectedExpansion=len(sel)-init,selected=len(sel),groups=groups)
(R/'archive-visible-faces.json').write_text(json.dumps(report,indent=2)+'\n')
print('candidates',len(cands),'selected',len(sel),'direct',init,'overlap',len(r18&sel))
for k,g in groups.items():print(k,len(g),round(sum(a['areaM2'] for a in g),2))
