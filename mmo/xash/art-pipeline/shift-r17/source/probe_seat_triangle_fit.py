"""Fit actual source sitting idle against exact existing BSP bench support.
Rigid IK keeps ankles from the licensed pose; search bounded pelvis correction.
No native map patch or invented pose trajectory."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path('../hive-r15').resolve()))
src=Path('../hive-r15/retarget_registrar.py').read_text();exec(src[:src.index('report=json.loads')])
baseReport=json.loads(Path('calibrated-base/clean-report.json').read_text());rr=next(x for x in baseReport['clips'] if x['source']=='Sitting_Idle_Loop');sj,sb=load(Path('calibrated-base/clean')/rr['file']);sn,sp,so,ST,SQ=rig(sj);a=sj['animations'][0];L=T.copy();R=Q.copy()
for c in a['channels']:
 sm=a['samplers'][c['sampler']];n=sj['nodes'][c['target']['node']]['name'];i=name[n];k=c['target']['path'];v=read(sj,sb,sm['output'])[0]
 if k=='rotation':R[i]=v
 elif k=='translation':L[i]=v
G=gp(pa,order,L,R);feet={s:G[name['Bip01 '+s+' Foot']][:3,3].copy() for s in ['L','R']}
hips=[]
for m0 in J0['meshes']:
 for prim in m0['primitives']:
  at=prim['attributes'];w=read(J0,B0,at['WEIGHTS_0']);ji=read(J0,B0,at['JOINTS_0']).astype(int);nn=[J0['nodes'][i]['name'] for i in joints];ids=[i for i,n in enumerate(nn) if 'Pelvis' in n or 'Thigh' in n];hips.extend((np.sum(np.isin(ji,ids)*w,axis=1)>.6).tolist())
hips=np.array(hips);rows=[];tris=[];offset=0
for m0 in J0['meshes']:
 for prim in m0['primitives']:
  cnt=J0['accessors'][prim['attributes']['POSITION']]['count'];tt=read(J0,B0,prim['indices']).astype(int).reshape(-1,3);tris.extend((tt+offset).tolist());offset+=cnt
tris=np.array(tris);box=np.array([[-220,-295,0],[-198,-212,20]],float)
def clip(poly,axis,bound,sign):
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  ina=(a[axis]-bound)*sign>=0;inb=(b[axis]-bound)*sign>=0
  if ina:out.append(a)
  if ina!=inb:out.append(a+(b-a)*((bound-a[axis])/(b[axis]-a[axis])))
 return np.array(out)
def depth(w):
 q=w[tris];mn=q.min(1);mx=q.max(1);count=0;dep=0.
 for tri in q[np.all(mn<=box[1],axis=1)&np.all(mx>=box[0],axis=1)]:
  poly=tri
  for axis in range(3):
   for sign,bound in [(1,box[0,axis]),(-1,box[1,axis])]:
    if len(poly):poly=clip(poly,axis,bound,sign)
  if len(poly):count+=1;dep=max(dep,20-float(poly[:,2].min()))
 return count,dep
# Fitting changes only actual root and target ankle based on real bench.
for dz in np.arange(.02,-.151,-.02):
 for dy in np.arange(.11,.201,.01):
  for footBack in [0,.025,.050,.075,.100,.125]:
   l=L.copy();r=R.copy();l[pelvis,1]+=dy;l[pelvis,2]+=dz;reach=0
   for side in ['L','R']:
    f=feet[side].copy();f[2]-=footBack;reach=max(reach,fix_chain(l,r,side,'leg',f,.02))
   g=gp(pa,order,l,r);v=np.concatenate(skin(g));world=np.c_[v[:,2]*36-187.2,v[:,0]*36-255.6,v[:,1]*36];fp=(world[:,0]>=-220)&(world[:,0]<=-198)&(world[:,1]>=-295)&(world[:,1]<=-212);h=world[fp&hips];
   if not len(h):continue
   count,dep=depth(world);hmin=float(h[:,2].min());floor=float(world[:,2].min());contact=int(np.sum((h[:,2]>=20)&(h[:,2]<=21.0)));cost=dep*25+count*.16+abs(hmin-20.15)*7+max(0,-floor-.3)*10+reach*300+max(0,7-contact)*.15+footBack*10+abs(dz)*2
   rows.append(dict(dz=float(dz),dy=float(dy),footBack=footBack,intersectionCount=count,depthUnits=dep,hipMin=hmin,hipPoints=len(h),contact=contact,feetMin=floor,reachM=reach,cost=cost))
rows.sort(key=lambda x:x['cost']);Path('seat-triangle-fit-candidates.json').write_text(json.dumps(rows,indent=2));print(rows[:12])
