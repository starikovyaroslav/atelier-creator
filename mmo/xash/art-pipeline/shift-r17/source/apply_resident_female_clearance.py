"""Apply native-measured role-specific limb clearance to original female source
motions. Use target exact rest geometry and rigid IK, not scaled poses.
"""
from pathlib import Path
import sys;sys.path.insert(0,str(Path('../hive-r15').resolve()))
src=Path('../hive-r15/retarget_registrar.py').read_text();exec(src[:src.index('report=json.loads')])
for which in ['walk','turn']:
 q=json.loads((D/('female-'+which+'-proof.json')).read_text());source=D/'clean'/q['file'];assert hashlib.sha256(source.read_bytes()).hexdigest()==q['sha256'];sj,sb=load(source);sn,sp,so,ST,SQ=rig(sj);N=q['frames'][1]-q['frames'][0]+1;ts=np.arange(N)/q['fps'];L=np.tile(T,(N,1,1));R=np.tile(Q,(N,1,1));a=sj['animations'][0];c=json.loads(Path(sys.argv[1]).read_text())[q['source']];maxscale=0.;maxt=0.
 # Same target original rest, animation file carries only target joints and exact pelvis translation.
 for ch in a['channels']:
  samp=a['samplers'][ch['sampler']];nm=sj['nodes'][ch['target']['node']]['name'];k=ch['target']['path'];t=read(sj,sb,samp['input'])[:,0];v=read(sj,sb,samp['output']);assert len(t)==len(v)
  if nm not in name:continue
  i=name[nm];tt=np.clip(ts+t[0],t[0],t[-1]);
  if k=='scale':maxscale=max(maxscale,float(abs(v-1).max()));assert abs(v-1).max()<.0001;continue
  if k=='translation':
   if i!=pelvis:maxt=max(maxt,float(np.linalg.norm(v-T[i],axis=1).max()));assert np.linalg.norm(v-T[i],axis=1).max()<.00015,(nm,maxt)
   else:L[:,i]=np.stack([np.interp(tt,t,v[:,z]) for z in range(3)],axis=1)
  elif k=='rotation':R[:,i]=np.tile(v[0],(N,1)) if len(v)==1 else Slerp(t,Rotation.from_quat(v))(tt).as_quat()
  else:raise ValueError(k)
 before=[];after=[];soles=[];reach=0.;maxlen=0.
 for f in range(N):
  g=gp(pa,order,L[f],R[f]);before.append({side:g[name['Bip01 '+side+' Toe0']][:3,3].tolist() for side in ['L','R']})
  if c.get('legClearance',0):
   for side in ['L','R']:
    g=gp(pa,order,L[f],R[f]);foot=name['Bip01 '+side+' Foot'];lateral=g[name['Bip01 L Thigh']][:3,3]-g[name['Bip01 R Thigh']][:3,3];lateral[1]=0;lateral=unit(lateral)*(1 if side=='L' else -1)
    if which=='walk':lateral=np.array([np.sign(lateral[0]),0,0.])
    end=g[foot][:3,3]+lateral*c['legClearance'];reach=max(reach,fix_chain(L[f],R[f],side,'leg',end,c['legClearancePole']))
  if 'thighTwist' in c or 'thighTwistFrames' in c:
   for side in ['L','R']:
    deg=c.get('thighTwistFrames',{}).get(side,[c.get('thighTwist',{}).get(side,0)]*N)[f];g=gp(pa,order,L[f],R[f]);th=name['Bip01 '+side+' Thigh'];ca=name['Bip01 '+side+' Calf'];axis=unit(g[ca][:3,3]-g[th][:3,3]);new=Rotation.from_rotvec(axis*np.deg2rad(deg)).as_matrix()@g[th][:3,:3];R[f,th]=Rotation.from_matrix(g[pa[th]][:3,:3].T@new).as_quat();R[f,ca]=Rotation.from_matrix(new.T@g[ca][:3,:3]).as_quat()
  for side,key in [('L','left'),('R','right')]:
   pars=c[key];g=gp(pa,order,L[f],R[f]);hand=name['Bip01 '+side+' Hand'];lateral=g[name['Bip01 L UpperArm']][:3,3]-g[name['Bip01 R UpperArm']][:3,3];lateral[1]=0;lateral=unit(lateral);forward=np.array([-lateral[2],0,lateral[0]]);lateral*=1 if side=='L' else -1
   factor=pars.get('frameFactors',[1.]*N)[f];off=pars.get('offset',0)*factor;fw=pars.get('forward',0)*factor
   if off or fw:reach=max(reach,fix_chain(L[f],R[f],side,'arm',g[hand][:3,3]+lateral*off+forward*fw,pars.get('pole',0)*factor,False))
  g=gp(pa,order,L[f],R[f]);soles.append(min(float(x[:,1].min()) for x in skin(g)));after.append({side:g[name['Bip01 '+side+' Toe0']][:3,3].tolist() for side in ['L','R']})
  for i in joints:
   if i!=pelvis:maxlen=max(maxlen,abs(np.linalg.norm(g[i][:3,3]-g[pa[i]][:3,3])-np.linalg.norm(T[i])))
 assert maxlen<1e-6
 shift=float(np.median(soles));L[:,pelvis,1]-=shift
 j=copy.deepcopy(J0);b=bytearray(B0)
 for n in j['nodes']:n.pop('scale',None)
 a=dict(name='Guide_Natural_'+q['source'],channels=[],samplers=[]);j['animations']=[a];ti=append(j,b,ts.reshape(-1,1))
 def channel(i,k,x):
  if k=='rotation':
   x=x.copy()
   for f in range(1,len(x)):
    if x[f-1]@x[f]<0:x[f]*=-1
  si=len(a['samplers']);a['samplers'].append(dict(input=ti,output=append(j,b,x),interpolation='LINEAR'));a['channels'].append(dict(sampler=si,target=dict(node=i,path=k)))
 for i in joints:
  channel(i,'rotation',R[:,i]);
  if i==pelvis:channel(i,'translation',L[:,i]);
 out=D/'clean'/('anim-guide-calibrated-'+q['source']+'.glb');export(j,b,out);row=dict(source=q['source'],inputSHA256=q['sha256'],sourceFBX=q['sourceFBXSHA256'],file=out.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),frames=q['frames'],fps=q['fps'],duration=q['duration'],maxSourceNonpelvisLocalTranslationM=maxt,maxScaleDeviation=maxscale,maxRestSegmentDifferenceM=maxlen,measuredSoleMedianShiftM=shift,soleRangeM=[min(soles)-shift,max(soles)-shift],maxReachClampM=reach,originalToe=before,calibratedToe=after,clearance=c)
 (D/('female-'+which+'-calibrated-proof.json')).write_text(json.dumps(row,indent=2));print({k:v for k,v in row.items() if k not in ['originalToe','calibratedToe','clearance']},flush=True)
