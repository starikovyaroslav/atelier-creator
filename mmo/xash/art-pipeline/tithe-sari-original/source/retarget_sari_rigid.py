"""Transfer actual clean Rocketbox-baked CC0 UAL / CMU rotations to distinct original MIT clerk.
World-rest delta alignment, exact target bind offsets, captured time rebasing, rigid IK for
actual source walking/turning toe paths, geometry-specific clearance parameters.
Never use scaled poses or generate a locomotion clip from scratch.
"""
import sys,json,hashlib,copy,struct
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from audit_native_skin import mat
P=Path('.');B=P.resolve().parent/'mara-native';D=P/'sari-native';(D/'clean').mkdir(exist_ok=True)
def load(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
def read(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];ct={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]);assert v.get('byteStride',ct*dt.itemsize)==ct*dt.itemsize
 return np.frombuffer(b,dt,count=a['count']*ct,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,ct).astype(float)
def append(j,b,x):
 x=np.asarray(x,dtype='<f4');n,d=x.shape
 while len(b)%4:b.append(0)
 v=len(j['bufferViews']);blob=x.tobytes();j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(blob)));b.extend(blob)
 a=len(j['accessors']);j['accessors'].append(dict(bufferView=v,componentType=5126,count=n,type={1:'SCALAR',3:'VEC3',4:'VEC4'}[d],min=x.min(0).tolist(),max=x.max(0).tolist()));return a
def export(j,b,out):
 while len(b)%4:b.append(0)
 j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*((-len(t))%4)
 out.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(t)+len(b),len(t),0x4e4f534a)+t+struct.pack('<II',len(b),0x004e4942)+b)
def rig(j):
 nodes=j['nodes'];name={n['name']:i for i,n in enumerate(nodes)};pa={child:i for i,n in enumerate(nodes) for child in n.get('children',[])};order=[]
 def visit(i):order.append(i);[visit(c) for c in nodes[i].get('children',[])]
 for i in j['scenes'][j.get('scene',0)]['nodes']:visit(i)
 assert len(order)==len(nodes)
 T=np.array([n.get('translation',[0,0,0]) for n in nodes]);Q=np.array([n.get('rotation',[0,0,0,1]) for n in nodes]);scale=np.array([n.get('scale',[1,1,1]) for n in nodes]);assert np.max(abs(scale-1))<.0001
 return name,pa,order,T,Q
def gp(pa,order,T,Q):
 g={}
 for i in order:
  M=mat(Q[i],T[i]);g[i]=g[pa[i]]@M if i in pa else M
 return g
def unit(v):
 n=np.linalg.norm(v);assert n>1e-8;return v/n
def rot_diff(a,b):
 u,v=unit(a),unit(b);c=np.clip(u@v,-1,1);a=np.cross(u,v);n=np.linalg.norm(a)
 if n<1e-8:
  if c>0:return np.eye(3)
  a=np.cross(u,np.eye(3)[np.argmin(abs(u))]);return Rotation.from_rotvec(unit(a)*np.pi).as_matrix()
 return Rotation.from_rotvec(a/n*np.arctan2(n,c)).as_matrix()
J0,B0=load(P/'sari-rig-rest-smooth/sari-reference.glb');name,pa,order,T,Q=rig(J0);tg=gp(pa,order,T,Q);joints=J0['skins'][0]['joints'];assert len(joints)==61
mapping={'spine05':'Bip01 Pelvis','spine03':'Bip01 Spine','spine02':'Bip01 Spine1','spine01':'Bip01 Spine2','neck01':'Bip01 Neck','head':'Bip01 Head'}
for side in ('L','R'):
 for target,source in [('clavicle','Clavicle'),('upperarm01','UpperArm'),('lowerarm01','Forearm'),('wrist','Hand'),('upperleg01','Thigh'),('lowerleg01','Calf'),('foot','Foot'),('toe1-1','Toe0')]:mapping[target+'.'+side]='Bip01 '+side+' '+source
 for i in range(1,6):
  for k in range(1,4):mapping[f'finger{i}-{k}.{side}']='Bip01 '+side+' Finger'+str(i-1)+('' if k==1 else str(k-1))
