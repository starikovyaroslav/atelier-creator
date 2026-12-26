import argparse,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image
def palette(im):
 p=Image.fromarray(im).quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
 return p.tobytes(),bytes((p.getpalette() or [])+[0]*(768-len(p.getpalette() or [])))
class Bin:
 def __init__(self):self.b=bytearray()
 def reserve(self,n):o=len(self.b);self.b.extend(bytes((n+3)&~3));return o
 def pack(self,o,f,*v):struct.pack_into('<'+f,self.b,o,*v)
 def i(self,o,v):self.pack(o,'i',v)
 def f(self,o,v):self.pack(o,'f',v)
 def v(self,o,v):self.pack(o,'3f',*v)
 def s(self,o,v):v=v.encode();self.b[o:o+len(v)]=v

def native(name,meshes,images):
 # explicit one-triangle studio strips, each part < native 1800-vertex limit.
 parts=[]
 for p,n,uv,t,mat,_ in meshes:
  if not parts or sum(len(z[0]) for z in parts[-1])+len(p)>1750:parts.append([])
  assert len(p)<=1750;parts[-1].append((p,n,uv,t,mat))
 p=np.concatenate([m[0] for m in meshes])*36;lo=p.min(0);hi=p.max(0)
 w=Bin();w.reserve(244);w.s(0,'IDST');w.i(4,10);w.s(8,name+'.mdl');w.v(76,[0,0,hi[2]*.9]);w.v(88,lo);w.v(100,hi);w.v(112,lo);w.v(124,hi)
 bone=w.reserve(112);w.i(140,1);w.i(144,bone);w.s(bone,'root');w.i(bone+32,-1)
 for j in range(6):w.i(bone+40+j*4,-1);w.f(bone+88+j*4,.01 if j<3 else .001)
 hit=w.reserve(32);w.i(156,1);w.i(160,hit);w.v(hit+8,lo);w.v(hit+20,hi)
 seq=w.reserve(176);group=w.reserve(104);anim=w.reserve(12);w.i(164,1);w.i(168,seq);w.i(172,1);w.i(176,group);w.s(group,'default');w.s(seq,'idle');w.f(seq+32,1);w.i(seq+36,1);w.i(seq+40,1);w.i(seq+44,1);w.i(seq+56,2);w.v(seq+96,lo-8);w.v(seq+108,hi+8);w.i(seq+120,1);w.i(seq+124,anim);w.f(seq+144,1)
 bp=w.reserve(76*len(parts));model=w.reserve(112*len(parts));w.i(204,len(parts));w.i(208,bp);nt=0
 for i,part in enumerate(parts):
  b=bp+i*76;m=model+i*112;w.s(b,'part_'+str(i));w.i(b+64,1);w.i(b+68,1);w.i(b+72,m);w.s(m,'part_'+str(i));p=np.concatenate([z[0] for z in part])*36;n=np.concatenate([z[1] for z in part]);uv=np.concatenate([z[2] for z in part]);count=len(p);groups={};c=0
  for pp,_,_,t,mat in part:groups.setdefault(mat,[]).extend(t+c);c+=len(pp)
  vi=w.reserve(count);ni=w.reserve(count);vp=w.reserve(count*12);np0=w.reserve(count*12);w.i(m+80,count);w.i(m+84,vi);w.i(m+88,vp);w.i(m+92,count);w.i(m+96,ni);w.i(m+100,np0)
  w.b[vp:vp+count*12]=p.astype('<f4').tobytes();w.b[np0:np0+count*12]=n.astype('<f4').tobytes();msh=w.reserve(len(groups)*20);w.i(m+72,len(groups));w.i(m+76,msh)
  for j,(mat,faces) in enumerate(groups.items()):
   d=msh+j*20;cmd=w.reserve(len(faces)*26+2);w.i(d,len(faces));w.i(d+4,cmd);w.i(d+8,mat);w.i(d+12,count);nt+=len(faces);ptr=cmd;h,ww=images[mat].shape[:2]
   for face in faces:
    w.pack(ptr,'h',3);ptr+=2
    for k in face[::-1]:
     u,v=uv[k];w.pack(ptr,'4h',k,k,min(ww-1,max(0,round(u*ww))),min(h-1,max(0,round((1-v)*h))));ptr+=8
   w.pack(ptr,'h',0)
 ti=w.reserve(len(images)*80);skin=w.reserve(2*len(images));w.i(180,len(images));w.i(184,ti);w.i(192,len(images));w.i(196,1);w.i(200,skin);w.i(188,len(w.b))
 for i,im in enumerate(images):
  h,ww=im.shape[:2];ind,pal=palette(im);o=w.reserve(len(ind)+768);d=ti+i*80;w.s(d,name+'_'+str(i)+'.bmp');w.i(d+64,4 if int(used[i]) in (4,5) else 0);w.i(d+68,ww);w.i(d+72,h);w.i(d+76,o);w.b[o:o+len(ind)]=ind;w.b[o+len(ind):o+len(ind)+768]=pal;w.pack(skin+i*2,'h',i)
 w.i(72,len(w.b));assert nt<=7000 and len(w.b)<2097152 and len(parts)<=32
 return bytes(w.b),{'triangles':nt,'parts':len(parts),'boundsMeters':[list(lo/36),list(hi/36)]}
