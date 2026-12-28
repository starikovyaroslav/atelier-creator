"""Independent exact native donor/candidate skin geometry and all-frame contact audit.
Uses prior Studio decoder; Blender BVH pair test excludes only triangles sharing a source vertex."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from skin_r41 import *
from mathutils.bvhtree import BVHTree
import numpy as np,struct,json,collections,os
R=Path.cwd();D=Path(__import__('os').environ.get('R41_BASE_DIST','/tmp/hive-r40-dot/hive-shift-v79-r40-vox-console-checked-dist'));P=D/'xash/worlds/hive/epilogue/r37b';A=json.loads((P/'manifest.json').read_text());B=json.loads((R/'native/manifest.json').read_text());out={}
for role in ['sigma']:
 e=next(x for x in B['models'] if x['role']==role);o=next(x for x in A['models'] if x['style']==e['sourceStyle']);old=Model(D,o['sourceStyle'],{**o,'path':str(P/o['file'])});new=Model(D,o['sourceStyle'],{**e,'path':str(R/'native'/e['file'])});assert old.names==new.names and np.array_equal(old.rest,new.rest) and np.array_equal(old.scales,new.scales) and np.array_equal(old.inverse,new.inverse) and np.array_equal(old.w,new.w) and np.array_equal(old.ids,new.ids) and all(np.array_equal(a,b) for a,b in zip(old.tracks,new.tracks));delta=np.linalg.norm(new.v[:,:3]-old.v[:,:3],axis=1)/36
 W=R/'work'/role;mp=json.loads((W/'mapping.json').read_text());tri=[];src=[];parts=[];u=0;buf=old.b;I=lambda p:struct.unpack_from('<i',buf,p)[0]
 for r in mp['parts']:
  ds=np.load(W/f"part{r['part']}-map.npz");near=ds['nearest'];p=r['commandOffset'];n=r['vertices']
  while True:
   count=struct.unpack_from('<h',buf,p)[0];p+=2
   if not count:break
   a=np.array([struct.unpack_from('<4h',buf,p+k*8) for k in range(abs(count))]);p+=abs(count)*8
   for k in range(2,len(a)):
    q=a[[0,k-1,k] if count<0 else [k-2,k-1,k],0];tri.append(q+u);src.append(near[q]);parts.append(r['name'])
  u+=n
 tri=np.array(tri);src=np.array(src);assert u==len(old.v);changed=np.flatnonzero((delta[tri]>1e-8).any(1));alltri=tri.tolist();ctri=tri[changed].tolist();sourceSets=[set(t) for t in src.tolist()];sourceParts=np.array(parts)
 def pairs(v):
  vl=v.tolist();a=BVHTree.FromPolygons(vl,ctri,all_triangles=True);b=BVHTree.FromPolygons(vl,alltri,all_triangles=True);return {tuple(sorted((int(changed[i]),j))) for i,j in a.overlap(b) if not sourceSets[int(changed[i])]&sourceSets[j]}
 stats=[];allNew=[];unsafe=set();overall=collections.Counter();maxrad=0;maxtop=0;maxfoot=0;footids=np.flatnonzero((old.v[:,2]/36)<.12);assert (delta[footids]==0).all()
 for seq,a in enumerate(old.tracks):
  if os.environ.get('R41_ACTIVE_ONLY')=='1' and seq not in (0,13):continue
  u=np.linspace(0,1,2*len(a)-1);top=-1e9;low=1e9;rad=0;maxdelta=0;maxpairs=0;newPairs=[];oldTotal=0;newTotal=0
  for i in range(0,len(u),8):
   M=old.pose(seq,u[i:i+8]);V0=old.skin(M);V1=new.skin(M);assert np.isfinite(V1).all();assert np.array_equal(V0[:,footids],V1[:,footids]);maxdelta=max(maxdelta,float(np.linalg.norm(V1-V0,axis=2).max()));top=max(top,float(V1[:,:,2].max()));low=min(low,float(V1[:,:,2].min()));rad=max(rad,float(np.linalg.norm(V1[:,:,:2],axis=2).max()))
   for j,(v0,v1) in enumerate(zip(V0,V1)):
    p0=pairs(v0);p1=pairs(v1);oldTotal+=len(p0);newTotal+=len(p1);diff=p1-p0;maxpairs=max(maxpairs,len(diff))
    if diff:
     for a1,b1 in sorted(diff):
      overall[tuple(sorted((sourceParts[a1],sourceParts[b1])))]+=1
      for ti in (a1,b1):
       unsafe.update(int(v) for v,n in zip(src[ti],tri[ti]) if delta[n]>1e-8)
     newPairs.append(dict(sample=i+j,pairs=len(diff),examples=[dict(a=int(a1),b=int(b1),partA=parts[a1],partB=parts[b1],centerA=v1[tri[a1]].mean(0).tolist(),centerB=v1[tri[b1]].mean(0).tolist()) for a1,b1 in sorted(diff)[:8]]))
  stats.append(dict(seq=seq,samples=len(u),low=low,top=top,radius=rad,maxVertexDeltaMM=maxdelta*1000,oldIntersectPairSamples=oldTotal,newIntersectPairSamples=newTotal,newPairSampleFrames=len(newPairs),maxNewPairsPerSample=maxpairs,newPairExamples=newPairs[:5]));allNew.extend([(seq,x) for x in newPairs]);print(role,seq,len(u),'new frames',len(newPairs),'max',maxpairs,'rad',round(rad,3),flush=True)
  if seq in [0,13]:maxrad=max(maxrad,rad);maxtop=max(maxtop,top)
 out[role]=dict(sourceSHA=o['sha'],candidateSHA=e['sha'],rigAndAll17TracksExact=True,vertices=len(old.v),triangles=len(tri),changedTriangles=len(changed),footVerticesExact=len(footids),activeRadius=maxrad,activeTop=maxtop,activeBoundsPass=maxrad<=.48 and maxtop<=1.90,allSequencePoseStats=stats,newIntersectionFrames=len(allNew),newIntersectionTypes=[dict(partA=k[0],partB=k[1],samples=v) for k,v in overall.items()],newPairDetail=allNew[:80],unsafeSourceVertices=sorted(unsafe));(R/'proof'/('native-pose-active-diagnostic.json' if os.environ.get('R41_ACTIVE_ONLY')=='1' else 'native-pose-gate.json')).write_text(json.dumps(out,indent=2)+'\n');print(role,'overall',overall,flush=True)
assert all(x['activeBoundsPass'] and x['newIntersectionFrames']==0 for x in out.values())
