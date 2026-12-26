"""Preserve every V56 calibrated non-finger channel numerically exact.
Relax recorded finger channels toward the licensed natural bind finger rotations.
Transfer existing clips onto exact new Blender-authored garment reference.
"""
import json,hashlib,struct,copy,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
sys.path.insert(0,str(Path(__file__).parent/'../hive-r15'));from audit_native_skin import mat
P=Path('.');D=P/'clerk-native';B=P/'calibrated-base';(D/'clean').mkdir(exist_ok=True);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
def read(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];ct={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]);return np.frombuffer(b,dt,count=a['count']*ct,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,ct)
def append(j,b,x):
 x=np.asarray(x,dtype='<f4');n,d=x.shape
 while len(b)%4:b.append(0)
 v=len(j['bufferViews']);b.extend(x.tobytes());j['bufferViews'].append(dict(buffer=0,byteOffset=len(b)-x.nbytes,byteLength=x.nbytes));a=len(j['accessors']);j['accessors'].append(dict(bufferView=v,componentType=5126,count=n,type={1:'SCALAR',3:'VEC3',4:'VEC4'}[d],min=x.min(0).tolist(),max=x.max(0).tolist()));return a
def export(j,b,p):
 while len(b)%4:b.append(0)
 j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*((-len(t))%4);p.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(t)+len(b),len(t),0x4e4f534a)+t+struct.pack('<II',len(b),0x004e4942)+b)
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
def fix_chain(l,q,side,kind,want,pole_offset=0,preserveEnd=True):
 g=gp(pa,order,l,q);ns=['UpperArm','Forearm','Hand'] if kind=='arm' else ['Thigh','Calf','Foot'];ids=[name['Bip01 '+side+' '+n] for n in ns];A,K,E=[g[i][:3,3] for i in ids];M0,M1,M2=[g[i][:3,:3].copy() for i in ids]
 lateral=g[name['Bip01 L '+ns[0]]][:3,3]-g[name['Bip01 R '+ns[0]]][:3,3];lateral[1]=0;lateral=unit(lateral)*(1 if side=='L' else -1)
 l1=np.linalg.norm(T[ids[1]]);l2=np.linalg.norm(T[ids[2]]);axis=unit(want-A);distance=np.linalg.norm(want-A);d=np.clip(distance,abs(l1-l2)+1e-5,l1+l2-1e-5);E1=A+axis*d;along=(l1*l1-l2*l2+d*d)/(2*d);height=np.sqrt(max(0,l1*l1-along*along));pole=K-A+lateral*pole_offset;pole-=axis*(pole@axis)
 if np.linalg.norm(pole)<1e-8:return abs(distance-d)
 K1=A+axis*along+unit(pole)*height;R0=rot_diff(K-A,K1-A)@M0;R1=rot_diff(E-K,E1-K1)@M1;R2=M2 if preserveEnd else R1@M1.T@M2
 for i,Rw,parentR in zip(ids,[R0,R1,R2],[g[pa[ids[0]]][:3,:3],R0,R1]):q[i]=Rotation.from_matrix(parentR.T@Rw).as_quat()
 gg=gp(pa,order,l,q);assert np.linalg.norm(gg[ids[1]][:3,3]-K1)<1e-5;assert np.linalg.norm(gg[ids[2]][:3,3]-E1)<1e-5
 return abs(distance-d)