def chunks(pos,norm,uv,mat,anchor):
 parts=[]
 for m in sorted(set(mat)):
  v=[];n=[];u=[];t=[];lookup={}
  def close():
   if t:parts.append((np.array(v),np.array(n),np.array(u),np.array(t,dtype=int),int(m),'Weigh Hall'))
  for i in np.flatnonzero(mat==m):
   vals=[tuple(np.round(np.r_[pos[i,j],norm[i,j],uv[i,j]],8)) for j in range(3)]
   if len(v)+sum(q not in lookup for q in vals)>1200 or len(t)>=1400:close();v=[];n=[];u=[];t=[];lookup={}
   ids=[]
   for j,k in enumerate(vals):
    if k not in lookup:lookup[k]=len(v);v.append(pos[i,j]-anchor/36);n.append(norm[i,j]);u.append(np.clip(uv[i,j],0,1))
    ids.append(lookup[k])
   assert len(set(ids))==3;t.append(ids)
  close()
 assert sum(len(p[3]) for p in parts)==len(pos);return parts
kit=Path('kit');dest=Path('output/weigh-kit');dest.mkdir(exist_ok=True)
rows=[];checks=[];names=['gunmetal','brass','patina','oxblood','amber','ice','pennant','lacquer']
bsp=json.load(open('proof/pin.json'))['bsp']
for e in json.load(open('proof/fit.json')):
 assert e['unblockedLow']==0
 id=e['id'];q=np.load(kit/(id+'.npz'));p=q['positions'];norm=q['normals'];uv=q['uv'];mat=q['materials'];assert len(p)==e['triangles']
 anchor=np.round((p.max((0,1))+p.min((0,1))).astype(float)*18,3)
 used=sorted(set(mat));maps=[np.array(Image.open('maps/'+names[i]+'.png')) for i in used]
 meshes=chunks(p,norm,uv,np.searchsorted(used,mat),anchor)
 raw,stat=native(id,meshes,maps);(dest/(id+'.mdl')).write_bytes(raw)
 assert stat['parts']<=12 and stat['triangles']==len(p) and len(raw)<1048576
 P=[];U=[];F=[];bp,o=struct.unpack_from('<2i',raw,204);total=0
 for i in range(bp):
  m=struct.unpack_from('<i',raw,o+i*76+72)[0];nm,mo,nv=struct.unpack_from('<3i',raw,m+72);vp=struct.unpack_from('<i',raw,m+88)[0];vv=np.frombuffer(raw,dtype='<f4',offset=vp,count=nv*3).reshape(nv,3);P.extend(vv);assert nv<=1750
  for j in range(nm):
   nt,cmd,mi,*_=struct.unpack_from('<5i',raw,mo+20*j);arr=np.frombuffer(raw,dtype='<i2',offset=cmd,count=nt*13).reshape(nt,13);assert (arr[:,0]==3).all()
   r=arr[:,1:].reshape(nt,3,4);assert (r[:,:,0]==r[:,:,1]).all()
   F.extend(vv[r[:,::-1,0]]);total+=nt
 assert total==len(p)
 error=np.max(np.abs(np.array(P)-np.concatenate([z[0] for z in meshes])*36))
 assert error<.0002
 bounds=np.frombuffer(raw,'<f4',6,88).reshape(2,3).tolist()
 rows.append(dict(id=id,file=id+'.mdl',slot=e['slot'],anchorNative=anchor.tolist(),triangles=total,uniqueNativeVertices=len(P),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),bspSha256=bsp,textures=len(maps),parts=bp,bounds=bounds))
 checks.append(dict(name=id,positionErrorNative=float(error),parts=bp,vertices=len(P),bytes=len(raw),triangles=len(p)))
 print(checks[-1],flush=True)
(dest/'manifest.json').write_text(json.dumps(dict(version=1,prototype=False,entries=rows),indent=2)+'\n')
Path('proof/studio.json').write_text(json.dumps(checks,indent=2))
