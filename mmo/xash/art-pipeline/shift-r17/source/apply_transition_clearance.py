"""Extra native measured arms-only correction to exact seated transitions.
Both endpoints remain byte-valued exact; all pelvis/legs/feet unchanged."""
import sys,json,hashlib,copy
from pathlib import Path
sys.path.insert(0,str(Path('../hive-r15').resolve()));src=Path('../hive-r15/retarget_registrar.py').read_text();exec(src[:src.index('report=json.loads')]);cfg=json.load(open('transition-envelope.json'));report=json.loads((D/'clean-report.json').read_text());rows=[]
for c in report['clips']:
 if c['source'] not in cfg:continue
 p=D/'clean'/c['file'];sj,sb=load(p);N=c['frames'][1]-c['frames'][0]+1;L=np.tile(T,(N,1,1));R=np.tile(Q,(N,1,1));channels=[]
 for ch in sj['animations'][0]['channels']:
  sm=sj['animations'][0]['samplers'][ch['sampler']];i=name[sj['nodes'][ch['target']['node']]['name']];k=ch['target']['path'];tt=read(sj,sb,sm['input']);v=read(sj,sb,sm['output']);assert len(v)==N
  if k=='rotation':R[:,i]=v
  elif k=='translation':L[:,i]=v
  channels.append((i,k,tt,sm.get('interpolation','LINEAR')))
 oldL=L.copy();oldR=R.copy();moves=[]
 for f in range(1,N-1):
  e={}
  for side,k in [('L','left'),('R','right')]:
   par=cfg[c['source']][k];factor=par.get('frameFactors',[1.]*N)[f];d=par['offset']*factor;fw=par['forward']*factor
   if not(d or fw):continue
   g=gp(pa,order,L[f],R[f]);lat=g[name['Bip01 L UpperArm']][:3,3]-g[name['Bip01 R UpperArm']][:3,3];lat[1]=0;lat=unit(lat);forward=np.array([-lat[2],0,lat[0]]);lat*=1 if side=='L' else -1;hand=name['Bip01 '+side+' Hand'];target=g[hand][:3,3]+lat*d+forward*fw;reach=fix_chain(L[f],R[f],side,'arm',target,par['pole']*factor,False);e[side]=dict(offset=d,forward=fw,reachM=reach)
  moves.append(dict(frame=f,arms=e))
 assert np.array_equal(L,oldL) and np.array_equal(R[0],oldR[0]) and np.array_equal(R[-1],oldR[-1]);changed=[J0['nodes'][i]['name'] for i in range(len(T)) if not np.array_equal(R[:,i],oldR[:,i])];assert all(any(k in n for k in ['UpperArm','Forearm','Hand']) for n in changed)
 j=copy.deepcopy(J0);b=bytearray(B0);a=dict(name='Resident_Seat_ArmClearance_'+c['source'],channels=[],samplers=[]);j['animations']=[a]
 for i,k,tt,interp in channels:
  v=np.asarray(L[:,i] if k=='translation' else R[:,i],dtype='<f4');
  if k=='rotation':
   for f in range(1,len(v)):
    if v[f-1]@v[f]<0:v[f]*=-1
  si=len(a['samplers']);a['samplers'].append(dict(input=append(j,b,tt),output=append(j,b,v),interpolation=interp));a['channels'].append(dict(sampler=si,target=dict(node=i,path=k)))
 export(j,b,p);c['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();rows.append(dict(clip=c['source'],changedBones=changed,allRootLegAndOtherChannelsExact=True,endpointsExact=True,moves=moves));print(c['source'],changed)
(D/'clean-report.json').write_text(json.dumps(report,indent=2));(D/'transition-arm-clearance.proof.json').write_text(json.dumps(rows,indent=2))
