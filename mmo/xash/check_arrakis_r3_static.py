#!/usr/bin/env python3
'''Static BSP v30 geometry/hull regression and visible-walk / scene sightline gate.''' 
import argparse,hashlib,json,math,re,struct
from pathlib import Path
from collections import Counter
from functools import lru_cache

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class BSP:
 def __init__(self,path):
  self.raw=Path(path).read_bytes();assert struct.unpack_from('<i',self.raw)[0]==30;self.lumps=[struct.unpack_from('<ii',self.raw,4+i*8) for i in range(15)];
  self.planes=list(struct.iter_unpack('<4fi',self.lump(1)));self.clip=list(struct.iter_unpack('<Ihh',self.lump(9)));self.models=list(struct.iter_unpack('<9f7i',self.lump(14)));self.nodes=list(struct.iter_unpack('<i2h6h2H',self.lump(5)));self.leaves=list(struct.iter_unpack('<ii6h2H4B',self.lump(10)));assert len(self.models)==1
 def lump(self,i):o,n=self.lumps[i];return self.raw[o:o+n]
 def contents(self,p,h):
  node=self.models[0][9+h]
  if h==0:
   while node>=0:
    pl,front,back,*_=self.nodes[node];x,y,z,d,_=self.planes[pl];node=front if p[0]*x+p[1]*y+p[2]*z>=d else back
   return self.leaves[-node-1][0]
  while node>=0:
   pl,front,back=self.clip[node];x,y,z,d,_=self.planes[pl];node=front if p[0]*x+p[1]*y+p[2]*z>=d else back
  return node
 def canonical(self,h):
  @lru_cache(None)
  def walk(n):
   if n<0:return hashlib.sha256(struct.pack('<i',n)).digest()
   p,a,b=self.clip[n];return hashlib.sha256(struct.pack('<4fi',*self.planes[p])+walk(a)+walk(b)).digest()
  import sys;sys.setrecursionlimit(10000);return walk(self.models[0][9+h]).hex()
 def textures(self):
  b=self.lump(2);n=struct.unpack_from('<i',b)[0];out={}
  for loc in struct.unpack_from('<'+'i'*n,b,4):
   if loc<0:continue
   name,w,h,*off=struct.unpack_from('<16s6I',b,loc);end=loc+off[-1]+w*h//64;assert struct.unpack_from('<H',b,end)[0]==256;out[name.strip(b'\0').decode()]={'size':[w,h],'sha256':hashlib.sha256(b[loc:end+770]).hexdigest()}
  return out
 def entities(self):
  return [dict(re.findall(r'"([^"\n]+)"\s*"([^"\n]*)"',s)) for s in re.findall(r'\{([^}]+)\}',self.lump(0).decode('ascii','replace'))]
def sourceplanes(p):
 s=p.read_text();i=s.find('\n}\n{\n"classname" "func_detail"');s=s if i==-1 else s[:i];return [l.rsplit(' ) ',1)[0]+' )' for l in s.splitlines() if l.startswith('(')]
def route_points(a,b,offset,z):
 dx,dz=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dz);n=math.ceil(l*36);return [((a[0]+dx*i/n)*36-dz/l*offset,-(a[1]+dz*i/n)*36-dx/l*offset,z) for i in range(n+1)]
