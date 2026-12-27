"""Conservative whole former cap-disk coverage, not just sampled vertices.
Exact decoded outer ring strips yield a guaranteed inner cylindrical bound
per axial slab. The convex hull of each cap is clipped against all slab
boundaries; radial norm convexity proves entire planar cap contained.
"""
from pathlib import Path
import numpy as np,json,math,struct,hashlib
from scipy.spatial import cKDTree,ConvexHull
A=Path(__file__).resolve().parent;R=A.parent;scenarios=json.loads((A/'interpolated-paths-corrected-quantized.json').read_text())
S={};Caps={};Bounds={}
for role in ['body','head']:
 b=(R/'native'/('arrakis_worm_'+role+'.mdl')).read_bytes();I=lambda x:struct.unpack_from('<i',b,x)[0];pts=[]
 for i in range(I(204)):
  m=I(I(208)+76*i+72);pts.extend(np.frombuffer(b,'<f4',I(m+80)*3,I(m+88)).reshape(-1,3).astype(float)/36)
 pts=np.array(pts);tree=cKDTree(pts);r=np.load(R/'kit'/(role+'-sections.npz'))['outer'];d,ii=tree.query(r.reshape(-1,3));assert d.max()<2e-6;r=pts[ii].reshape(r.shape);S[role]=r
 # Convex disk hull encloses every actual cap triangle. Native cap faces
 # have exact ring vertices plus centre, so no partial sampling needed.
 Caps[role]={}
 for nm,k in [('back',0)]+([('front',-1)] if role=='body' else []):
  a=r[k];assert np.ptp(a[:,0])<1e-6;Caps[role][nm]=a[ConvexHull(a[:,1:]).vertices]
 xmin=r[:,:,0].min(1);xmax=r[:,:,0].max(1);rad=np.linalg.norm(r[:,:,1:],axis=2).min(1)*math.cos(math.pi/r.shape[1]);cuts=np.unique(np.r_[xmin,xmax]);slabs=[]
 for a,c in zip(cuts[:-1],cuts[1:]):
  z=(a+c)/2;ix=np.flatnonzero((xmin[:-1]<=z)&(xmax[1:]>=z));
  if len(ix):slabs.append((a,c,float(min(min(rad[i],rad[i+1]) for i in ix))))
 Bounds[role]=slabs

def tr(o):
 y=math.radians(o['yaw']);p=-math.radians(o['pitch']);A=np.array([[math.cos(y)*math.cos(p),-math.sin(y),-math.cos(y)*math.sin(p)],[math.sin(y)*math.cos(p),math.cos(y),-math.sin(y)*math.sin(p)],[math.sin(p),0,math.cos(p)]]);O=np.array([o['x'],o['y'],o['z']])/36;return A,O

def clip(P,x,above):
 if not len(P):return P
 Q=[]
 for a,b in zip(P,np.roll(P,-1,axis=0)):
  va=(a[0]>=x-1e-9) if above else (a[0]<=x+1e-9);vb=(b[0]>=x-1e-9) if above else (b[0]<=x+1e-9)
  if va:Q.append(a)
  if va!=vb:
   t=(x-a[0])/(b[0]-a[0]);Q.append(a+(b-a)*t)
 return np.array(Q)
def fullmargin(poly,role):
 lo,hi=poly[:,0].min(),poly[:,0].max();slabs=Bounds[role];assert lo>=slabs[0][0]-1e-7 and hi<=slabs[-1][1]+1e-7,(role,lo,hi)
 worst=1e9;ns=0
 for a,b,r in slabs:
  if b<lo-1e-9 or a>hi+1e-9:continue
  q=clip(clip(poly,a,True),b,False)
  if not len(q):continue
  worst=min(worst,r-np.linalg.norm(q[:,1:],axis=1).max());ns+=1
 assert ns>0
 return float(worst)

summary={}
for name,frames in scenarios.items():
 rows=[];exceptions=[]
 for f in frames:
  for a,c in zip(f['segments'],f['segments'][1:]):
   if c['slot']!=a['slot']+1:continue
   ra='head' if a['slot']==0 else 'body';X,O=tr(a);C,Q=tr(c);pa=(Caps[ra]['back']@X.T+O-Q)@C;pc=(Caps['body']['front']@C.T+Q-O)@X
   try:
    back=fullmargin(pa,'body');front=fullmargin(pc,ra);rows.append(dict(ms=f['ms'],slot=a['slot'],back=back,front=front))
   except AssertionError as e:exceptions.append(dict(ms=f['ms'],slot=a['slot'],error=str(e)))
 summary[name]={'pairs':len(rows),'outsideAxial':len(exceptions),'minMargin':min(min(x['back'],x['front']) for x in rows),'failed':sum(min(x['back'],x['front'])<0 for x in rows),'worst':sorted(rows,key=lambda x:min(x['back'],x['front']))[:1],'exceptions':exceptions[:3]}
 print(name,summary[name],flush=True)
(A/'interpolated-cap-review-corrected-quantized.json').write_text(json.dumps(summary,indent=2)+'\n')
