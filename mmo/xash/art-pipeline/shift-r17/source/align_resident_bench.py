"""Align genuine captured enter/idle/exit to existing physical native seat.
Role-specific measured pelvis translation and rigid leg IK, source trajectory
retained except endpoint correction and bounded bench-contact correction.
Native support plane x[-220,-198] y[-295,-212] z20; no map/hull mutation."""
import sys,json,hashlib,copy
from pathlib import Path
sys.path.insert(0,str(Path('../hive-r15').resolve()));src=Path('../hive-r15/retarget_registrar.py').read_text();exec(src[:src.index('report=json.loads')])
report=json.loads((D/'clean-report.json').read_text());clips={c['source']:c for c in report['clips']};orig={};nn=[J0['nodes'][i]['name'] for i in joints];feetIds={side:{i for i,n in enumerate(nn) if n.startswith('Bip01 '+side+' ') and any(k in n for k in ['Foot','Toe','Calf'])} for side in ['L','R']};hipIds={i for i,n in enumerate(nn) if 'Pelvis' in n or 'Thigh' in n};footFlags={k:np.concatenate([np.sum(np.isin(ji,list(ids))*w,axis=1)>.6 for _,w,ji in pr]) for k,ids in feetIds.items()};hipFlag=np.concatenate([np.sum(np.isin(ji,list(hipIds))*w,axis=1)>.6 for _,w,ji in pr]);allFeet=footFlags['L']|footFlags['R']
# True triangle plane intersection on the physical seat, not vertex-only proxy.
triangles=[];offset=0
for m0 in J0['meshes']:
 for prim in m0['primitives']:
  count=J0['accessors'][prim['attributes']['POSITION']]['count'];tris=read(J0,B0,prim['indices']).astype(int).reshape(-1,3);triangles.extend((tris+offset).tolist());offset+=count
triangles=np.array(triangles);seatBox=np.array([[-220,-295,0],[-198,-212,20]],float);triangleFoot={side:footFlags[side][triangles].sum(1)>=2 for side in ['L','R']};triangleBody=~(triangleFoot['L']|triangleFoot['R'])
def clipXY(poly,axis,bound,sign):
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  ia=(a[axis]-bound)*sign>=0;ib=(b[axis]-bound)*sign>=0
  if ia:out.append(a)
  if ia!=ib:out.append(a+(b-a)*((bound-a[axis])/(b[axis]-a[axis])))
 return np.array(out)
def continuousContact(w):
 q=w[triangles];mn=q.min(1);mx=q.max(1);ids=np.flatnonzero(np.all(mn[:,:2]<=seatBox[1,:2],axis=1)&np.all(mx[:,:2]>=seatBox[0,:2],axis=1)&(mn[:,2]<20.7));bodyLow=1000.;footX={'L':1000.,'R':1000.};count=0
 for i in ids:
  pp=q[i]
  for axis in [0,1]:
   for sign,bound in [(1,seatBox[0,axis]),(-1,seatBox[1,axis])]:
    if len(pp):pp=clipXY(pp,axis,bound,sign)
  if not len(pp):continue
  low=float(pp[:,2].min());count+=int(low<20)
  if triangleBody[i]:bodyLow=min(bodyLow,low)
  else:
   for side in ['L','R']:
    if triangleFoot[side][i] and low<20.08:footX[side]=min(footX[side],float(pp[:,0].min()))
 return bodyLow,footX,count

# The standing source heel overlaps bench side by 0.734 native units at the
# exact bench station. 30mm forward offset (1.08u) clears the edge and is
# applied consistently to all non-seated role clips, not the actor lane/node.
standShift=.030
def loadclip(c):
 j,b=load(D/'clean'/c['file']);N=c['frames'][1]-c['frames'][0]+1;L=np.tile(T,(N,1,1));R=np.tile(Q,(N,1,1));a=j['animations'][0];channels=[]
 for ch in a['channels']:
  s=a['samplers'][ch['sampler']];i=name[j['nodes'][ch['target']['node']]['name']];k=ch['target']['path'];t=read(j,b,s['input']);v=read(j,b,s['output']);assert len(v)==N
  if k=='translation':L[:,i]=v
  elif k=='rotation':R[:,i]=v
  channels.append((i,k,t,s.get('interpolation','LINEAR')))
 return L,R,channels
