"""Extract exact existing native BSP supporting surfaces, not new physical geometry. R35V2 Blender source input."""
from basin import *
import hashlib
assert hashlib.sha256(b).hexdigest()=="d9b7b769581ec0e0946cbd37a5c141f5fe61074606277d03d6b36d4625eda33a", "Use exact reviewed native Arrakis BSP"
import math
from collections import Counter
planes=np.array(list(struct.iter_unpack('<4fi',lump(1))),float)
face_records=list(struct.iter_unpack('<Hhihh4Bi',lump(7)))
regions={'erg_w':(-45,0,30,40),'erg_e':(0,45,30,40),'west':(-45,0,40,55),'east':(0,45,40,55),'divide':(-45,45,55,61.99)}
# robust clip on linear boundaries, then strip duplicate/collinear polygon points.
def clip(poly,axis,c,sign):
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  va=(a[axis]-c)*sign;vb=(b[axis]-c)*sign;A=va>=-1e-8;B=vb>=-1e-8
  if A:out.append(a)
  if A!=B and abs(va-vb)>1e-12:out.append(a+(b-a)*va/(va-vb))
 return np.array(out)
def clean(poly):
 if len(poly)<3:return None
 q=[]
 for p in poly:
  if not q or np.linalg.norm(q[-1]-p)>1e-6:q.append(p)
 if len(q)>1 and np.linalg.norm(q[0]-q[-1])<1e-6:q.pop()
 changed=True
 while changed and len(q)>3:
  changed=False
  for j in range(len(q)):
   a,b,c=q[j-1],q[j],q[(j+1)%len(q)]
   if np.linalg.norm(np.cross(b-a,c-b))<1e-8:
    q.pop(j);changed=True;break
 if len(q)<3:return None
 q=np.array(q);area=np.sum(np.cross(q,np.roll(q,-1,axis=0)),axis=0)/2
 if np.linalg.norm(area)<1e-6:return None
 return q,area

def tile_face(i,poly,mat,region,normal,offset):
 x=clean(poly)
 if x is None:return None
 p,area=x
 if area@normal<0:p=p[::-1];area=-area
 # Convex native face sample array incl interior points along every edge/triangle.
 f=np.array([p[0],*(p[j] for j in range(1,len(p)))])
 # Plane fidelity to exact native data, plus actual supporting solid through face interior.
 anchor=p.mean(0); tests=[anchor]
 for a,b in zip(p,np.roll(p,-1,axis=0)):
  for k in (.2,.5,.8):tests.append(anchor*.55+(a*(1-k)+b*k)*.45)
 tests=np.array(tests)
 inward=solid(tests-normal*.045);outward=solid(tests+normal*.045)
 if not inward.all() or outward.any():return None
 pts=p+offset;uv=[]
 if region=='weir':
  # same local repeat across each exact 6.22m native parapet segment.
  for j in p:uv.append([(j[0]-p[:,0].min())/max(.05,p[:,0].ptp() if hasattr(p[:,0],'ptp') else np.ptp(p[:,0])),(j[1]-p[:,1].min())/max(.05,np.ptp(p[:,1])) if abs(normal[2])>.5 else (j[2]-p[:,2].min())/max(.05,np.ptp(p[:,2]))])
 else:
  x0,x1,y0,y1=regions[region]
  # Continuous broad UV per patch, original material 512x512. Small-scale native texture underlayer is displaced only 0.014m.
  for j in p:uv.append([(j[0]-x0)/(x1-x0),(j[1]-y0)/(y1-y0)])
 # Strict dense native support gate for the actual Blender centre-fan triangles.
 keep=[];discardedArea=0.;retainedArea=0.
 for j in range(len(p)):
  a,b=p[j],p[(j+1)%len(p)];cross=np.cross(a-anchor,b-anchor);ar=float(np.linalg.norm(cross)/2)
  if float(cross@normal)<=2e-6:continue
  dense=np.array([anchor*(k/12)+a*(l/12)+b*(1-(k+l)/12) for k in range(1,12) for l in range(1,12-k)])
  if solid(dense-normal*.04).all() and not solid(dense+normal*.04).any():keep.append(j);retainedArea+=ar
  else:discardedArea+=ar
 if not keep:return None
 return dict(face=i,material=mat,source=region,normal=normal.tolist(),offset=offset.tolist(),original=p.tolist(),vertices=pts.tolist(),uv=uv,area=retainedArea,discardedArea=discardedArea,keep=keep,supportSamples=len(tests),nativeTexture='AR_ROCK' if mat in ('sun','slate','umber') else 'AR_SAND')
