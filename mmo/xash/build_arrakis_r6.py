#!/usr/bin/env python3
'''Original distant terrain silhouettes for native Arrakis R6. All previous
physical brushes, detail, materials, lights, sky & layout remain exact.
Adds only no-clip convex triangular terrain in the inaccessible sand field on
far side of parapet. No modifications to playable flank rock collision.
'''
import argparse,hashlib,json,math,shutil,subprocess
from pathlib import Path
from collections import Counter
from build_arrakis_r3 import tri_prism

BASE_MAP_SHA='9b5ab9875c26bc66a477665eb44c6b4294616c89389e1c52d289148a37cf0a31'
BASE_WAD_SHA='aefc5b73c508af53e794b47200ef89d34579942497ff7c7a3cffad51a90e5402'

def ridge_mesh(rows,name,mat,scale):
 '''Connected warped row strips. Shared vertices quantized by existing native point();
 derive subdivision on distance so no long rectangular visible block faces.'''
 count=0;out=[];allpoints=[]
 for row in rows:allpoints.extend(row)
 assert all(-44.8<=x<=44.8 and -61.85<=z<=-30.5 and .01<=y<=20 for x,z,y in allpoints)
 for i in range(len(rows)-1):
  assert len(rows[i])==len(rows[i+1]);a,b=rows[i:i+2]
  for j in range(len(a)-1):
   p,q,r,s=a[j],a[j+1],b[j],b[j+1]
   tris=([p,q,r],[q,s,r]) if (i+j)%2==0 else ([p,q,s],[p,s,r])
   for tri in tris:
    out.append(tri_prism(tri,-.04,mat).replace(f'{mat} 0 0 0 4 4',f'{mat} 0 0 0 {scale} {scale}'));count+=1
 return out,dict(region=name,material=mat,triangles=count,points=len(allpoints),worldBounds=[[min(v[i] for v in allpoints),max(v[i] for v in allpoints)] for i in range(3)])

def macro():
 # Rear silhouette: asymmetry and a broad trough preserve the worm crest.
 # 3 rows of warped vertices create a rounded forward shoulder, narrower
 # crest, then back taper into the sky wall; all physically beyond barrier.
 xs=[-44.5,-41,-37,-33,-29,-24,-19,-14,-9,-4,1,6,11,16,21,26,31,36,40,44.5]
 high=[9,12.4,14.6,13.2,2.2,.25,.25,2.2,7.3,6.6,7.4,8.0,9.3,10.7,9.8,12.8,14.5,12.3,13.5,11.0]
 # A wide low wind-cut saddle at x[-29,-14] leaves the exact original
 # early worm emergence native geometry visible; V1 failed 21 surface and
 # 9 old-clear ray samples there. Keep high ground at z<-60.3; front shoulder stays low and intersects
 # existing base dunes naturally. Back row beyond crest, closes geometry.
 rows=[]
 for k in range(4):
  row=[]
  for i,(x,h) in enumerate(zip(xs,high)):
   wave=math.sin(i*1.63)*.28
   z=[-58.3,-59.6,-60.65,-61.75][k]+wave*[.8,.65,.25,.15][k]
   y=[.25,h*.43,h,max(.2,h*.75)][k]
   row.append((x,z,y))
  rows.append(row)
 a,pa=ridge_mesh(rows,'distant asymmetric dune ridge','AR_SAND','1.65')
 # West escarpment: near silhouette runs along far edge, alternating shallow
 # geologic strata facets; central negative space around actual worm remains.
 # Connected low sloping faces avoid stair blocks, rock slopes retreat to sky.
 def side(sign):
  zs=[-31.0,-33.5,-36.8,-39.9,-43.1,-46.5,-50.5,-54.4,-57.7]
  foot=[43.3,40.5,38.2,39.6,36.8,37.9,39.8,41.5,43.5]
  highs=[2.5,4.7,7.8,8.8,11.1,10.4,8.1,6.6,4.1] if sign<0 else [2.4,5.1,6.9,9.4,10.8,9.5,8.3,6.2,4.1]
  rows=[]
  for k in range(4):
   row=[]
   for i,(z,x,h) in enumerate(zip(zs,foot,highs)):
    xx=[x,min(44.0,x+1.6),min(44.3,x+3.0),44.65][k];y=[.25,h*.48,h,h*.66][k]
    row.append((sign*xx,z,y))
   rows.append(row)
  return ridge_mesh(rows,('west' if sign<0 else 'east')+' wind-cut escarpment','AR_ROCK','.70')
 b,pb=side(-1);c,pc=side(1)
 return a+b+c,[pa,pb,pc]

def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True,help='Exact R5 generated native source directory');p.add_argument('--output',type=Path,required=True);p.add_argument('--tools',type=Path);a=p.parse_args();a.output.mkdir(exist_ok=True,parents=True)
 old=a.base/'arrakis_basin.map';raw=old.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASE_MAP_SHA;assert hashlib.sha256((a.base/'arrakis.wad').read_bytes()).hexdigest()==BASE_WAD_SHA
 detail,regions=macro();s=raw.decode('ascii');needle='\n}\n{\n"classname" "info_player_start"';assert s.count(needle)==1
 s=s.replace(needle,'\n'+'\n'.join(detail)+needle);(a.output/'arrakis_basin.map').write_text(s,encoding='ascii');shutil.copy2(a.base/'baseline-world.map',a.output/'baseline-world.map');shutil.copy2(a.base/'arrakis.wad',a.output/'arrakis.wad')
 counts=json.loads((a.base/'source-counts.json').read_text());counts.update(priorDetailBrushes=counts['detailBrushes'],detailBrushes=counts['detailBrushes']+len(detail),newMacroBrushes=len(detail),macroRegions=regions,scope='Original distant terrain no-clip macro silhouettes only; exact prior physical brush planes, material/light/sky/layout and detail. Native art actual pending.');(a.output/'source-counts.json').write_text(json.dumps(counts,indent=2)+'\n');print('R6 source',len(detail),regions)
 if a.tools:
  for tool,args in [('hlcsg',['-wadinclude','arrakis.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
   with (a.output/(tool+'.out')).open('wb') as log:subprocess.run([str((a.tools/tool).resolve()),'-threads','2',*args,'arrakis_basin.map'],cwd=a.output,stdout=log,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':main()
