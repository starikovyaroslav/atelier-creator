import struct,numpy as np,json,hashlib,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R.parent/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp'
b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()=='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0'
l=[struct.unpack_from('<ii',b,4+i*8) for i in range(15)];L=[b[a:a+z] for a,z in l]
v=np.frombuffer(L[3],'<f4').reshape(-1,3);e=np.frombuffer(L[12],'<u2').reshape(-1,2);s=np.frombuffer(L[13],'<i4');ti=list(struct.iter_unpack('<8f2i',L[6]));T=L[2];n=struct.unpack_from('<i',T)[0];offs=struct.unpack_from('<'+'i'*n,T,4);tex=[T[o:o+16].split(b'\0')[0].decode() if o>=0 else '' for o in offs]
planes=np.array(list(struct.iter_unpack('<4fi',L[1])),float);nodes=np.array([a[:3] for a in struct.iter_unpack('<i2h6h2H',L[5])],np.int32);clip=np.array(list(struct.iter_unpack('<Ihh',L[9])),np.int32);leaves=np.array(list(struct.iter_unpack('<ii6h2H4B',L[10])),np.int32)[:,0];models=list(struct.iter_unpack('<9f7i',L[14]))
def batch(q,h=0):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),models[0][9+h],np.int32);t=nodes if h==0 else clip
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=t[n[ix]];pl=planes[cur[:,0]];n[ix]=np.where((pl[:,:3]*q[ix]).sum(1)>=pl[:,3],cur[:,1],cur[:,2])
 return n if h else leaves[-n-1]
def seg(values):
 out=[]
 for i,c in enumerate(values):
  if not out or out[-1][-1]!=int(c):out.append([i,i,int(c)])
  else:out[-1][1]=i
 return out
records=[];counts=collections.Counter();areas=collections.Counter()
for i,row in enumerate(struct.iter_unpack('<Hhihh4Bi',L[7])):
 pl,side,first,num,tx,*_=row;ids=[e[abs(q),0 if q>=0 else 1] for q in s[first:first+num]];a=v[ids];mn=a.min(0);mx=a.max(0);c=a.mean(0);name=tex[ti[tx][8]]
 if mn[0]>-250 or mx[0]<-648 or mn[1]>277 or mx[1]<-865:continue
 normal=planes[pl,:3]*(-1 if side else 1);area=sum(np.linalg.norm(np.cross(a[k]-a[0],a[k+1]-a[0]))/2 for k in range(1,len(a)-1))/1296
 if area<.005:continue
 kind='horizontal+' if normal[2]>.98 else 'horizontal-' if normal[2]<-.98 else 'wall' if abs(normal[2])<.15 else 'other'
 counts[(kind,name)]+=1;areas[(kind,name)]+=area
 records.append(dict(face=i,texture=name,texinfo=tx,kind=kind,normal=normal.tolist(),mn=mn.tolist(),mx=mx.tolist(),center=c.tolist(),vertices=a.tolist(),uv=list(ti[tx]),areaM2=float(area)))
sections=[]
for z in [23,20,17.75,15,13,12.2,10,8.8,7,5,3,1.3,-1,-1.6,-4.8,-6.4,-7.1]:
 row=[]
 for x in [-17.95,-17.65,-17.3,-16.9,-16.45,-15,-13.5,-12,-10.3,-9,-7.7,-7.3]:
  hs=np.arange(0,577,3);q=np.array([[x*36,-z*36,h] for h in hs]);bands=seg(batch(q))
  row.append(dict(x=x,bands=[[a*3,c*3,d] for a,c,d in bands],ground=[int(batch([[x*36,-z*36,h]],1)[0]) for h in [36.03,144.03]]))
 sections.append(dict(z=z,rows=row))
summary=[dict(kind=k,texture=t,faces=n,areaM2=float(areas[(k,t)])) for (k,t),n in sorted(counts.items())]
report=dict(status='read-only exact V58 public archive audit',bspSha256=hashlib.sha256(b).hexdigest(),summary=summary,sections=sections,faces=records)
(R/'archive-source.json').write_text(json.dumps(report,indent=2)+'\n')
print('faces',len(records))
for q in sorted(summary,key=lambda r:-r['areaM2']):print(q)
for q in sections:
 print('z',q['z'],[(a['x'],a['bands'],a['ground']) for a in q['rows'] if a['x'] in [-17.65,-17.3,-16.9,-16.45,-15,-12,-10.3,-7.7]])
