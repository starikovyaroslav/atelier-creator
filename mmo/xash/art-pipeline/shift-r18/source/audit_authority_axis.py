import struct,numpy as np,json,hashlib,collections
from pathlib import Path
p=Path('hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp')
b=p.read_bytes();l=[struct.unpack_from('<ii',b,4+i*8) for i in range(15)];L=[b[a:a+z] for a,z in l];v=np.frombuffer(L[3],'<f4').reshape(-1,3);e=np.frombuffer(L[12],'<u2').reshape(-1,2);s=np.frombuffer(L[13],'<i4');ti=list(struct.iter_unpack('<8f2i',L[6]));T=L[2];n=struct.unpack_from('<i',T)[0];offs=struct.unpack_from('<'+'i'*n,T,4);tex=[T[o:o+16].split(b'\0')[0].decode() if o>=0 else '' for o in offs]
planes=list(struct.iter_unpack('<4fi',L[1]));nodes=list(struct.iter_unpack('<i2h6h2H',L[5]));clip=list(struct.iter_unpack('<Ihh',L[9]));leaves=list(struct.iter_unpack('<ii6h2B',b'')) if False else list(struct.iter_unpack('<ii6h2H4B',L[10]));models=list(struct.iter_unpack('<9f7i',L[14]))
def contents(p,h=0):
 node=models[0][9+h];tree=nodes if h==0 else clip
 for i in range(len(tree)+1):
  if node<0:return node if h else leaves[-node-1][0]
  pl,a,c,*_=tree[node];x,y,z,d,_=planes[pl];node=a if p[0]*x+p[1]*y+p[2]*z>=d else c
 raise RuntimeError('cycle')
def seg(values):
 out=[]
 for i,c in enumerate(values):
  if not out or out[-1][-1]!=c:out.append([i,i,c])
  else:out[-1][1]=i
 return out
records=[];counts=collections.Counter();areas=collections.Counter();all_counts=collections.Counter()
for i,row in enumerate(struct.iter_unpack('<Hhihh4Bi',L[7])):
 pl,side,first,num,tx,*_=row;ids=[e[abs(q),0 if q>=0 else 1] for q in s[first:first+num]];a=v[ids];mn=a.min(0);mx=a.max(0);c=a.mean(0);name=tex[ti[tx][8]]
 all_counts[name]+=1
 # complete main axis envelope with small native shoulder band: x±7.3m,z−7.7..27.3m
 if mn[0]>263 or mx[0]<-263 or mn[1]>277 or mx[1]<-983:continue
 normal=np.array(planes[pl][:3])*(-1 if side else 1); area=sum(np.linalg.norm(np.cross(a[k]-a[0],a[k+1]-a[0]))/2 for k in range(1,len(a)-1))/1296
 if area<.005:continue
 kind='floor' if normal[2]>.98 and mx[2]<20 else 'ceiling' if normal[2]<-.9 and mn[2]>150 else 'wall' if abs(normal[2])<.15 else 'other'
 counts[(kind,name)]+=1;areas[(kind,name)]+=area
 records.append(dict(face=i,texture=name,texinfo=tx,kind=kind,normal=normal.tolist(),mn=mn.tolist(),mx=mx.tolist(),center=c.tolist(),vertices=a.tolist(),uv=list(ti[tx]),areaM2=float(area)))
section=[]
for z in [24,21,19.1,18,15,12,11.8,10,9,7,5,3.2,2,0,-3,-6,-7.1]:
 row=[]
 for x in [-7.0,-6.6,-6.1,-5.8,-5,-4,-3,-2,0,2,3,4,5,5.8,6.1,6.6,7]:
  bands=seg([contents((x*36,-z*36,h)) for h in range(0,600,6)])
  row.append(dict(x=x,bands=[[a*6,b*6,c] for a,b,c in bands],stand=contents((x*36,-z*36,36.03),1),duck=contents((x*36,-z*36,18.03),3)))
 section.append(dict(z=z,rows=row))
report=dict(status='read-only exact V58 authority-axis audit',bspSha256=hashlib.sha256(b).hexdigest(),textureSummary=[dict(kind=k,texture=t,faces=v,areaM2=float(areas[(k,t)])) for (k,t),v in sorted(counts.items())],allTextureCounts=dict(all_counts),sections=section,faces=records)
Path('hive-r18/authority-axis-source.json').write_text(json.dumps(report,indent=2)+'\n')
print('BSP',report['bspSha256'],'selected faces',len(records))
for r in sorted(report['textureSummary'],key=lambda r:-r['areaM2']):print(r)
for r in section:
 print('z',r['z'],[(x['x'],x['bands']) for x in r['rows'] if x['x'] in [-6.6,-6.1,-5,-3,0,3,5,6.1,6.6]])