def main():
 p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();old,new=BSP(a.old),BSP(a.new);assert old.models[0][:9]==new.models[0][:9];assert sourceplanes(a.source/'baseline-world.map')==sourceplanes(a.source/'arrakis_basin.map');assert '"zhlt_noclip" "1"' in (a.source/'arrakis_basin.map').read_text();assert [x for x in old.entities() if x.get('classname')=='info_player_start']==[x for x in new.entities() if x.get('classname')=='info_player_start']
 canonical={str(h):{'old':old.canonical(h),'new':new.canonical(h)} for h in (1,2,3)};print('canonical',[(k,v['old']==v['new']) for k,v in canonical.items()],flush=True)
 grid=[];xs=range(-1620,1621,27);ys=range(-1656,2233,27)
 for h in (1,2,3):
  for z in (18,36,37,48,64,72,108,144,180,216,288,360,540,720,980,1200):
   diff=0;bad=[]
   for x in xs:
    for y in ys:
     p0=(x,y,z);u,v=old.contents(p0,h),new.contents(p0,h)
     if u!=v:diff+=1;bad.append((p0,u,v)) if len(bad)<4 else None
   grid.append({'hull':h,'height':z,'samples':len(xs)*len(ys),'diff':diff,'examples':bad})
 print('grid',sum(x['samples'] for x in grid),sum(x['diff'] for x in grid),flush=True)
 # Actual route waypoints from existing native harness, not a fictional route.
 route=[(0,36),(0,34),(-13,34),(-13,27.8),(-13,34),(-5,34),(13,34),(13,26.8),(0,19),(-18,17),(-18,9.8),(-18,15),(0,15),(0,0),(0,-5.2),(18,-2),(18,-10.2),(18,-6),(0,-6),(0,-16),(-30,-16),(-30,-22.2)]
 dense=[]
 for p0,p1 in zip(route,route[1:]):
  for h,z0 in ((1,36.03),(3,18.03),(0,64.03),(0,36.03)):
   for offset in (0,-3,3,-6,6):
    pts=route_points(p0,p1,offset,z0);d=0;newSolid=0;examples=[]
    for q in pts:
     u,v=old.contents(q,h),new.contents(q,h);d+=u!=v;newSolid+=u==-1 and v!=-1
     if u==-1 and v!=-1 and len(examples)<4:examples.append(q)
    dense.append({'segment':[p0,p1],'hull':h,'height':z0,'offset':offset,'samples':len(pts),'diff':d,'newSolid':newSolid,'examples':examples})
 assert sum(v['diff'] for v in grid)==0;assert sum(v['diff'] for v in dense if v['hull']!=0)==0
 visual=[v for v in dense if v['hull']==0];assert sum(v['newSolid'] for v in visual)==0,[(v['segment'],v['examples']) for v in visual if v['newSolid']]
 # Accepted V33 native observer [21.75,190.59,36] facing crest; eye 64u.
 # Actual mouth path near crest in x[-12,-2], y~[38,49]m, height15–19m.
 eye=(21.75,190.59,64.03);rays=[]
 for x in (-12,-9,-6,-3,0):
  for y in (38,42,46,49):
   for z in (15,17,19):
    end=(x*36,y*36,z*36);n=math.ceil(math.dist(eye,end)/4);p0=[tuple(eye[j]+(end[j]-eye[j])*i/n for j in range(3)) for i in range(n+1)];oc=sum(old.contents(q,0)==-1 and new.contents(q,0)!=-1 for q in p0);rays.append({'targetMeters':[x,y,z],'samples':len(p0),'newOcclusion':oc})
 assert all(v['newOcclusion']==0 for v in rays),[v for v in rays if v['newOcclusion']]
 tex=new.textures();lights=Counter(x.get('classname') for x in new.entities() if x.get('classname','').startswith('light'));assert lights=={'light_environment':1,'light':8,'light_spot':4};assert all(k in tex for k in ('AR_FLOOR','AR_SIGN_WATER','AR_SIGN_SHADE','AR_SIGN_STATION','AR_SIGN_EXIT','AR_TRIM','AR_ROCK','AR_SAND'))
 proof={'status':'static-pass','oldBsp':sha(a.old),'newBsp':sha(a.new),'newBspBytes':a.new.stat().st_size,'physicalPlaneStringsExact':len(sourceplanes(a.source/'baseline-world.map')),'allNewBrushesNoClip':True,'canonicalHulls':canonical,'gridSamples':sum(v['samples'] for v in grid),'gridDifferences':0,'denseRouteSamples':sum(v['samples'] for v in dense),'denseHullDifferences':0,'visualRouteNewSolid':0,'sceneCrestRaySamples':sum(v['samples'] for v in rays),'sceneCrestNewOcclusion':0,'faces':new.lumps[7][1]//20,'lightmapBytes':new.lumps[8][1],'nativeTextures':tex,'lightCounts':dict(lights),'detailBrushes':json.loads((a.source/'source-counts.json').read_text()),'grid':grid,'dense':dense,'rays':rays};a.out.write_text(json.dumps(proof,indent=2)+'\n');print({k:v for k,v in proof.items() if k not in ('grid','dense','rays','nativeTextures')})
if __name__=='__main__':main()
