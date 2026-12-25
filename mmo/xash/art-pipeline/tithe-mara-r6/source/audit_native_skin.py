"""Offline byte-exact IDST v10 weighted skin diagnostic. Reimplement only
pinned Xash 7c58854 R_StudioCalcBones, quaternion interpolation, poseToBone,
and contiguous weighted R_StudioComputeSkinMatrix. Does not launch game.
"""
import struct,math,json,sys,hashlib
from pathlib import Path
import numpy as np
def quat(a):
 sr,sp,sy=np.sin(np.array(a)*.5);cr,cp,cy=np.cos(np.array(a)*.5)
 return np.array([sr*cp*cy-cr*sp*sy,cr*sp*cy+sr*cp*sy,cr*cp*sy-sr*sp*cy,cr*cp*cy+sr*sp*sy])
def slerp(a,b,t):
 dot=float(a@b)
 if dot<0:b=-b;dot=-dot
 dot=max(-1,min(1,dot))
 if 1-dot<1e-6:return a*(1-t)+b*t
 om=math.acos(dot);return (math.sin((1-t)*om)*a+math.sin(t*om)*b)/math.sin(om)
def mat(q,pos):
 x,y,z,w=q
 return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y,pos[0]],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x,pos[1]],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y,pos[2]],[0,0,0,1.]],float)
class Mdl:
 def __init__(self,path):
  self.path=path;self.b=b=path.read_bytes();self.i=lambda o:struct.unpack_from('<i',b,o)[0];self.f=lambda o,n:np.array(struct.unpack_from('<'+'f'*n,b,o),float);self.name=lambda o,n=32:b[o:o+n].split(b'\0')[0].decode('utf8','replace')
  i=self.i;f=self.f;name=self.name
  assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b) and i(136)&0xc0000000==0xc0000000
  self.n=i(140);self.bones=[];base=i(144)
  for j in range(self.n):
   q=base+112*j;info=base+112*self.n+128*j;inv=np.eye(4);inv[:3,:]=f(info,12).reshape(3,4)
   self.bones.append(dict(name=name(q),parent=i(q+32),value=f(q+64,6),scale=f(q+88,6),pose=inv))
  self.seqs=[]
  for j in range(i(164)):
   q=i(168)+176*j;self.seqs.append(dict(name=name(q),frames=i(q+56),fps=float(f(q+32,1)[0]),flags=i(q+36),anim=i(q+124),blends=i(q+120),group=i(q+156),motiontype=i(q+68),motionbone=i(q+72)))
  self.parts=[]
  for j in range(i(204)):
   q=i(208)+j*76
   for k in range(i(q+64)):
    m=i(q+72)+k*112;n=i(m+80);pos=np.frombuffer(b,'<f4',count=n*3,offset=i(m+88)).reshape(n,3).astype(float);w0=np.frombuffer(b,'u1',count=n*8,offset=i(m+104)).reshape(n,8);weights=w0[:,:4].astype(float)/255.;bones=w0[:,4:].view('i1').astype(int);assert np.allclose(weights.sum(1),1) and np.all((bones>=0)|(weights==0))
    tt=[];uv=[];skins=[]
    for k0 in range(i(m+72)):
     mesh=i(m+76)+k0*20;p0=i(mesh+4);skin=i(mesh+8)
     num=0
     while True:
      cnt=struct.unpack_from('<h',b,p0)[0];p0+=2
      if not cnt:break
      arr=np.frombuffer(b,'<i2',count=abs(cnt)*4,offset=p0).reshape(-1,4).astype(int);p0+=abs(cnt)*8
      assert np.all(arr[:,0]>=0) and np.all(arr[:,0]<n),(j,k,arr[:,0].min(),arr[:,0].max(),n)
      for r in range(2,len(arr)):
       ids=[0,r-1,r] if cnt<0 else ([r-2,r-1,r] if r%2==0 else [r-1,r-2,r]);tt.append(arr[ids,0]);uv.append(arr[ids,2:4]);skins.append(skin);num+=1
     assert num==i(mesh),(j,k,num,i(mesh))
    self.parts.append(dict(name=name(m,64),pos=pos,w=weights,idx=bones,tri=np.array(tt),uv=np.array(uv),skins=skins))
 def values(self,seq,frame):
  assert seq['group']==0 and seq['blends']==1
  frame=min(max(frame,0),seq['frames']-1.00001);k=int(frame);t=frame-k
  vals=[]
  for j,bone in enumerate(self.bones):
   p=seq['anim']+j*12;off=struct.unpack_from('<6H',self.b,p);v1=bone['value'].copy();v2=v1.copy()
   for c,o in enumerate(off):
    if not o:continue
    q=p+o;idx=k
    while True:
     val,total=self.b[q],self.b[q+1]
     assert 0<total and 0<val<=total,(seq,j,c,q,val,total)
     if idx<total:break
     idx-=total;q+=2*(val+1)
    if idx<val:
     a=struct.unpack_from('<h',self.b,q+2*(idx+1))[0]
     if idx+1<val:d=struct.unpack_from('<h',self.b,q+2*(idx+2))[0]
     elif idx+1<total:d=a
     else:d=struct.unpack_from('<h',self.b,q+2*(val+2))[0]
    else:
     a=struct.unpack_from('<h',self.b,q+2*val)[0]
     d=a if idx+1<total else struct.unpack_from('<h',self.b,q+2*(val+2))[0]
    v1[c]+=a*bone['scale'][c];v2[c]+=d*bone['scale'][c]
   pos=v1[:3]*(1-t)+v2[:3]*t;rot=slerp(quat(v1[3:]),quat(v2[3:]),t);vals.append((pos,rot))
  return vals
 def globals(self,vals):
  g=[]
  for b,(p,q) in zip(self.bones,vals):
   m=mat(q,p);g.append(m if b['parent']==-1 else g[b['parent']]@m)
  return np.stack(g)
 def skin(self,global_):
  wmat=np.stack([m@b['pose'] for m,b in zip(global_,self.bones)])
  result=[]
  for p in self.parts:
   matrices=wmat[np.maximum(p['idx'],0)]
   blend=(matrices*p['w'][:,:,None,None]).sum(axis=1)
   v=np.column_stack([p['pos'],np.ones(len(p['pos']))])
   result.append(np.einsum('ijk,ik->ij',blend,v)[:,:3])
  return result
 def bind(self):return self.globals([(b['value'][:3],quat(b['value'][3:])) for b in self.bones])
