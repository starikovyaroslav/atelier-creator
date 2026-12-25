"""Rebuild actual recorded retarget from clean pre-clearance GLBs.
Unit joint scales, exact bind local offsets (except sourced pelvis),
rigid two-bone anatomical clearance. No synthetic locomotion channels.
"""
import json,struct,hashlib,copy,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from audit_native_skin import mat
P=Path(__file__).parent
B=P/'baseline/mara-native';D=P/(sys.argv[1] if len(sys.argv)>1 else 'mara-r6');D.mkdir(exist_ok=True);(D/'clean').mkdir(exist_ok=True)
def load(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
def read(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];ct={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];assert a['componentType']==5126 and v.get('byteStride',ct*4)==ct*4
 return np.frombuffer(b,'<f4',count=a['count']*ct,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,ct).astype(float)
def append(j,b,x):
 x=np.asarray(x,dtype='<f4');n,d=x.shape
 while len(b)%4:b.append(0)
 v=len(j['bufferViews']);blob=x.tobytes();j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(blob)));b.extend(blob)
 a=len(j['accessors']);j['accessors'].append(dict(bufferView=v,componentType=5126,count=n,type={1:'SCALAR',3:'VEC3',4:'VEC4'}[d],min=x.min(0).tolist(),max=x.max(0).tolist()));return a
def export(j,b,out):
 while len(b)%4:b.append(0)
 j['buffers'][0]['byteLength']=len(b)
 t=json.dumps(j,separators=(',',':')).encode();t+=b' '*((-len(t))%4);out.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(t)+len(b),len(t),0x4e4f534a)+t+struct.pack('<II',len(b),0x004e4942)+b)
def unit(v):
 n=np.linalg.norm(v);assert n>1e-8;return v/n
def rot_diff(a,b):
 u,v=unit(a),unit(b);c=np.clip(u@v,-1,1);a=np.cross(u,v);n=np.linalg.norm(a)
 if n<1e-8:
  if c>0:return np.eye(3)
  a=np.cross(u,np.eye(3)[np.argmin(abs(u))]);return Rotation.from_rotvec(unit(a)*np.pi).as_matrix()
 return Rotation.from_rotvec(a/n*np.arctan2(n,c)).as_matrix()
