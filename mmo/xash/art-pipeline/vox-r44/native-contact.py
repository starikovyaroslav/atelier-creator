"""Independent exact MDL submitted-pose contact proxy. Not a native rendered bone/engine or actual input test."""
from skin_r44 import *
import os
R=Path(os.environ['R44_PROOF_OUT']);D=Path(os.environ['R44_BASE_DIST'])/'xash/worlds/hive/epilogue/r37b';M=json.load(open(D/'manifest.json'))['models'];m=next(x for x in M if x['style']=='tithe-worker-late37b');n=Model('','raven',{**m,'path':str(D/m['file'])});V=n.v[:,:3]/36;sole=np.flatnonzero(V[:,2]<.045);L=sole[V[sole,0]<0];B=sole[V[sole,0]>0];print('sole groups',len(L),len(B));out={}
for dt,t in json.load(open(R/'controller-traces.json')).items():
 a=t['records'];q=np.empty((len(a),len(sole),3));index={i:j for j,i in enumerate(sole)};lo=np.array([index[i] for i in L]);ro=np.array([index[i] for i in B]);
 # Gather native submitted skinned source sole at exact seq and phase; rotate with actual native actor yaw conversion.
 for s in set(p['seq'] for p in a):
  ii=np.array([i for i,p in enumerate(a) if p['seq']==s]);
  for z in range(0,len(ii),24):
   j=ii[z:z+24];v=n.skin(n.pose(s,[a[k]['phase'] for k in j]))[:,sole,:];y=np.deg2rad(np.array([a[k]['yaw']*180/np.pi-270 for k in j]));x0=v[:,:,0];y0=v[:,:,1];q[j,:,0]=x0*np.cos(y)[:,None]-y0*np.sin(y)[:,None]+np.array([a[k]['x'] for k in j])[:,None];q[j,:,1]=x0*np.sin(y)[:,None]+y0*np.cos(y)[:,None]+17;q[j,:,2]=v[:,:,2]+3
 maxrad=float(np.linalg.norm(q[:,:,:2]-np.array([[p['x'],17] for p in a])[:,None,:],axis=2).max());ground=[];windows=[];allD=[]
 for side,ids in [('L',lo),('R',ro)]:
  h=q[:,ids,2].min(1)-3;isground=h<=.012;start=None
  for j,ok in enumerate(np.r_[isground,False]):
   if ok and start is None:start=j
   if not ok and start is not None:
    if j-start>=3:
     p=q[start:j][:,ids,:2];# per-vertex horizontal shift from initial planted contact; report full window, no hidden censoring
     d=np.linalg.norm(p-p[0:1],axis=2);v=float(np.percentile(d,95)*1000);mx=float(d.max()*1000);allD.extend((d.ravel()*1000).tolist());windows.append(dict(side=side,start=start,end=j-1,sequence=sorted(set(a[k]['seq'] for k in range(start,j))),count=j-start,p95MM=v,maxMM=mx));
    start=None
  ground.append(dict(side=side,minFloorMM=float(h.min()*1000),maxFloorMM=float(h.max()*1000)))
 out[dt]=dict(samples=len(a),ground=ground,soleRadius=maxrad,windows=len(windows),overallP95MM=float(np.percentile(allD,95)),overallMaxMM=float(max(allD)),worst=sorted(windows,key=lambda w:-w['maxMM'])[:8]);print(dt,out[dt]['overallP95MM'],out[dt]['overallMaxMM'],out[dt]['worst'][:2],flush=True)
(R/'native-contact.json').write_text(json.dumps(out,indent=2)+'\n')
