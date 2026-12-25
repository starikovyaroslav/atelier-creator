"""Actual BSP clipnode collision comparison; local storage move only.
No physical route execution or visual acceptance claimed here."""
import sys,json,hashlib,math
from pathlib import Path
from struct import unpack_from
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_shift_atmosphere_hulls import Bsp
old,new=map(Path,sys.argv[1:]);a,b=Bsp(old),Bsp(new)
assert a.sha256=='2896abcfc239452515963f41eae0018a38c767bbfdc81548ac8da35ce60da1d2'
assert len(a.models)==len(b.models)==1 and a.models[0][:9]==b.models[0][:9]
def lump(p,i):
 d=p.read_bytes();o,n=unpack_from('<ii',d,4+8*i);return d[o:o+n]
def mipnames(p):
 raw=lump(p,2);n=unpack_from('<i',raw)[0];out={}
 for i in unpack_from(f'<{n}i',raw,4):
  if i<0:continue
  name,w,h,*m=unpack_from('<16s6I',raw,i);name=name.rstrip(b'\0').decode();end=i+m[-1]+w*h//64;assert m[0]==40 and unpack_from('<H',raw,end)[0]==256;out[name]=(w,h,hashlib.sha256(raw[i:end+770]).hexdigest())
 return out
assert lump(old,0)==lump(new,0),'entity bytes changed';assert mipnames(old)==mipnames(new),'embedded materials altered'
# Bounding box for union old/new static storage brush plus largest possible
# hull expansion: old cap x491..589; new cap x551..648; y171..261; z0..77.
# Include conservative ±32 horizontal and ±64 vertical for hull2.
def local(q):return 459<=q[0]<=680 and 139<=q[1]<=293 and -64<=q[2]<=141
grid=[];bounds=[1e9,-1e9,1e9,-1e9,1e9,-1e9];off=[]
for h in (1,2,3):
 for z in (18,35,36,37,48,72,108,144,180,216,288,360,432,480):
  counts=Counter();outside=0;pcount=0
  for x in range(-684,685,12):
   for y in range(-900,901,12):
    q=(x,y,z);u,v=a.contents(q,h),b.contents(q,h);pcount+=1
    if u!=v:
     counts[f'{u}->{v}']+=1
     for i,vv in enumerate(q):bounds[2*i]=min(bounds[2*i],vv);bounds[2*i+1]=max(bounds[2*i+1],vv)
     if not local(q):outside+=1;off.append([h,*q,u,v])
  grid.append(dict(hull=h,z=z,samples=pcount,types=dict(counts),changed=sum(counts.values()),outside=outside))
assert not off,off[:20]
# Core all-three-route physical targets and endpoints; no changes across
# genuine movement corridors (except optional former blocked stair).
routes=[((0,20,0),(0,9,0)),((0,9,0),(-10,9,0)),((-10,9,0),(-12,3.3,0)),((-12,3.3,0),(-10,9,0)),((-10,9,0),(0,9,0)),((0,9,0),(10,9,0)),((10,9,0),(12,3.3,0)),((12,3.3,0),(0,3.3,0)),((0,3.3,0),(0,-8.2,0)),((0,-8.2,0),(4,-8,0)),((4,-8,0),(4,-18,0)),((4,-18,0),(0,-18.2,0)),((0,2,0),(10,3,0)),((10,3,0),(14,3,0)),((14,3,0),(14,-2,0)),((14,-11,3),(13.5,-15,3)),((13.5,-15,3),(13.5,-17,3)),((16,-17,3),(16,-13,3))]
rr=[]
for p,q in routes:
 dx,dz=q[0]-p[0],q[1]-p[1];L=math.hypot(dx,dz);n=math.ceil(L*36)
 for h,z0 in ((1,36.03),(3,18.03)):
  for d in (0,-3,3,-6,6):
   pts=[((p[0]+dx*i/n)*36-dz/L*d,-(p[1]+dz*i/n)*36-dx/L*d,z0+p[2]*36) for i in range(n+1)]
   diffs=sum(a.contents(t,h)!=b.contents(t,h) for t in pts);assert diffs==0,(p,q,h,d,diffs);rr.append({'segment':[p,q],'offset':d,'hull':h,'samples':len(pts),'diff':diffs})
# 1-unit continuous corridor center/±6u offsets and physically supported
# stair elevation transitions. Select upper deck floor at junction after climb.
def profile(bs,h,x):
 ground=36 if h==1 else 18;prev=ground;rows=[]
 for y in range(72,397):
  options=[z for z in range(ground,ground+109) if bs.contents((x,y,z+.03),h)==-1 and bs.contents((x,y,z-.10),h)==-2]
  # Actual step surfaces have fractional geometry; if no exact .03 sample,
  # find nearest integer open center and supported 1u below.
  if not options:options=[z for z in range(ground,ground+109) if bs.contents((x,y,z+.03),h)==-1 and bs.contents((x,y,z-.97),h)==-2]
  assert options,(h,x,y)
  best=min(options,key=lambda z:(abs(z-prev),-z));prev=best;rows.append((y,best))
 return rows
st=[]
for h in [1,3]:
 for dx in [-6,-3,0,3,6]:
  x=14*36+dx;oldp=profile(a,h,x);newp=profile(b,h,x);delta=lambda r:[v[1]-u[1] for u,v in zip(r,r[1:])];od,nd=delta(oldp),delta(newp)
  assert max(od)>=40 and max(abs(i) for i in nd)<=11 and min(nd)>=0 and newp[0][1]==(36 if h==1 else 18) and newp[-1][1]==(144 if h==1 else 126),(h,dx,max(od),max(nd),min(nd),newp[0],newp[-1])
  st.append(dict(hull=h,xOffsetNative=dx,samplesEachDirection=len(newp),oldMaxAbruptStep=max(od),newMaxAscent=max(nd),newMaxDescent=max(nd),oldProfile=oldp,newProfile=newp))
lane=[]
for h,z in [(1,144.03),(3,126.03)]:
 pts=[(16*36+dx,(17-4*i/100)*36+dy,z) for i in range(101) for dx in range(-15,16,3) for dy in range(-15,16,3)];assert all(b.contents(p,h)==-1 and b.contents((p[0],p[1],p[2]-.13),h)==-2 for p in pts);lane.append(dict(hull=h,samples=len(pts),blocked=0,unsupported=0))
out=dict(status='static-pass-narrow-physical-stair-correction',oldBsp=a.sha256,newBsp=b.sha256,entityBytesExact=True,embeddedMaterialsExact=True,modelBoundsExact=True,gridSamples=sum(r['samples'] for r in grid),changedSamples=sum(r['changed'] for r in grid),changedBoundsNative=bounds,outsideEnvelopeChanged=0,allowedEnvelopeNative=[459,680,139,293,-64,141],grid=grid,coreRoutes=rr,coreRouteSamples=sum(r['samples'] for r in rr),coreRouteChanges=0,stairProfiles=st,watchmanLane=lane,scope='Offline actual BSP clipnode comparison, not true gameplay; max step11u below normal 18u, actual bidirectional stair movement mandatory.')
print(json.dumps(out,indent=2))