rows={k:[] for k in regions};rows['weir']=[]
for i,name,a,q,o in faces():
 pl,side=face_records[i][:2];normal=planes[pl,:3]*(1 if side==0 else -1)
 if a[:,1].max()<28.99 or a[:,2].max()>28:continue
 # exact supporting native terrain top faces. Avoid existing physical walls, roof/copper and sky.
 if name in ('AR_SAND','AR_ROCK') and normal[2]>.28 and a[:,1].min()>=29.99:
  for region,(x0,x1,y0,y1) in regions.items():
   p=a
   if a[:,0].max()<x0 or a[:,0].min()>x1 or a[:,1].max()<y0 or a[:,1].min()>y1:continue
   for ax,c,sign in [(0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)]:
    p=clip(p,ax,c,sign)
    if len(p)<3:break
   if len(p)<3:continue
   # Natural directional material breaks: warm slip slopes, pale windward shelves; far tan and exposed rock strata.
   if name=='AR_ROCK':mat='slate' if normal[1]>.22 else 'umber' if normal[0]>.25 else 'sun'
   elif region=='divide':mat='far'
   elif region in ('erg_w','erg_e'):mat='ochre' if normal[1]<-.1 or normal[0]<-.28 else 'loess'
   else:mat='sun' if normal[1]<-.15 else 'loess' if normal[2]>.88 else 'umber'
   r=tile_face(i,p,mat,region,normal,np.array([0,0,.014]));
   if r:r['nativeTexture']=name;r['material']='field_'+region;rows[region].append(r)
 # Actual visible parapet top existing at y29..30. Source shape never changed, color follows real top/face, no raised bars or gauges.
 if name in ('AR_ROCK','AR_TRIM','AR_COPPER') and a[:,1].min()>=28.99 and a[:,1].max()<=30.01 and a[:,2].min()>=-.05 and a[:,2].max()<2.3 and a[:,0].max()>=-26 and a[:,0].min()<=26:
  # Only top face and upper trim facing player, not ground-level wall. Clip vertical accent to z>=1.15.
  if normal[2]<.5 and normal[1]>-.9:continue
  p=a
  for ax,c,sgn in [(0,-26,1),(0,26,-1),(2,1.15,1)]:
   p=clip(p,ax,c,sgn)
   if len(p)<3:break
  if len(p)<3:continue
  mat='oxide' if name=='AR_TRIM' or (name=='AR_ROCK' and normal[2]>.5) else 'bronze'
  r=tile_face(i,p,mat,'weir',normal,normal*.012)
  if r:rows['weir'].append(r)
for k,v in rows.items():
 assert v,k;print(k,len(v),round(sum(x['area'] for x in v),2),sum(x['supportSamples'] for x in v),Counter(x['material'] for x in v))
Path('work/native-skin-source.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
Path('proof/native-skin-source-summary.json').write_text(json.dumps({k:{'faces':len(v),'area':sum(x['area'] for x in v),'supportSamples':sum(x['supportSamples'] for x in v),'sourceFaces':[x['face'] for x in v],'discardedArea':sum(x['discardedArea'] for x in v)} for k,v in rows.items()},indent=2)+'\n')