def diagnose(model,out):
 m=Mdl(model);bind=m.bind();inv=np.stack([b['pose'] for b in m.bones]);ident=bind@inv;bind_error=np.linalg.norm(ident-np.eye(4),axis=(1,2))
 print(model.name,'bones',m.n,'maxbind',float(bind_error.max()),m.bones[int(bind_error.argmax())]['name'],'parts',[(p['name'],len(p['pos']),len(p['tri'])) for p in m.parts],flush=True)
 result=dict(model=str(model.name),sha=hashlib.sha256(model.read_bytes()).hexdigest(),bindMatrixErrorMax=float(bind_error.max()),bindWorstBone=m.bones[int(bind_error.argmax())]['name'],sequences=[])
 bindskin=m.skin(bind)
 # Exact original raw weighted bind positions and triangle edge lengths.
 # Stretch assessment relative to actual model triangles, not synthetic bones.
 baseedges=[]
 for p0,v in zip(m.parts,bindskin):
  t0=v[p0['tri']];baseedges.append(np.linalg.norm(t0-np.roll(t0,1,axis=1),axis=2))
 for n,seq in enumerate(m.seqs):
  if n not in [0,1,3,11,12,13]:continue
  worst=[];bones=[]
  times=sorted(set([float(x) for x in range(seq['frames']-1)]+[(seq['frames']-1)*x for x in [.466383,.564599,.6609195776755884,.6774]]))
  for t in times:
   vals=m.values(seq,t);g=m.globals(vals);v=m.skin(g)
   # Compare all deformed edges and absolute positions; rank extreme edges.
   worst_t=[]
   for pi,(part,x,original) in enumerate(zip(m.parts,v,baseedges)):
    pp=x[part['tri']];edges=np.linalg.norm(pp-np.roll(pp,1,axis=1),axis=2)
    diff=edges-original;idx=np.unravel_index(diff.argmax(),diff.shape);ratio=np.divide(edges,np.maximum(original,.01));idxr=np.unravel_index(ratio.argmax(),ratio.shape)
    for it,why in [(idx,'lengthGrowth'),(idxr,'ratio')]:
     ti,ei=map(int,it);tri=part['tri'][ti];vv=[dict(index=int(ii),bind=bindskin[pi][ii].tolist(),posed=x[ii].tolist(),bones=[{'name':m.bones[z]['name'],'id':int(z),'weight':float(w)} for z,w in zip(part['idx'][ii],part['w'][ii]) if z>=0]) for ii in tri]
     worst_t.append(dict(part=pi,triangle=ti,edge=ei,reason=why,bindEdge=float(original[ti,ei]),posedEdge=float(edges[ti,ei]),growth=float(diff[ti,ei]),ratio=float(ratio[ti,ei]),vertices=vv))
   a=max(worst_t,key=lambda z:z['growth']);a['frame']=t;worst.append(a)
   bone_positions=g[:,:3,3];bi=int(np.linalg.norm(bone_positions,axis=1).argmax());bones.append(dict(frame=t,maxBoneDistance=float(np.linalg.norm(bone_positions[bi])),bone=m.bones[bi]['name']))
  row=dict(seq=n,name=seq['name'],frames=seq['frames'],maxEdgeGrowth=max(worst,key=lambda x:x['growth']),maxEdgeRatio=max(worst,key=lambda x:x['ratio']),maxBoneDistance=max(bones,key=lambda x:x['maxBoneDistance']),exactDiagnosticFrames=[x for x in worst if abs(x['frame']-round(x['frame']))>1e-6])
  result['sequences'].append(row)
  print(seq['name'],'max growth',round(row['maxEdgeGrowth']['growth'],3),'edge',round(row['maxEdgeGrowth']['posedEdge'],3),'on body',row['maxEdgeGrowth']['part'],'tri',row['maxEdgeGrowth']['triangle'],'frame',row['maxEdgeGrowth']['frame'],'bone',row['maxBoneDistance'],flush=True)
 out.write_text(json.dumps(result,indent=2))
if __name__=='__main__':diagnose(Path(sys.argv[1]),Path(sys.argv[2]))