report=json.loads((B/'clean-report.json').read_text())
clears={r['clip']:r for r in json.loads((P/'mara-native/mara-clearance-R5-proof.json').read_text())['clips']}
if len(sys.argv)>2:clears=json.loads(Path(sys.argv[2]).read_text())
rows=[]
for clip in report['clips']:
 path=B/'clean'/clip['file'];j,b=load(path);orig=len(b);nodes=j['nodes'];name={n['name']:i for i,n in enumerate(nodes)};pa={child:i for i,n in enumerate(nodes) for child in n.get('children',[])}
 order=[]
 def visit(i):order.append(i);[visit(c) for c in nodes[i].get('children',[])]
 for i in j['scenes'][j.get('scene',0)]['nodes']:visit(i)
 assert len(order)==len(nodes)
 T=np.array([n.get('translation',[0,0,0]) for n in nodes]);Q=np.array([n.get('rotation',[0,0,0,1]) for n in nodes]);S=np.array([n.get('scale',[1,1,1]) for n in nodes]);assert np.max(abs(S-1))<.0001
 for n in nodes:n.pop('scale',None)
 N=clip['frames'][1]-clip['frames'][0]+1;ts=np.arange(N)/clip['fps'];a=j['animations'][0];L=np.tile(T,(N,1,1));R=np.tile(Q,(N,1,1));maxscale=0.;maxt=0.;time_ranges=[]
 pelvis=name['Bip01 Pelvis']
 for ch in a['channels']:
  s=a['samplers'][ch['sampler']];i=ch['target']['node'];k=ch['target']['path'];t=read(j,b,s['input'])[:,0];v=read(j,b,s['output']);assert len(t)==len(v)
  # Original exporter time start is zero. Clamp only float32 boundary noise.
  time_ranges.append([float(t[0]),float(t[-1])]);assert abs((t[-1]-t[0])-ts[-1])<1e-5,(clip['source'],t[0],t[-1],ts[-1])
  tt=np.clip(ts+t[0],t[0],t[-1])
  if k=='scale':maxscale=max(maxscale,float(abs(v-1).max()));assert abs(v-1).max()<.0001;continue
  if k=='translation':
   if i!=pelvis:maxt=max(maxt,float(np.linalg.norm(v-T[i],axis=1).max()));assert np.linalg.norm(v-T[i],axis=1).max()<.00001
   else:L[:,i]=np.stack([np.interp(tt,t,v[:,c]) for c in range(3)],axis=1)
  elif k=='rotation':
   R[:,i]=np.tile(v[0],(N,1)) if len(v)==1 else (v[np.clip(np.searchsorted(t,tt,side='right')-1,0,len(t)-1)] if s.get('interpolation')=='STEP' else Slerp(t,Rotation.from_quat(v))(tt).as_quat())
  else:raise ValueError(k)
 def global_pose(l,q):
  g={}
  for i in order:
   M=mat(q[i],l[i]);g[i]=g[pa[i]]@M if i in pa else M
  return g
 def change_chain(g,l,q,side,kind,d,pole_d,forward_d=0):
  if d==0 and forward_d==0:return 0.
  ns=['UpperArm','Forearm','Hand'] if kind=='arm' else ['Thigh','Calf','Foot'];ids=[name['Bip01 '+side+' '+n] for n in ns];A,K,E=[g[i][:3,3] for i in ids];M0,M1,M2=[g[i][:3,:3].copy() for i in ids]
  lateral=g[name['Bip01 L '+ns[0]]][:3,3]-g[name['Bip01 R '+ns[0]]][:3,3];lateral[1]=0;lateral=unit(lateral);forward=np.array([lateral[2],0,-lateral[0]]) # glTF C(x,z,-y): original forward -Y -> +Z; corrected below
  forward=-forward;lateral*=1 if side=='L' else -1
  want=E+lateral*d+forward*forward_d;l1=np.linalg.norm(T[ids[1]]);l2=np.linalg.norm(T[ids[2]]);axis=unit(want-A);distance=np.linalg.norm(want-A);clamp=np.clip(distance,abs(l1-l2)+1e-5,l1+l2-1e-5);E1=A+axis*clamp
  along=(l1*l1-l2*l2+clamp*clamp)/(2*clamp);height=np.sqrt(max(0,l1*l1-along*along));pole=K-A+lateral*pole_d;pole-=axis*(pole@axis)
  if np.linalg.norm(pole)<1e-8:return 0.
  K1=A+axis*along+unit(pole)*height
  R0=rot_diff(K-A,K1-A)@M0;R1=rot_diff(E-K,E1-K1)@M1;R2=R1@M1.T@M2 if kind=='arm' else M2
  for i,Rw,parentR in zip(ids,[R0,R1,R2],[g[pa[ids[0]]][:3,:3],R0,R1]):q[i]=Rotation.from_matrix(parentR.T@Rw).as_quat()
  # Local translations never moved, so solved positions must derive exactly.
  gg=global_pose(l,q);assert np.linalg.norm(gg[ids[1]][:3,3]-K1)<.00001;assert np.linalg.norm(gg[ids[2]][:3,3]-E1)<.00001
  return abs(distance-clamp)
 maxlen=0.;maxhip=0.;toedrift=0.;maxfootrot=0.;clamp=0.;maxwristangle=0.;fingerShapeDelta=0.;poseRows=[]
 for f in range(N):
  old=global_pose(L[f],R[f]);g=old;cfg=clears.get(clip['source'],{})
  for kind in ['arm','leg']:
   for side,key in [('L','left'),('R','right')]:
    c=cfg.get(key if kind=='arm' else 'leg',{})
    factor=c['frameFactors'][f] if 'frameFactors' in c else 1.
    clamp=max(clamp,change_chain(g,L[f],R[f],side,kind,c.get('offset',0)*factor,c.get('pole',0)*factor,c.get('forward',0)*factor));g=global_pose(L[f],R[f])
    if kind=='arm' and c.get('wristAlignment',0):
     hand=name['Bip01 '+side+' Hand'];finger=name['Bip01 '+side+' Finger2'];fore=name['Bip01 '+side+' Forearm']
     A=g[hand][:3,3];u=unit(g[finger][:3,3]-A);v=unit(A-g[fore][:3,3]);axis=np.cross(u,v);n=np.linalg.norm(axis)
     if n>1e-8:
      angle=min(np.arctan2(n,np.clip(u@v,-1,1))*c['wristAlignment'],np.deg2rad(70));rr=Rotation.from_rotvec(axis/n*angle).as_matrix();R[f,hand]=Rotation.from_matrix(g[pa[hand]][:3,:3].T@rr@g[hand][:3,:3]).as_quat();g=global_pose(L[f],R[f]);maxwristangle=max(maxwristangle,float(np.rad2deg(angle)))
  poseRows.append(dict(frame=f,hip=g[pelvis][:3,3].tolist(),toes={side:g[name['Bip01 '+side+' Toe0']][:3,3].tolist() for side in ['L','R']},sourceToes={side:old[name['Bip01 '+side+' Toe0']][:3,3].tolist() for side in ['L','R']}))
  maxhip=max(maxhip,float(np.linalg.norm(g[pelvis][:3,3]-old[pelvis][:3,3])))
  for i in j['skins'][0]['joints']:
   if i==pelvis:continue
   maxlen=max(maxlen,abs(np.linalg.norm(g[i][:3,3]-g[pa[i]][:3,3])-np.linalg.norm(T[i])))
  for side in ['L','R']:
   toe=name['Bip01 '+side+' Toe0'];foot=name['Bip01 '+side+' Foot'];delta=g[toe][:3,3]-old[toe][:3,3];toedrift=max(toedrift,float(abs(delta[1])))
   maxfootrot=max(maxfootrot,float(Rotation.from_matrix(g[foot][:3,:3]@old[foot][:3,:3].T).magnitude()))
 assert maxlen<1e-6 and maxhip<1e-6 and maxfootrot<1e-5
 a['channels']=[];a['samplers']=[];ti=append(j,b,ts.reshape(-1,1))
 def channel(i,k,x):
  if k=='rotation':
   x=x.copy()
   for f in range(1,len(x)):
    if x[f-1]@x[f]<0:x[f]*=-1
  si=len(a['samplers']);a['samplers'].append(dict(input=ti,output=append(j,b,x),interpolation='LINEAR'));a['channels'].append(dict(sampler=si,target=dict(node=i,path=k)))
 for i in j['skins'][0]['joints']:
  channel(i,'rotation',R[:,i])
  if i==pelvis:channel(i,'translation',L[:,i])
 out=D/'clean'/('anim-RIGID6-'+clip['source']+'.glb');export(j,b,out)
 oldsha=clip['sha256'];assert hashlib.sha256(path.read_bytes()).hexdigest()==oldsha
 row=dict(clip=clip['source'],sourceSHA256=oldsha,frames=N,sourceMaxScaleDeviation=maxscale,sourceNonPelvisTranslationMaxM=maxt,correctedMaxBindSegmentDifferenceM=maxlen,hipDifferenceM=maxhip,toeHeightDifferenceM=toedrift,footOrientationDifferenceRad=maxfootrot,maxReachClampM=clamp,sourceAbsoluteTimeRangeS=[min(x[0] for x in time_ranges),max(x[1] for x in time_ranges)],rebasedTimeRangeS=[float(ts[0]),float(ts[-1])],sourceFrameRange=clip['frames'],maxWristCorrectionDeg=maxwristangle,poseRows=poseRows,geometryBinaryPrefixBytes=orig,sha256=hashlib.sha256(out.read_bytes()).hexdigest());rows.append(row);clip.update(file=out.name,sha256=row['sha256']);print(row,flush=True)
(D/'clean-report.json').write_text(json.dumps(report,indent=2));(D/'source-rigid-proof.json').write_text(json.dumps(rows,indent=2))