targetMap={name[t]:s for t,s in mapping.items()}
assert len(targetMap)==52
for t,s in mapping.items():name[s]=name[t]
pelvis=name['Bip01 Pelvis']; root=name['root']
fit=json.loads((P/'sari-tail-rigid-source-fit.pending.json').read_text());tailNames=[f'tail_{i:02}' for i in range(fit['boneCount'])]
tailPoses={}
for pose,tr in fit['motionSamples'].items():
 tailPoses[pose]=[Slerp([a['phase'] for a in tr],Rotation.from_rotvec([a['localRotationVectors'][i] for a in tr])) for i in range(len(tailNames))]

# For exact genuine toe path projection, use measured target bone lengths.
# Full target skinned sole calculated from actual weighted surface, no box estimate.
ib=read(J0,B0,J0['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);pr=[]
for m in J0['meshes']:
 for p in m['primitives']:
  a=p['attributes'];pos=read(J0,B0,a['POSITION']);weights=read(J0,B0,a['WEIGHTS_0']);ji=read(J0,B0,a['JOINTS_0']).astype(int);pr.append((np.c_[pos,np.ones(len(pos))],weights,ji))
def skin(g):
 wm=np.array([g[i] for i in joints])@ib
 return [np.einsum('ijk,ik->ij',(wm[ji]*w[:,:,None,None]).sum(axis=1),v)[:,:3] for v,w,ji in pr]
def fix_chain(l,q,side,kind,want,pole_offset=0,preserveEnd=True):
 g=gp(pa,order,l,q);ns=['UpperArm','Forearm','Hand'] if kind=='arm' else ['Thigh','Calf','Foot'];ids=[name['Bip01 '+side+' '+n] for n in ns];A,K,E=[g[i][:3,3] for i in ids];M0,M1,M2=[g[i][:3,:3].copy() for i in ids]
 lateral=g[name['Bip01 L '+ns[0]]][:3,3]-g[name['Bip01 R '+ns[0]]][:3,3];lateral[1]=0;lateral=unit(lateral)*(1 if side=='L' else -1)
 l1=np.linalg.norm(T[ids[1]]);l2=np.linalg.norm(T[ids[2]]);axis=unit(want-A);distance=np.linalg.norm(want-A);d=np.clip(distance,abs(l1-l2)+1e-5,l1+l2-1e-5);E1=A+axis*d;along=(l1*l1-l2*l2+d*d)/(2*d);height=np.sqrt(max(0,l1*l1-along*along));pole=K-A+lateral*pole_offset;pole-=axis*(pole@axis)
 if np.linalg.norm(pole)<1e-8:return abs(distance-d)
 K1=A+axis*along+unit(pole)*height;R0=rot_diff(K-A,K1-A)@M0;R1=rot_diff(E-K,E1-K1)@M1;R2=M2 if preserveEnd else R1@M1.T@M2
 for i,Rw,parentR in zip(ids,[R0,R1,R2],[g[pa[ids[0]]][:3,:3],R0,R1]):q[i]=Rotation.from_matrix(parentR.T@Rw).as_quat()
 gg=gp(pa,order,l,q);assert np.linalg.norm(gg[ids[1]][:3,3]-K1)<1e-5;assert np.linalg.norm(gg[ids[2]][:3,3]-E1)<1e-5
 return abs(distance-d)
report=json.loads((B/'clean-report.json').read_text());report['bindPelvisBone']='spine05';report['scope']='Original Sari MakeHuman proportions and ear/tail; rigid source motion, tail source waveform phase-loop closure; no native acceptance'; originalwalk=json.loads((B/'cmu-planted-proof.json').read_text());originalturn=json.loads((B/'turn-ground-proof.json').read_text());cfg=json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else {};rows=[]
for clip in report['clips']:
 path=B/'clean'/clip['file'];sj,sb=load(path);sourceHash=hashlib.sha256(path.read_bytes()).hexdigest();assert sourceHash==clip['sha256'];sn,sp,so,ST,SQ=rig(sj);sg=gp(sp,so,ST,SQ)
 assert all(s in sn for s in mapping.values())
 N=clip['frames'][1]-clip['frames'][0]+1;ts=np.arange(N)/clip['fps'];SL=np.tile(ST,(N,1,1));SR=np.tile(SQ,(N,1,1));a=sj['animations'][0];maxscale=0.;maxt=0.;times=[];spv=sn['Bip01 Pelvis']
 for ch in a['channels']:
  s=a['samplers'][ch['sampler']];i=ch['target']['node'];k=ch['target']['path'];t=read(sj,sb,s['input'])[:,0];v=read(sj,sb,s['output']);assert len(t)==len(v)
  times.append([float(t[0]),float(t[-1])]);assert abs((t[-1]-t[0])-ts[-1])<1e-5,(clip['source'],t[0],t[-1],ts[-1]);tt=np.clip(ts+t[0],t[0],t[-1])
  if k=='scale':maxscale=max(maxscale,float(abs(v-1).max()));assert abs(v-1).max()<.0001;continue
  if k=='translation':
   if i!=spv:maxt=max(maxt,float(np.linalg.norm(v-ST[i],axis=1).max()));assert np.linalg.norm(v-ST[i],axis=1).max()<1e-5
   else:SL[:,i]=np.stack([np.interp(tt,t,v[:,c]) for c in range(3)],axis=1)
  elif k=='rotation':SR[:,i]=np.tile(v[0],(N,1)) if len(v)==1 else (v[np.clip(np.searchsorted(t,tt,side='right')-1,0,len(t)-1)] if s.get('interpolation')=='STEP' else Slerp(t,Rotation.from_quat(v))(tt).as_quat())
  else:raise ValueError(k)
 # Captured gait pace scaled only to actual measured target lower-limb length.
 ratio=sum(np.linalg.norm(T[name['Bip01 L '+v]]) for v in ['Calf','Foot'])/sum(np.linalg.norm(ST[sn['Bip01 L '+v]]) for v in ['Calf','Foot'])
 L=np.tile(T,(N,1,1)); R=np.tile(Q,(N,1,1));maxreach=0.;maxwrist=0.;maxlen=0.;sourceTargetToe=[];sole=[];c=cfg.get(clip['source'],{});actual=clip['source'] in ['Walk_Loop','CMU_Turn_90']
 for f in range(N):
  sG=gp(sp,so,SL[f],SR[f]);targetG={}
  for i in order:
   nm=J0['nodes'][i]['name'];p=pa.get(i)
   if i in targetMap:
    si=sn[targetMap[i]];wanted=sG[si][:3,:3]@sg[si][:3,:3].T@tg[i][:3,:3];R[f,i]=Rotation.from_matrix(targetG[p][:3,:3].T@wanted).as_quat()
   if nm in tailNames:
    mode='walk' if clip['source']=='Walk_Loop' else 'run' if clip['source']=='Jog_Fwd_Loop' else 'kneel' if clip['source']=='Fixing_Kneeling' else 'jump' if clip['source'].startswith('Jump_') else 'idle'
    loop=clip['source'].endswith('_Loop') and clip['source']!='Jump_Loop'
    phase=2*np.pi*f/(N-1) if loop else (ts[f]*{'idle':1.75,'walk':3.2,'run':5.2,'kneel':1.75,'jump':1.75}[mode])%(2*np.pi)
    rr=tailPoses[mode][tailNames.index(nm)](phase).as_matrix()
    R[f,i]=Rotation.from_matrix(tg[p][:3,:3].T@rr@tg[i][:3,:3]).as_quat()
   if i==pelvis:L[f,i]=T[i]+tg[p][:3,:3].T@((sG[spv][:3,3]-sg[spv][:3,3])*ratio+np.array([0,c.get('pelvisLowerM',0)*-1,0]))
   M=mat(R[f,i],L[f,i]);targetG[i]=targetG[p]@M if p is not None else M
  if 'neckDamp' in c:
   # This source-specific MakeHuman neck/face uses shorter cervical geometry;
   # preserve natural gaze by attenuating opposing local neck/head flex only.
   # The recorded torso heading, feet, tail and all local lengths stay exact.
   for nm in ('neck01','head'):
    i=name[nm];R[f,i]=Slerp([0.,1.],Rotation.from_quat([Q[i],R[f,i]]))(c['neckDamp']).as_quat()
  toeDesired={}
  if actual:
   # Source toe trajectories in meters; preserve exact path up to anatomical length scale and offset.
   # Target toe horizontal follows captured path, y grounded to corresponding original toe baseline.
   for side in ['L','R']:
    n='Bip01 '+side+' Toe0';toe=name[n];sToe=sn[n];foot=name['Bip01 '+side+' Foot'];g=gp(pa,order,L[f],R[f]);want=tg[toe][:3,3]+ratio*(sG[sToe][:3,3]-sg[sToe][:3,3]);toeDesired[side]=want.copy();end=want-(g[toe][:3,3]-g[foot][:3,3]);maxreach=max(maxreach,fix_chain(L[f],R[f],side,'leg',end,c.get('legPole',0)))
  if actual and c.get('legClearance',0):
   for side in ['L','R']:
    g=gp(pa,order,L[f],R[f]);foot=name['Bip01 '+side+' Foot'];lateral=g[name['Bip01 L Thigh']][:3,3]-g[name['Bip01 R Thigh']][:3,3];lateral[1]=0;lateral=unit(lateral)*(1 if side=='L' else -1)
    if clip['source']=='Walk_Loop':lateral=np.array([np.sign(lateral[0]),0,0.])
    delta=lateral*c['legClearance'];end=g[foot][:3,3]+delta;toeDesired[side]+=delta;maxreach=max(maxreach,fix_chain(L[f],R[f],side,'leg',end,c['legClearancePole']))
  # Small exact native-probed thigh axial corrections preserve joint points.
  if c.get('thighAxialLeftDeg',0):
   for side,deg in [('L',c['thighAxialLeftDeg']),('R',-c['thighAxialLeftDeg'])]:
    g=gp(pa,order,L[f],R[f]);th=name['Bip01 '+side+' Thigh'];ca=name['Bip01 '+side+' Calf'];axis=unit(g[ca][:3,3]-g[th][:3,3]);rr=Rotation.from_rotvec(axis*np.deg2rad(deg)).as_matrix();new=rr@g[th][:3,:3]
    R[f,th]=Rotation.from_matrix(g[pa[th]][:3,:3].T@new).as_quat();R[f,ca]=Rotation.from_matrix(new.T@g[ca][:3,:3]).as_quat()
    after=gp(pa,order,L[f],R[f]);assert np.linalg.norm(after[ca][:3,3]-g[ca][:3,3])<1e-8
    for tip in ['Foot','Toe0']:
     ii=name['Bip01 '+side+' '+tip];assert np.linalg.norm(after[ii][:3,3]-g[ii][:3,3])<1e-8
  # The entire head/face and rigid helmet shell rotate together around the
  # original head joint; no independent helmet translation or scaling.
  if c.get('headPitchDeg',0):
   g=gp(pa,order,L[f],R[f]);head=name['Bip01 Head'];axis=g[name['Bip01 L UpperArm']][:3,3]-g[name['Bip01 R UpperArm']][:3,3];axis[1]=0;axis=unit(axis);rr=Rotation.from_rotvec(axis*np.deg2rad(c['headPitchDeg'])).as_matrix();R[f,head]=Rotation.from_matrix(g[pa[head]][:3,:3].T@rr@g[head][:3,:3]).as_quat();after=gp(pa,order,L[f],R[f]);assert np.linalg.norm(after[head][:3,3]-g[head][:3,3])<1e-8
  for side,key in [('L','left'),('R','right')]:
   c0=c.get(key,{});g=gp(pa,order,L[f],R[f]);hand=name['Bip01 '+side+' Hand'];fore=name['Bip01 '+side+' Forearm'];finger=name['Bip01 '+side+' Finger2'];params=c0.get('frameFactors',[1.]*N);factor=params[f]
   lateral=g[name['Bip01 L UpperArm']][:3,3]-g[name['Bip01 R UpperArm']][:3,3];lateral[1]=0;lateral=unit(lateral);forward=np.array([-lateral[2],0,lateral[0]]);lateral*=1 if side=='L' else -1
   off=c0.get('offset',0)*factor;fw=c0.get('forward',0)*factor
   if off or fw:
    end=g[hand][:3,3]+lateral*off+forward*fw;maxreach=max(maxreach,fix_chain(L[f],R[f],side,'arm',end,c0.get('pole',0)*factor,False));g=gp(pa,order,L[f],R[f])
   align=c0.get('wristAlignment',.75 if actual else 0)
   if align:
    A=g[hand][:3,3];u=unit(g[finger][:3,3]-A);v=unit(A-g[fore][:3,3]);axis=np.cross(u,v);n=np.linalg.norm(axis)
    if n>1e-8:
     angle=min(np.arctan2(n,np.clip(u@v,-1,1))*align,np.deg2rad(70));rr=Rotation.from_rotvec(axis/n*angle).as_matrix();R[f,hand]=Rotation.from_matrix(g[pa[hand]][:3,:3].T@rr@g[hand][:3,:3]).as_quat();maxwrist=max(maxwrist,float(np.rad2deg(angle)))
  g=gp(pa,order,L[f],R[f]);sole.append(min(float(x[:,1].min()) for x in skin(g)))
  for i in joints:
   if i==pelvis:continue
   maxlen=max(maxlen,abs(np.linalg.norm(g[i][:3,3]-g[pa[i]][:3,3])-np.linalg.norm(T[i])))
  sourceTargetToe.append(toeDesired)
 # Actual body sole recalibration: shift whole pose by median measured sole, retain motion.
 # General authored UAL clips are not grounded here; exact transfer only.
 shift=float(np.median(sole)) if actual or clip['source'] in ['Idle_Loop','Idle_Talking_Loop','Interact'] else 0.
 L[:,pelvis]-=tg[pa[pelvis]][:3,:3].T@np.array([0,shift,0])
 poseRows=[];toeErr=0.;sole2=[]
 for f in range(N):
  g=gp(pa,order,L[f],R[f]);tos={side:g[name['Bip01 '+side+' Toe0']][:3,3].tolist() for side in ['L','R']};poseRows.append(dict(frame=f,hip=g[pelvis][:3,3].tolist(),toes=tos));sole2.append(min(float(x[:,1].min()) for x in skin(g)))
  if actual:
   for side in ['L','R']:
    target=sourceTargetToe[f][side].copy();target[1]-=shift;toeErr=max(toeErr,float(np.linalg.norm(np.array(tos[side])-target)))
 assert maxlen<1e-6
 j=copy.deepcopy(J0);b=bytearray(B0)
 for n in j['nodes']:n.pop('scale',None)
 a=dict(name='Sari_Original_Rigid_'+clip['source'],channels=[],samplers=[]);j['animations']=[a];ti=append(j,b,ts.reshape(-1,1))
 def channel(i,k,x):
  if k=='rotation':
   x=x.copy()
   for f in range(1,len(x)):
    if x[f-1]@x[f]<0:x[f]*=-1
  si=len(a['samplers']);a['samplers'].append(dict(input=ti,output=append(j,b,x),interpolation='LINEAR'));a['channels'].append(dict(sampler=si,target=dict(node=i,path=k)))
 for i in joints:
  if i==root:
   # Pinned Studio importer applies an extra native yaw pi to MakeHuman root animation.
   # Counterrotate only exported root channel, leaving source rig/skin bind unchanged.
   rootFix=Rotation.from_rotvec([0,np.pi,0]);channel(i,'rotation',(rootFix*Rotation.from_quat(R[:,i])).as_quat())
  else:channel(i,'rotation',R[:,i]);
  if i==pelvis:channel(i,'translation',L[:,i])
 out=D/'clean'/('anim-sari-'+clip['source']+'.glb');export(j,b,out);row=dict(clip=clip['source'],sourceSHA256=sourceHash,frames=N,sourceMaxScaleDeviation=maxscale,sourceNonPelvisTranslationMaxM=maxt,correctedMaxBindSegmentDifferenceM=maxlen,sourceAbsoluteTimeRangeS=[min(x[0] for x in times),max(x[1] for x in times)],rebasedTimeRangeS=[0,float(ts[-1])],sourceFrameRange=clip['frames'],anatomicalLengthRatio=ratio,measuredSoleMedianShiftM=shift,soleRangeM=[min(sole2),max(sole2)],maxReachClampM=maxreach,maxToeTargetDifferenceM=toeErr,maxWristCorrectionDeg=maxwrist,poseRows=poseRows,sha256=hashlib.sha256(out.read_bytes()).hexdigest());rows.append(row);clip.update(file=out.name,sha256=row['sha256']);print({k:v for k,v in row.items() if k!='poseRows'},flush=True)
(D/'clean-report.json').write_text(json.dumps(report,indent=2));(D/'source-rigid-proof.json').write_text(json.dumps(rows,indent=2))
