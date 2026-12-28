import json,struct,pathlib,math,hashlib,sys
D=pathlib.Path(sys.argv[2]); base=pathlib.Path(sys.argv[1]); f=base/'xash/shift/hive_shift_vii_art.bsp';b=f.read_bytes();assert hashlib.sha256(b).hexdigest()=='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121';l={}
for i in range(15):o,z=struct.unpack_from('<ii',b,4+i*8);l[i]=b[o:o+z]
def rec(i,k):return list(struct.iter_unpack(k,l[i]))
p=rec(1,'<4fi');node=rec(5,'<ihh6hHH');leaf=rec(10,'<ii6hHH4B');clip=rec(9,'<ihh');world=rec(14,'<9f7i')[0]
def content(m,h=0):
 q=(m[0]*36,-m[2]*36,m[1]*36);i=world[9+h]
 while i>=0:
  plane,fr,ba=(node if h==0 else clip)[i][:3];a,b,c,d,_=p[plane];i=fr if a*q[0]+b*q[1]+c*q[2]-d>=0 else ba
 return leaf[-i-1][0] if h==0 else i
def ray(a,b):
 n=max(1,int(math.dist(a,b)/.025));return [content(tuple(x+(y-x)*i/n for x,y in zip(a,b))) for i in range(n+1)]
s=json.loads((D/'samples.json').read_text()); shots=s['shots'][:-1];results=[];forbidden=[];casts=['worker','clerk','resident'];vol=0;floor=0;ray_count=0;actor_dist=999;camera_dist=999
for i,sh in enumerate(shots):
 e=sh['eye'];camera=[content((e[0]+x,e[1]+y,e[2]+z)) for x in [-.18,0,.18] for y in [-.18,0,.18] for z in [-.18,0,.18]];assert all(c==-1 for c in camera);r=ray(e,sh['look']);assert all(c==-1 for c in r),(i,r);ray_count+=len(r)
 subs={1:['clerk','worker'],2:['worker'],3:['clerk']}.get(i,[]);results.append({'beat':i,'eye':e,'look':sh['look'],'cameraProbeCount':len(camera),'lookRayCount':len(r),'subjects':subs})
for j,a in enumerate(s['samples']):
 e=shots[a['beat']]['eye'];pts={k:(a[k]['x'],a[k]['y'],a[k]['z']) for k in casts}
 for k,q in pts.items():
  # Whole sampled body cylinder boxed conservatively. Native BSP only; real
  # rendered MDL silhouettes/scenery still need actual visual acceptance.
  for dx in [-.29,0,.29]:
   for dz in [-.29,0,.29]:
    for y in [.06,.4,.9,1.4,1.85]:
     v=content((q[0]+dx,y,q[2]+dz));vol+=1;assert v==-1,(j,k,q,dx,y,dz,v)
    v=content((q[0]+dx,-.02,q[2]+dz));floor+=1;assert v==-2,(j,k,q,dx,dz,v)
  camera_dist=min(camera_dist,math.hypot(e[0]-q[0],e[2]-q[2]));
 for x,k in enumerate(casts):
  for l in casts[x+1:]:actor_dist=min(actor_dist,math.dist(pts[k],pts[l]))
 for subj in results[a['beat']]['subjects']:
  q=pts[subj];r=ray(e,(q[0],1.48,q[2]));ray_count+=len(r);assert all(c==-1 for c in r),(j,subj)
assert actor_dist>.7 and camera_dist>.5
m={'status':'exact native BSP camera/rays/actor body/support finite sample PASS','bspSHA256':hashlib.sha256(b).hexdigest(),'bspBytes':len(b),'cameraProbes':sum(x['cameraProbeCount'] for x in results),'rayProbes':ray_count,'bodyProbes':vol,'floorProbes':floor,'minActorCenterDistanceMetres':actor_dist,'minCameraActorHorizontalDistanceMetres':camera_dist,'beats':results,'scope':'BSP world point hull tests, not native model silhouette or raster; actual real rendered composition required'}
(D/'native-fit.json').write_text(json.dumps(m,indent=2)+'\n');print(m)
