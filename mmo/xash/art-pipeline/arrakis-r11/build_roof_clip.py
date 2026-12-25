#!/usr/bin/env python3
"""Compile exact prior native R7 map with Blender-exported roof clip cores only.
Then merge candidate clip hulls onto exact current V51 visual BSP separately."""
import argparse,hashlib,json,math,shutil,subprocess
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
p=argparse.ArgumentParser();p.add_argument('--base-map',type=Path,required=True);p.add_argument('--base-wad',type=Path,required=True);p.add_argument('--blender-clips',type=Path,required=True);p.add_argument('--tools',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
raw=json.loads(a.blender_clips.read_text());geometry=[];records=[]
# V1 separate overlapping cowl/crown caused a VHLT hull3 ambiguous leaf.
# Merge only these adjacent convex visual cores. The conservative collider
# remains very close to the union of the exact Blender core meshes.
names={'Windcatcher ram intake outer shell','Swept dark bronze crown'}
members=[v for v in raw if v['name'] in names];assert len(members)==2
sets=[np.unique(np.rint(np.array(v['vertices'])*36).astype(int),axis=0) for v in members];hs=[ConvexHull(v) for v in sets];allp=np.vstack(sets);combined=ConvexHull(allp);lo=allp.min(0);hi=allp.max(0)
xyz=np.array([(x,y,z) for x in range(lo[0],hi[0]+1,2) for y in range(lo[1],hi[1]+1,2) for z in range(lo[2],hi[2]+1,2)],dtype=float)
m=lambda eq:np.max(xyz@eq[:,:3].T+eq[:,3],axis=1);dist=np.minimum(m(hs[0].equations),m(hs[1].equations));inside=m(combined.equations)<=.01;extra=inside&(dist>.05);x=xyz[extra];dd=np.full(len(x),1e20)
for points,hull in zip(sets,hs):
 for T in hull.simplices:
  aa,bb,cc=points[T].astype(float);v=bb-aa;w=cc-aa;n=np.cross(v,w);n/=np.linalg.norm(n);h=(x-aa)@n;q=x-h[:,None]*n;dr=q-aa;b00=v@v;b01=v@w;b11=w@w;den=b00*b11-b01*b01;u0=(b11*(dr@v)-b01*(dr@w))/den;u1=(b00*(dr@w)-b01*(dr@v))/den;ok=(u0>=0)&(u1>=0)&(u0+u1<=1);dd=np.minimum(dd,np.where(ok,abs(h),1e20))
  for i,j in [(aa,bb),(bb,cc),(cc,aa)]:
   dr=j-i;t=np.clip(((x-i)@dr)/(dr@dr),0,1);dd=np.minimum(dd,np.linalg.norm(x-i-t[:,None]*dr,axis=1))
assert len(x)>0 and float(dd.max())<4,(len(x),dd.max())
mergeProof={'method':'single convex union of two exact Blender visual cores, 2u grid extra points exact closest triangle Euclidean distance','gridSamples':len(xyz),'sampledExtraPoints':len(x),'maxDistanceNative':float(dd.max()),'p99DistanceNative':float(np.percentile(dd,99))}
raw=[v for v in raw if v['name'] not in names]+[{'name':'Unified windcatcher cowl and crown collision core','group':'roof_main','vertices':np.concatenate([np.array(v['vertices']) for v in members]).tolist()}]

for item in raw:
 pts=np.unique(np.rint(np.array(item['vertices'])*36).astype(int),axis=0);assert pts.shape[1]==3 and len(pts)>=4
 hull=ConvexHull(pts);centroid=pts[hull.vertices].mean(0);planes={}
 for tri,eq in zip(hull.simplices,hull.equations):
  f=pts[tri];normal=np.cross(f[1]-f[0],f[2]-f[0]);assert np.linalg.norm(normal)>0
  if np.dot(normal,centroid-f[0])<0:f=f[::-1];normal=-normal
  n=normal/np.linalg.norm(normal);d=float(n@f[0]);key=tuple(np.round(np.r_[n,d],6))
  if key not in planes:planes[key]=tuple(tuple(int(v) for v in x) for x in f)
 assert all(len(f)==3 for f in planes.values()) and 4<=len(planes)<=100,(item['name'],len(planes))
 # CLIP is VHLT special invisible physical texture; all vertices derived from
 # exact evaluated Blender core mesh positions, quantized to native units.
 body='{\n'+'\n'.join(' '.join('( %d %d %d )'%v for v in f)+' CLIP 0 0 0 1 1' for f in planes.values())+'\n}'
 geometry.append(body);records.append(dict(name=item['name'],group=item['group'],boundsNative=[pts.min(0).tolist(),pts.max(0).tolist()],vertices=len(pts),planes=len(planes),volumeNative=float(hull.volume)))
lo=np.min([r['boundsNative'][0] for r in records],axis=0);hi=np.max([r['boundsNative'][1] for r in records],axis=0);assert lo[0]>=540 and hi[0]<=936 and lo[1]>=396 and hi[1]<=648 and lo[2]>=175
s=a.base_map.read_text();depth=0;end=None;offset=0
for line in s.splitlines(keepends=True):
 q=line.strip()
 if q=='{':depth+=1
 if q=='}':
  depth-=1
  if depth==0:end=offset;break
 offset+=len(line)
assert end is not None
new=s[:end]+'\n'+'\n'.join(geometry)+'\n'+s[end:]
assert new.replace('\n'+'\n'.join(geometry)+'\n','',1)==s
(a.out/'arrakis_basin.map').write_text(new);shutil.copy2(a.base_wad,a.out/'arrakis.wad')
proof={'status':'Blender-roof-clip-source-only','baseMapSha256':sha(a.base_map),'baseWadSha256':sha(a.base_wad),'blenderClipSourceSha256':sha(a.blender_clips),'candidateMapSha256':sha(a.out/'arrakis_basin.map'),'clipBrushes':records,'boundsNative':[lo.tolist(),hi.tolist()],'originalOtherMapTextExact':True,'combinedUpperCoreProof':mergeProof}
(a.out/'roof-clip-source.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
for tool,args in [('hlcsg',['-wadinclude','arrakis.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
 path=a.tools.resolve()/tool
 with (a.out/(tool+'.out')).open('wb') as log:
  r=subprocess.run([str(path),'-threads','1',*args,'arrakis_basin'],cwd=a.out,stdout=log,stderr=subprocess.STDOUT)
 if r.returncode:raise SystemExit(tool+' failed '+str(r.returncode))
print('compiled BSP',sha(a.out/'arrakis_basin.bsp'))
