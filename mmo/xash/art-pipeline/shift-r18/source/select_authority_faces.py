"""Select only actual V58 inward-facing primary axis material surfaces, with
conservative sampled source visibility. Geometry/UV and lightmap unchanged."""
import json,numpy as np,struct,hashlib
from pathlib import Path
R=Path('hive-r18');D=json.load(open(R/'authority-axis-source.json'));P=Path('hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp');B=P.read_bytes();assert hashlib.sha256(B).hexdigest()==D['bspSha256'];l=lambda i:B[(q:=struct.unpack_from('<ii',B,4+i*8))[0]:q[0]+q[1]]
planes=np.array(list(struct.iter_unpack('<4fi',l(1))),float);nodes=np.array([n[:3] for n in struct.iter_unpack('<i2h6h2H',l(5))],np.int32);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(10))),np.int32)[:,0];models=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),models[0][9],np.int32)
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=nodes[n[ix]];pl=planes[cur[:,0]];dot=(pl[:,:3]*q[ix]).sum(1)-pl[:,3];n[ix]=np.where(dot>=0,cur[:,1],cur[:,2])
 return leaf[-n-1]
stations=np.array([(0,-z*36,64.03) for z in [24,19,15,12,9,5,2,-3]]+[(-3.2*36,-7.4*36,64.03),(3.4*36,-8*36,64.03),(-3.2*36,-2*36,64.03)])
# Stated normal eye positions; nearby wall faces can be seen with a voluntary turn.
assert (batch(stations)==-1).all()
candidates=[]
for a in D['faces']:
 mn,mx,c,n=[np.array(a[k]) for k in ['mn','mx','center','normal']];inside=mn[0]>=-246.1 and mx[0]<=246.1 and mn[1]>=-983 and mx[1]<=277
 if not inside:continue
 tex=a['texture'];wall=(abs(abs(c[0])-245)<.2 and n[0]*c[0]<0 and abs(n[0])>.98)
 tag=None
 if wall and tex=='AT_STONE':tag='R18_MASON'
 elif a['kind']=='ceiling' and tex=='AT_STEEL' and mn[2]>=540:tag='R18_VAULT'
 elif a['kind']=='floor' and tex=='AT_GRATE':tag='R18_GRATE'
 elif a['kind']=='floor' and tex=='AT_FLOOR':tag='R18_FLOOR'
 elif tex in ['AT_RIB','AT_IRON','AT_BRASS','AT_STEEL'] and mx[2]>=144 and mn[2]>=100 and a['kind']!='floor':
  # Broad original structural ribs (cast plates, transverse braces) and
  # roof-facing beams; exclude unrelated floor/ration/queue plaques.
  tag={'AT_RIB':'R18_RIB','AT_IRON':'R18_IRON','AT_BRASS':'R18_BRASS','AT_STEEL':'R18_STEEL'}[tex]
 if tag:candidates.append((tag,a))
# Center rays only for tiny details, center+halfway-to-corner for large surfaces.
# Source contents step6u max, conservative ray visibility only; not physics.
matched=[]
for i in range(0,len(candidates),128):
 rows=candidates[i:i+128];rays=[];owners=[]
 for j,(tag,a) in enumerate(rows):
  c=np.array(a['center']);n=np.array(a['normal']);corners=np.array(a['vertices'])
  pts=[c]+([c*.55+corners[k]*.45 for k in [0,len(corners)//2]] if a['areaM2']>.5 else [])
  for p in pts:
   dst=p+n*1.0
   for k,src in enumerate(stations):
    if np.dot(src-dst,n)<.1:continue
    dist=np.linalg.norm(src-dst)
    if dist>1300:continue
    # Uniform 260 samples means >= max length /5u, precise enough to
    # reject the actual old structural blockers rather than invent visibility.
    t=np.linspace(0,1,261);rays.append(src[None,:]+t[:,None]*(dst-src)[None,:]);owners.append((j,k))
 if not rays:continue
 visible=(batch(np.array(rays)).reshape(len(rays),261)==-1).all(1);by={}
 for (j,k),v in zip(owners,visible):
  if v:by.setdefault(j,set()).add(k)
 for j,k in by.items():
  tag,a=rows[j];matched.append(dict(face=a['face'],old=a['texture'],new=tag,uv=a['uv'],normal=a['normal'],mn=a['mn'],mx=a['mx'],center=a['center'],areaM2=a['areaM2'],visibleStations=sorted(k)))
# Extend along source-connected same-material surfaces, preventing isolated
# checkerboard face changes on structural members. Stay inside the exact
# primary axis geometric candidate envelope at all times.
from collections import defaultdict,deque
byedge=defaultdict(list);rowsByFace={a['face']:(tag,a) for tag,a in candidates}
for tag,a in candidates:
 v=[tuple(x) for x in a['vertices']]
 for u,w in zip(v,v[1:]+v[:1]):byedge[(tag,tuple(sorted((u,w))))].append(a['face'])
neighbors=defaultdict(set)
for ids in byedge.values():
 for i in ids:neighbors[i].update(j for j in ids if j!=i)
selected={a['face'] for a in matched};initial=len(selected);queue=deque(selected)
while queue:
 i=queue.popleft()
 for j in neighbors[i]:
  if j not in selected:selected.add(j);queue.append(j)
for i in sorted(selected-{a['face'] for a in matched}):
 tag,a=rowsByFace[i];matched.append(dict(face=a['face'],old=a['texture'],new=tag,uv=a['uv'],normal=a['normal'],mn=a['mn'],mx=a['mx'],center=a['center'],areaM2=a['areaM2'],visibleStations=[],connectedSourceSurface=True))
groups={}
for a in matched:groups.setdefault(a['new'],[]).append(a)
for k,g in groups.items():print(k,len(g),round(sum(a['areaM2'] for a in g),2))
report=dict(status='source-visible-exact-primary-axis-material-selection',baseSHA=D['bspSha256'],stationsNative=stations.tolist(),candidateCount=len(candidates),directVisible=initial,connectedExpansion=len(matched)-initial,selected=len(matched),groups=groups,proofScope='source leaf point rays, sight-only and deliberately conservative; no physical collision changes')
(R/'authority-visible-faces.json').write_text(json.dumps(report,indent=2)+'\n')
