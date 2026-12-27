from measure import E,route,npcs
from pathlib import Path
import struct,json,numpy as np
from scipy.spatial import cKDTree
def read(path):
 b=path.read_bytes();I=lambda x:struct.unpack_from('<i',b,x)[0];V=[];T=[]
 for k in range(I(204)):
  m=I(I(208)+76*k+72);nv=I(m+80);v=np.frombuffer(b,'<f4',nv*3,I(m+88)).reshape(-1,3).astype(float)/36
  for j in range(I(m+72)):
   h=I(m+76)+20*j;nt,o=I(h),I(h+4);a=np.frombuffer(b,'<i2',nt*13,o).reshape(-1,13)
   assert np.all(a[:,0]==3)
   T.extend((a[:,1::4].astype(int)[:,::-1]+len(V)).tolist())
  V.extend(v)
 return np.array(V),T
def world(p):return np.asarray(p)[...,[0,2,1]]*[1,1,-1]
records=[];fail=[]
for e in json.load(open('native/manifest.json'))['models']:
 name=e['id'];v,f=read(Path('native')/e['file']);v+=np.round(e['anchorNative'],3)/36
 ref=np.load('kit/'+name[4:]+'.npz')['positions'].reshape(-1,3)
 t=v[f];err=max(cKDTree(v).query(ref)[0].max(),cKDTree(ref).query(v)[0].max())
 assert err<.00001 and t.size==ref.size and e['bytes']<2097152
 anchor=E.origin(world(np.array(e['anchorNative'])/36).tolist())
 assert anchor['originContents']==anchor['sourceContents']==-1 and anchor['hit']['verifiedAllocation'] and min(anchor['hit']['rgb'])>95
 n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
 high=t[:,:,2].min(1)>4.2
 if 'optics' in name:assert t[high,:,1].min()>=824/36 and t[high,:,1].max()<833/36
 size=np.ceil(np.linalg.norm(t-np.roll(t,1,axis=1),axis=-1).max(1)/.06).astype(int)
 pts=bad=allpts=0
 for count in np.unique(size):
  ii=np.flatnonzero(size==count)
  i,j=np.triu_indices(count+1);weights=np.stack([count-j,j-i,i],axis=1)/count
  for I in np.array_split(ii,max(1,len(ii)*len(i)//70000)):
   p=np.einsum('ij,kjl->kil',weights,t[I]);allpts+=p.size//3
   mask=p[:,:,2]<=4.2
   if not mask.any():continue
   # 2 ppm toward triangle center on exact BSP seams. Normal test at each point.
   p=p*.999998+t[I].mean(1)[:,None]*.000002
   ns=np.broadcast_to(n[I,None],p.shape)[mask];p=p[mask];pts+=len(p)
   ok=(E.query(world(p-.01499*ns))==-2)&(E.query(world(p))==-1)
   if not ok.all() and bad==0:print('FAIL',name,p[~ok][:2],ns[~ok][:2])
   bad+=int((~ok).sum())
 if bad:fail.append([name,bad])
 records.append(dict(name=name,anchor=anchor,totalSamples=allpts,lowSamples=pts,bad=bad,errorMeters=err,highMin=float(t[high,:,2].min()),faces=len(t)))
qa=E.route(route);npc={k:E.route(v) for k,v in npcs.items()}
for r in qa+sum(npc.values(),[]):assert r['standBlocked']==r['crouchBlocked']==0 and r['points']==r['nativeGroundSupported']==r['groundSurfaceAir']
report=dict(models=records,route=qa,npcs=npc,bad=fail,allPoints=sum(a['totalSamples'] for a in records),low=sum(a['lowSamples'] for a in records))
Path('proof/fit.json').write_text(json.dumps(report,indent=2)+'\n');print(report['allPoints'],report['low']);assert not fail,fail