def saveclip(c,L,R,channels):
 j=copy.deepcopy(J0);b=bytearray(B0);a=dict(name='Resident_SeatFit_'+c['source'],channels=[],samplers=[]);j['animations']=[a]
 for i,k,t,interp in channels:
  v=np.asarray(L[:,i] if k=='translation' else R[:,i],dtype='<f4');
  if k=='rotation':
   for q in range(1,len(v)):
    if v[q-1]@v[q]<0:v[q]*=-1
  si=len(a['samplers']);a['samplers'].append(dict(input=append(j,b,t),output=append(j,b,v),interpolation=interp));a['channels'].append(dict(sampler=si,target=dict(node=i,path=k)))
 p=D/'clean'/c['file'];export(j,b,p);c['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
def world(g):
 v=np.concatenate(skin(g));return np.c_[v[:,2]*36-187.2,v[:,0]*36-255.6,v[:,1]*36]
def footprint(w):return (w[:,0]>=-220)&(w[:,0]<=-198)&(w[:,1]>=-295)&(w[:,1]<=-212)
def footpos(g):return {s:g[name['Bip01 '+s+' Foot']][:3,3].copy() for s in ['L','R']}
def solve(l,r,targets,correct=True,margin=.30):
 reach=0.;lift=0.;feetShift={s:0. for s in targets};targets={s:x.copy() for s,x in targets.items()}
 for k in range(6):
  for side in ['L','R']:reach=max(reach,fix_chain(l,r,side,'leg',targets[side],.02))
  g=gp(pa,order,l,r);w=world(g);fp=footprint(w);changed=False;bodyLow,footX,triangleCount=continuousContact(w)
  for side in ['L','R']:
   bad=fp&footFlags[side]&(w[:,2]<20.04)
   if bad.any() or footX[side]<999:
    low=min(float(w[bad,0].min()) if bad.any() else 1000.,footX[side]);d=max(0,(-197.55-low)/36);targets[side][2]+=d;feetShift[side]+=d;changed=True
  bad=fp&~allFeet&(w[:,2]<20.04)
  if bad.any() or bodyLow<20.08:
   low=min(float(w[bad,2].min()) if bad.any() else 1000.,bodyLow);d=(20+margin-low)/36;l[pelvis,1]+=d;lift+=d;changed=True
  if not changed:break
 g=gp(pa,order,l,r);w=world(g);fp=footprint(w);h=w[fp&hipFlag];bodyLow,footX,triangleCount=continuousContact(w);return dict(continuousSurfaceMinZ=bodyLow if bodyLow<999 else None,continuousTriangleCount=triangleCount,reachM=float(reach),pelvisExtraLiftM=float(lift),footForwardM=feetShift,belowSeat=int(np.sum(fp&(w[:,2]<20.0))),seatMin=float(w[fp,2].min()) if fp.any() else None,hipSeatMin=float(h[:,2].min()) if len(h) else None,hipContact=int(np.sum((h[:,2]>=19.4)&(h[:,2]<=21.0))) if len(h) else 0,bodyMinZ=float(w[:,2].min()))
# Source clip arrays exact prior to correction.
for c in report['clips']:orig[c['source']]=loadclip(c)
# Apply small measured standing heel front correction to all general clips.
for c in report['clips']:
 if c['source'] in ['Sitting_Idle_Loop','Sitting_Enter','Sitting_Exit']:continue
 L,R,ch=orig[c['source']];L[:,pelvis,2]+=standShift;saveclip(c,L,R,ch)
standL,standR,_=orig['Idle_Loop'];stand=(standL[0].copy(),standR[0].copy());standG=gp(pa,order,*stand);standFeet=footpos(standG);stW=world(standG);assert not np.any(footprint(stW)&(stW[:,2]<19.4))
# Constant captured idle loop: fit actual pelvis toward bench top, exact source ankle targets.
L,R,ch=orig['Sitting_Idle_Loop'];sitRows=[]
for i in range(len(L)):
 g=gp(pa,order,L[i],R[i]);f=footpos(g);L[i,pelvis,1]+=.181;L[i,pelvis,2]-=.040;sitRows.append(solve(L[i],R[i],f,margin=.15))
sit=(L[0].copy(),R[0].copy());sitFeet=footpos(gp(pa,order,*sit));saveclip(clips['Sitting_Idle_Loop'],L,R,ch)
# Align authored transition endpoints exactly to fitted actual seated and
# corrected actual stand pose. Smooth endpoint delta preserves source path
# through middle; rigid bilateral IK follows captured ankle trajectory plus
# endpoint translation delta, never changing limb lengths.
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
transition=[]
for kind,begin,end,beginFeet,endFeet in [('Sitting_Enter',stand,sit,standFeet,sitFeet),('Sitting_Exit',sit,stand,sitFeet,standFeet)]:
 L,R,ch=orig[kind];N=len(L);rawL=L.copy();rawR=R.copy();srcFeet=[footpos(gp(pa,order,rawL[i],rawR[i])) for i in range(N)];row=[]
 d0=begin[0][pelvis]-rawL[0,pelvis];d1=end[0][pelvis]-rawL[-1,pelvis]
 for i in range(N):
  u=i/(N-1);h=smooth(u);L[i,pelvis]=rawL[i,pelvis]+d0*(1-h)+d1*h;wa=1-smooth(u/.27);wb=1-smooth((1-u)/.27)
  for j in range(len(Q)):
   q=Rotation.from_quat(rawR[i,j]);dA=Rotation.from_quat(begin[1][j])*Rotation.from_quat(rawR[0,j]).inv();dB=Rotation.from_quat(end[1][j])*Rotation.from_quat(rawR[-1,j]).inv();rotA=Slerp([0,1],Rotation.from_quat([[0,0,0,1],dA.as_quat()]))([wa])[0];rotB=Slerp([0,1],Rotation.from_quat([[0,0,0,1],dB.as_quat()]))([wb])[0];R[i,j]=(rotB*rotA*q).as_quat()
  target={s:srcFeet[i][s]+(beginFeet[s]-srcFeet[0][s])*(1-h)+(endFeet[s]-srcFeet[-1][s])*h for s in ['L','R']}
  if i==0:L[i],R[i]=begin[0].copy(),begin[1].copy()
  elif i==N-1:L[i],R[i]=end[0].copy(),end[1].copy()
  row.append(solve(L[i],R[i],target))
  if i==0:L[i],R[i]=begin[0].copy(),begin[1].copy()
  elif i==N-1:L[i],R[i]=end[0].copy(),end[1].copy()
 assert np.max(abs(L[0]-begin[0]))<1e-8 and np.max(abs(L[-1]-end[0]))<1e-8
 saveclip(clips[kind],L,R,ch);transition.append(dict(clip=kind,sourceRows=N,seatCorrectionRows=row,endpointPoseExact=True,maxPelvisDeltaM=float(np.linalg.norm(L[:,pelvis]-rawL[:,pelvis],axis=1).max())))
(D/'clean-report.json').write_text(json.dumps(report,indent=2));proof=dict(status='source-motion-seat-fit-diagnostic',nativeBench=[[-220,-295,20],[-198,-212,20]],standSourceForwardM=standShift,sitPelvisUpM=.181,sitPelvisBackM=.04,sitRows=sitRows,transitions=transition);(D/'seat-fit.proof.json').write_text(json.dumps(proof,indent=2));print('sit',sitRows[0]);print([(x['clip'],max(a['belowSeat'] for a in x['seatCorrectionRows']),max(a['pelvisExtraLiftM'] for a in x['seatCorrectionRows']),max(a['reachM'] for a in x['seatCorrectionRows'])) for x in transition])
