from mapdata import *
B=b;l=lambda b,i:lump(i)
P=np.array(list(struct.iter_unpack('<4fi',l(B,1))),float);N=np.array([q[:3] for q in struct.iter_unpack('<i2h6h2H',l(B,5))],int);C=np.array(list(struct.iter_unpack('<Ihh',l(B,9))),int);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(B,10))))[:,0];M=list(struct.iter_unpack('<9f7i',l(B,14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),M[0][9+h],int);t=N if h==0 else C
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);c=t[n[ix]];pl=P[c[:,0]];n[ix]=np.where((pl[:,:3]*q[ix]).sum(1)>=pl[:,3],c[:,1],c[:,2])
 return n if h else leaf[-n-1]
if __name__=='__main__':
 report=[]
 for entry in json.load(open('kit/scene.json')):
  g=np.load('kit/'+entry['id']+'.npz');p=g['positions']*36
  lengths=np.linalg.norm(np.roll(p,1,axis=1)-p,axis=2).max(1);n=np.maximum(2,np.ceil(lengths/3)).astype(int)
  area=[];idx=[]
  for r in np.unique(n):
   ids=np.flatnonzero(n==r);uv=np.array([(i/r,j/r) for i in range(r+1) for j in range(r+1-i)])
   a=p[ids];area.append((a[:,0,None,:]+uv[None,:,0:1]*(a[:,1,None,:]-a[:,0,None,:])+uv[None,:,1:2]*(a[:,2,None,:]-a[:,0,None,:])).reshape(-1,3));idx.extend(np.repeat(ids,len(uv)))
  pts=np.concatenate(area);lo=pts[:,2]<252;visible=batch(pts,0)==-1;bad=visible&lo&((batch(pts,1)!=-2)|(batch(pts,3)!=-2))
  examples=pts[bad]/36;row=dict(**entry,samples=len(pts),unblockedLow=int(bad.sum()),visible=int(visible.sum()),lowVisible=int((lo&visible).sum()),samplePitchNative=3,problemTriangles=np.unique(np.array(idx)[bad]).tolist())
  print(entry['id'],len(pts),len(examples),examples.min(0) if len(examples) else '',examples.max(0) if len(examples) else '',flush=True)
  report.append(row)
  if len(examples):np.save('proof/'+entry['id']+'-issues.npy',examples)
 Path('proof/fit.json').write_text(json.dumps(report,indent=2))
 assert not sum(r['unblockedLow'] for r in report)
