"""Read-only audit of exact V54 Shift playable route geometry and native lights."""
import pathlib,struct,json,hashlib,collections
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
p=ROOT/'arrakis-r13/smooth-v4/hive-shift-v54-arrakis-r12-r13-checked-dist/xash/shift/hive_shift_vii_art.bsp'
raw=p.read_bytes();L=lambda i:raw[(q:=struct.unpack_from('<ii',raw,4+i*8))[0]:q[0]+q[1]]
planes=list(struct.iter_unpack('<4fi',L(1)));nodes=list(struct.iter_unpack('<i2h6h2H',L(5)));clip=list(struct.iter_unpack('<Ihh',L(9)));leaves=list(struct.iter_unpack('<ii6h2H4B',L(10)));models=list(struct.iter_unpack('<9f7i',L(14)))
def contents(p,h=0):
 n=models[0][9+h];t=nodes if h==0 else clip
 for _ in range(len(t)+1):
  if n<0:return n if h else leaves[-n-1][0]
  pl,a,b,*_=t[n];x,y,z,d,_=planes[pl];n=a if p[0]*x+p[1]*y+p[2]*z>=d else b
 raise RuntimeError('cycle')
def seg(values):
 groups=[]
 for i,c in enumerate(values):
  if not groups or groups[-1][-1]!=c:groups.append([i,i,c])
  else:groups[-1][1]=i
 return groups
route=[];rows=[]
for z in [23,20,16,12,9,6,3,0,-3.5,-5.4,-7]:
 y=round(-36*z)
 for x in [7.5,9,11.5,14,16.5,17.4]:
  px=round(x*36);bands=seg([contents((px,y,h)) for h in range(0,216,3)])
  rows.append(dict(worldX=x,worldZ=z,visualVBandsNative=[[3*a,3*b,c] for a,b,c in bands],nativePlayerAtGround=contents((px,y,36.03),1)))
 for w in [9,11.5,14,16.5]:
  px=round(w*36);route.append(dict(worldX=w,worldZ=z,standing=contents((px,y,36.03),1),crouch=contents((px,y,18.03),3)))
# Native light record, and asset counts; no guessed geometry.
import re
ents=[dict(re.findall(r'"([^"\n]+)"\s*"([^"\n]*)"',e)) for e in re.findall(r'\{([^}]+)\}',L(0).decode('ascii','replace'))]
lights=[e for e in ents if e.get('classname','').startswith('light')]
report=dict(status='read-only-not-gameplay',bspSha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),faces=len(L(7))//20,clipNodes=len(clip),models=len(models),nativeLights=collections.Counter(e['classname'] for e in lights),serviceSamples=rows,serviceGroundRoutes=route,lights=lights)
(ROOT/'hive-r14/native-shift-layout-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print('BSP',report['bspSha256'],'models',len(models),'lights',report['nativeLights'])
for z in [20,12,9,6,3,0,-3.5,-5.4]:
 print('worldZ',z,[(r['worldX'],r['visualVBandsNative'],r['nativePlayerAtGround']) for r in rows if r['worldZ']==z])
