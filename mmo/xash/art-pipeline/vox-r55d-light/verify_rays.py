import json,struct,pathlib,numpy as np,math
if not __debug__: raise RuntimeError('Run exact R55d verifier without Python -O')
import sys,hashlib
D=pathlib.Path(sys.argv[2]);q=json.loads(pathlib.Path(sys.argv[3]).read_text());r=pathlib.Path(sys.argv[1]).read_bytes();assert hashlib.sha256(r).hexdigest()=='d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4' and q['bspSHA']==hashlib.sha256(r).hexdigest();get=lambda d,i:d[slice(*((lambda o,n:(o,o+n))(*struct.unpack_from('<ii',d,4+8*i))))];planes=list(struct.iter_unpack('<4fi',get(r,1)));verts=np.array(list(struct.iter_unpack('<3f',get(r,3))));faces=list(struct.iter_unpack('<HhiHH4Bi',get(r,7)));edges=list(struct.iter_unpack('<2H',get(r,12)));se=[x[0]for x in struct.iter_unpack('<i',get(r,13))];tri=[];polys=[];F=[]
for arm in ['C1','T1']:
 a=(D/f'light-diff-{arm}/hive_vox.bsp').read_bytes();assert hashlib.sha256(a).hexdigest()==('d48f9440cab4b08971fea28216896f4c776aae0ffb86b62af8ec6653e2c9eac1' if arm=='C1' else 'f96a437c62fe33f3742670a3eabca061335e46b51b1397b8108f22a5fef37684');f=get(a,7);l=get(a,8);v=bytearray(185427)
 for z in q['faces']:
  o=z['lightofs'];n=z['size'];s=struct.unpack_from('<i',f,z['face']*20+16)[0];v[o:o+n]=l[s:s+n]
 F.append(np.frombuffer(v,dtype='uint8').astype(int).reshape(-1,3))
C,T=F
for face in faces:
 pts=verts[[edges[abs(x)][0 if x>=0 else 1]for x in se[face[2]:face[2]+face[3]]]];polys.append(pts)
 for i in range(1,len(pts)-1):
  a,b,c=pts[0],pts[i],pts[i+1]
  if np.linalg.norm(np.cross(b-a,c-a))>1e-8:tri.append((a,b,c))
tri=np.array(tri);A=tri[:,0];E1=tri[:,1]-A;E2=tri[:,2]-A;src=np.array([[-432,211,113],[0,643,218]],float);COL=np.array([[199,226,191],[199,226,191]],float);TCOL=np.array([[199,150,90],[80,226,191]],float)
def blocked(p,d,dmax):
 h=np.cross(d,E2);det=np.einsum('ij,ij->i',E1,h);valid=np.abs(det)>1e-9;inv=np.zeros_like(det);inv[valid]=1/det[valid];s=p-A;u=inv*np.einsum('ij,ij->i',s,h);v=inv*np.einsum('ij,j->i',np.cross(s,E1),d);t=inv*np.einsum('ij,ij->i',E2,np.cross(s,E1));return bool(np.any(valid&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1.00000001)&(t>1e-5)&(t<dmax-1e-5)))