J0,B0=load(D/'worker-reference.glb');target={n['name']:i for i,n in enumerate(J0['nodes'])};qdef=lambda n:np.array(n.get('rotation',[0,0,0,1]));td=lambda n:np.array(n.get('translation',[0,0,0]));proof=[];report=json.loads((B/'clean-report.json').read_text());basefactor=float(sys.argv[1]) if len(sys.argv)>1 else .58
name,pa,order,T,Q=rig(J0);joints=J0['skins'][0]['joints'];ib=read(J0,B0,J0['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);pr=[]
for mesh in J0['meshes']:
 for pp in mesh['primitives']:
  pp0=pp['attributes'];pos=read(J0,B0,pp0['POSITION']);w=read(J0,B0,pp0['WEIGHTS_0']);ji=read(J0,B0,pp0['JOINTS_0']).astype(int);pr.append((np.c_[pos,np.ones(len(pos))],w,ji))
# Anatomical vertex regions from actual normalized weights; body and glove sets
# remain independent of arbitrary texture material partitions.
regions={}
for side in ['L','R']:
 regions[side]=set(i for i,j in enumerate(joints) if J0['nodes'][j]['name'].startswith('Bip01 '+side+' ') and ('Hand' in J0['nodes'][j]['name'] or 'Finger' in J0['nodes'][j]['name']))
regions['body']=set(i for i,j in enumerate(joints) if any(k in J0['nodes'][j]['name'] for k in ['Spine','Pelvis','Thigh','Calf','Foot','Toe','Clavicle']))
flags={k:np.concatenate([np.sum(np.isin(ji,list(ids))*w,axis=1)>.65 for _,w,ji in pr]) for k,ids in regions.items()}
def skin(g):
 wm=np.array([g[i] for i in joints])@ib
 return np.concatenate([np.einsum('ijk,ik->ij',(wm[ji]*w[:,:,None,None]).sum(axis=1),v)[:,:3] for v,w,ji in pr])
for clip in report['clips']:
 f=B/'clean'/clip['file'];assert sha(f)==clip['sha256'];s,sb=load(f);j=copy.deepcopy(J0);b=bytearray(B0);srca=s['animations'][0];a=dict(name=srca['name']+'_R16',channels=[],samplers=[]);j['animations']=[a];rows=[];chdata=[];unchanged=0
 N=clip['frames'][1]-clip['frames'][0]+1;L=np.tile(T,(N,1,1));R=np.tile(Q,(N,1,1));originals={}
 for ch in srca['channels']:
  node=s['nodes'][ch['target']['node']];nm=node['name'];i=target[nm];n=J0['nodes'][i];assert np.linalg.norm(td(n)-td(node))<1e-7;assert abs(qdef(n)@qdef(node))>1-1e-6
  path=ch['target']['path'];sp=srca['samplers'][ch['sampler']];t=read(s,sb,sp['input']).copy();v=read(s,sb,sp['output']).copy();originals[i,path]=v.copy();factor=0
  if path=='rotation' and 'Finger' in nm:
   if clip['source'] in ['Idle_Loop','Idle_Talking_Loop','Interact']:factor=basefactor
   elif clip['source'] in ['Rocketbox_Female_Walk_Neutral','Rocketbox_Female_Turn_90']:factor=basefactor*.45
   elif clip['source'] in ['Walk_Loop','CMU_Turn_90','Jog_Fwd_Loop']:factor=basefactor*.8
   elif clip['source'] in ['Sitting_Enter','Sitting_Exit']:factor=basefactor*.5
   if factor:
    q=qdef(n);v=np.array([Slerp([0,1],Rotation.from_quat([s0,q]))([factor]).as_quat()[0] for s0 in v],dtype='<f4');err=2*np.arccos(np.clip(abs(v@q),0,1));before=2*np.arccos(np.clip(abs(originals[i,path]@q),0,1));rows.append(dict(bone=nm,meanBeforeDeg=float(np.rad2deg(before).mean()),meanAfterDeg=float(np.rad2deg(err).mean()),factor=factor))
  if path=='rotation':R[:,i]=v
  elif path=='translation':L[:,i]=v
  chdata.append((i,nm,path,t,sp.get('interpolation','LINEAR')))
 # Compute only the additional hand-envelope correction needed when extending
 # fingers: actual posed hand points projected against local side body surface,
 # at matched height AND fore/aft within 20 mm. Leave other axes and feet alone.
 env={};active=clip['source'] in ['Idle_Loop','Idle_Talking_Loop','Interact','Walk_Loop','CMU_Turn_90','Jog_Fwd_Loop','Rocketbox_Female_Walk_Neutral','Rocketbox_Female_Turn_90','Sitting_Enter','Sitting_Exit']
 if active:
  raw={side:[] for side in ['L','R']}
  for k in range(N):
   g=gp(pa,order,L[k],R[k]);v=skin(g);lat=g[name['Bip01 L UpperArm']][:3,3]-g[name['Bip01 R UpperArm']][:3,3];lat[1]=0;lat=unit(lat);fw=np.array([-lat[2],0,lat[0]]);p=v[flags['body']];py=p[:,1];pf=p@fw
   for side in ['L','R']:
    direction=lat*(1 if side=='L' else -1);pl=p@direction;h=v[flags[side]];hl=h@direction;hf=h@fw;offset=0.
    for hx,y,z in zip(hl,h[:,1],hf):
     eligible=(abs(py-y)<.035)&(abs(pf-z)<.022)
     if eligible.any():offset=max(offset,float(pl[eligible].max()-hx+.008))
    raw[side].append(min(.082,max(0,offset)))
  # Conservative max-neighborhood then Gaussian taper, no abrupt one-frame elbow pops.
  from scipy.ndimage import maximum_filter1d,gaussian_filter1d
  for side in ['L','R']:
   arr=np.array(raw[side],dtype=float);delta=gaussian_filter1d(maximum_filter1d(arr,size=7,mode='nearest'),1.4,mode='nearest');delta=np.maximum(arr,delta);delta+=(.008 if clip['source']=='Interact' else 0.);env[side]=dict(rawMaxM=float(arr.max()),correctionMaxM=float(delta.max()),values=delta.tolist())
   for k,d in enumerate(delta):
    if d<.0005:continue
    g=gp(pa,order,L[k],R[k]);lat=g[name['Bip01 L UpperArm']][:3,3]-g[name['Bip01 R UpperArm']][:3,3];lat[1]=0;lat=unit(lat)*(1 if side=='L' else -1);hand=name['Bip01 '+side+' Hand'];end=g[hand][:3,3]+lat*d;fix_chain(L[k],R[k],side,'arm',end,d*.35,True)
 for i,nm,path,t,interp in chdata:
  v=np.asarray(R[:,i] if path=='rotation' else L[:,i],dtype='<f4');orig=originals[i,path]
  if np.array_equal(v,orig):unchanged+=1
  elif path=='translation' or not ('Finger' in nm or any(k in nm for k in ['UpperArm','Forearm','Hand'])):raise AssertionError((clip['source'],nm,path,np.max(abs(v-orig))))
  for k in range(1,len(v)):
   if path=='rotation' and v[k-1]@v[k]<0:v[k]*=-1
  i0=append(j,b,t);i1=append(j,b,v);si=len(a['samplers']);a['samplers'].append(dict(input=i0,output=i1,interpolation=interp));a['channels'].append(dict(sampler=si,target=dict(node=i,path=path)))
 out=D/'clean'/clip['file'];export(j,b,out);proof.append(dict(clip=clip['source'],baselineSHA=sha(f),candidateSHA=sha(out),unchangedChannels=unchanged,fingerChannels=rows,envelope=env));clip['sha256']=sha(out);print(clip['source'],[(k,round(v['correctionMaxM'],3)) for k,v in env.items()],flush=True)
(D/'clean-report.json').write_text(json.dumps(report,indent=2));(D/'finger-source.proof.json').write_text(json.dumps(proof,indent=2))