def sam(i,x,y):
 f=faces[i];p=planes[f[0]];assert p[:3]==(0,0,1) and f[1]==0;z=p[3];info=q['faces'][i];s0,t0=info['mins'];ix=round((x-s0)/16);iy=round((-y-t0)/16);w,h=info['samples'];assert 0<=ix<w and 0<=iy<h;index=iy*w+ix;ofs=info['lightofs']//3+index;poly=polys[i][:,:2];Cp=[];Tp=[];bl=0;active=0
 for sx in (-4,4):
  for sy in (-4,4):
   xy=np.array([x+sx,y+sy]);ed=np.roll(poly,-1,axis=0)-poly;v=xy-poly;side=ed[:,0]*v[:,1]-ed[:,1]*v[:,0];assert all(side>=-1e-6)or all(side<=1e-6)
   start=np.array([*xy,z+1.]);cc=np.ones(3)*2;tt=cc.copy()
   for s,a,b in zip(src,COL,TCOL):
    p=s-start;d=np.linalg.norm(p);dr=p/d
    if d>=240 or dr[2]<0:continue
    active+=1
    if blocked(start,dr,d):bl+=1;continue
    add=(240-d)*(.5+.5*dr[2])*.5/255;cc+=a*add;tt+=b*add
   Cp.append(cc);Tp.append(tt)
 ca=np.mean(Cp,axis=0);ta=np.mean(Tp,axis=0);return {'face':i,'xyz':[x,y,z],'C':C[ofs].tolist(),'T':T[ofs].tolist(),'delta':(T[ofs]-C[ofs]).tolist(),'predC':ca.round(3).tolist(),'predT':ta.round(3).tolist(),'predDelta':(ta-ca).round(3).tolist(),'blocked':bl,'active':active}
R=[sam(*args)for args in [(273,-432,160),(273,-480,160),(273,-432,96),(105,0,640),(105,0,560),(105,128,640),(290,-368,288),(33,-16,624)]];assert all(max(abs(np.array(z['predDelta'])-z['delta']))<1 for z in R);assert all(z['blocked']==4 and z['C']==z['T']==[2,2,2]for z in R[-2:]);
# Exact narrow face398 is axis-aligned x=-261 (normal -x), y196..199,z270..276.
assert np.min(polys[398],axis=0).tolist()==[-261,196,270] and np.max(polys[398],axis=0).tolist()==[-261,199,276];assert faces[398][1]==1 and planes[faces[398][0]][:3]==(1,0,0);rows=[];bspnodes=list(struct.iter_unpack('<i2h6h2H',get(r,5)));leaves=list(struct.iter_unpack('<ii6h2H4B',get(r,10)));head=struct.unpack_from('<9f7i',get(r,14))[9]
def contents(p):
 i=head
 while i>=0:
  n=bspnodes[i];pl=planes[n[0]];i=n[1 if np.dot(p,pl[:3])>=pl[3] else 2]
 return leaves[-i-1][0]
for k,y0 in enumerate([192,208]):
 cc=[];tt=[];detail=[]
 for y in [y0-4,y0+4]:
  for z in [284,292]:
   yy=max(196,min(199,y));zz=max(270,min(276,z));snap=math.hypot(y-yy,z-zz);valid=snap<=16;p=np.array([-262.,yy,zz]);v=src[0]-p;d=np.linalg.norm(v);dirt=blocked(p,v/d,d);gain=max(0,240-d)*(.5+.5*np.dot(v/d,[-1,0,0]))*.5/255;c=COL[0]*gain+2;t=TCOL[0]*gain+2
   if valid:assert d<240 and not dirt and contents(p)==-1;cc.append(c);tt.append(t)
   detail.append({'nominalYZ':[y,z],'snapDistance':snap,'withinOneLuxel':valid,'snappedXYZ':p.tolist(),'distanceToSource':float(d),'occluded':dirt,'contents':contents(p)})
 ai=q['faces'][398]['lightofs']//3+k;pc=np.mean(cc,axis=0).astype(int).tolist();pt=np.mean(tt,axis=0).astype(int).tolist();assert pc==C[ai].tolist() and pt==T[ai].tolist();rows.append({'face':398,'sample':k,'actualC':C[ai].tolist(),'actualT':T[ai].tolist(),'predC':pc,'predT':pt,'validSupersamples':len(cc),'details':detail})
print(json.dumps({'triangles':len(tri),'openAndBlocked':R,'borderSnapProof':rows,'sourceRule':'CalcPoints starts -0.25/step.5 LM, plane+1; CalcPointNormal snap <=1 luxel, farther invalid; narrow rectangular face exact planar clamp and empty BSP, independent rays. Exact output match, no instrumentation of tool.'},indent=2))
