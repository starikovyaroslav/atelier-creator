"""Offline BSP-only source projection at actual matched native poses.
Not gameplay screenshots: no native normal shader, actors, MDLs, HUD or postfx.
"""
import struct,json,numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
from build_authority_lighting import read_scene,bounds,lumps,BASE
R=Path(__file__).resolve().parent;B=BASE.read_bytes();C=(R/'hive_shift_vii_art_r20.bsp').read_bytes();L,v,e,s,ti,names,faces,planes,nodes,leaves,models=read_scene(B);old=np.frombuffer(L[8],np.uint8).reshape(-1,3);new=np.frombuffer(lumps(C)[8],np.uint8).reshape(-1,3);W,H=720,405
T=L[2];n=struct.unpack_from('<i',T)[0];offsets=struct.unpack_from('<'+'i'*n,T,4);texs=[]
for i,o in enumerate(offsets):
 try:
  name,w,h,*m=struct.unpack_from('<16s6I',T,o);start=o+m[0];end=o+m[3]+w*h//64;pn=struct.unpack_from('<H',T,end)[0];pal=np.frombuffer(T[end+2:end+2+pn*3],np.uint8).reshape(-1,3);ind=np.frombuffer(T[start:start+w*h],np.uint8).reshape(h,w);texs.append(pal[ind])
 except:texs.append(np.full((16,16,3),[125,125,125],np.uint8))
def clip(poly):
 out=[];prev=poly[-1];pa=prev[2]>=1
 for curr in poly:
  ca=curr[2]>=1
  if ca!=pa:
   t=(1-prev[2])/(curr[2]-prev[2]);out.append(prev+t*(curr-prev))
  if ca:out.append(curr)
  prev=curr;pa=ca
 return np.array(out)
def sample(lm,uv,w,h):
 x=np.clip(uv[:,0],0,w-1);y=np.clip(uv[:,1],0,h-1);a=np.floor(x).astype(int);b=np.floor(y).astype(int);c=np.minimum(a+1,w-1);d=np.minimum(b+1,h-1);u=(x-a)[:,None];v=(y-b)[:,None];return (lm[b,a]*(1-u)+lm[b,c]*u)*(1-v)+(lm[d,a]*(1-u)+lm[d,c]*u)*v

def render(pose):
 x,y,z,pitch,yaw,eye,*_=pose;eye=np.array([x,y,z+eye]);yaw=np.deg2rad(yaw);pitch=np.deg2rad(pitch);f=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),-np.sin(pitch)]);r=np.array([np.sin(yaw),-np.cos(yaw),0]);u=np.cross(r,f);mat=np.vstack([r,u,f]);depth=np.full((H,W),np.inf);images=[np.zeros((H,W,3),np.float32)+[22,26,30] for _ in range(4)];zoom=W/2
 for i,row in enumerate(faces[:models[0][-1]]):
  pl,side,first,num,idx,*_=row;tex=np.array(ti[idx][:8]).reshape(2,4);a=v[[e[abs(j),0 if j>=0 else 1] for j in s[first:first+num]]];n=planes[pl,:3]*(-1 if side else 1)
  if (eye-a[0])@n<=0:continue
  local=(a-eye)@mat.T;p=clip(np.column_stack([local,a]));
  if len(p)<3:continue
  sv=np.column_stack([W/2+p[:,0]/p[:,2]*zoom,H/2-p[:,1]/p[:,2]*zoom]);
  if sv[:,0].max()<0 or sv[:,0].min()>=W or sv[:,1].max()<0 or sv[:,1].min()>=H:continue
  lo,hi=bounds(a,tex);size=hi-lo+1;count=int(np.prod(size));ofs=row[-1];w,h=map(int,size);valid=row[5]==0 and ofs>=0 and ofs+count*3<=len(L[8]);lm=[olds[ofs//3:ofs//3+count].reshape(h,w,3).astype(float) for olds in [old,new]] if valid else None
  for k in range(1,len(p)-1):
   ii=[0,k,k+1];q=sv[ii];zz=p[ii,2];world=p[ii,3:];x0=max(0,int(np.floor(q[:,0].min())));x1=min(W-1,int(np.ceil(q[:,0].max())));y0=max(0,int(np.floor(q[:,1].min())));y1=min(H-1,int(np.ceil(q[:,1].max()))); 
   if x0>x1 or y0>y1:continue
   X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);a0=q[1]-q[0];a1=q[2]-q[0];den=a0[0]*a1[1]-a1[0]*a0[1]
   if abs(den)<1e-8:continue
   b1=((X-q[0,0])*a1[1]-(Y-q[0,1])*a1[0])/den;b2=(a0[0]*(Y-q[0,1])-a0[1]*(X-q[0,0]))/den;b0=1-b1-b2;iv=b0/zz[0]+b1/zz[1]+b2/zz[2];D=np.where(iv>1e-8,1/np.maximum(iv,1e-8),np.inf);sub=depth[y0:y1+1,x0:x1+1];m=(b0>=-1e-6)&(b1>=-1e-6)&(b2>=-1e-6)&(D<sub)
   if not m.any():continue
   sub[m]=D[m];co=np.column_stack([b0[m]/zz[0],b1[m]/zz[1],b2[m]/zz[2]])/iv[m,None];xyz=co@world;uv=xyz@tex[:,:3].T+tex[:,3];TEX=texs[ti[idx][8]];albedo=TEX[np.floor(uv[:,1]).astype(int)%TEX.shape[0],np.floor(uv[:,0]).astype(int)%TEX.shape[1]].astype(float);light=[sample(z,uv/16-lo,w,h) for z in lm] if valid else [np.full((len(uv),3),188.)]*2
   for j in range(2):
    images[j][y0:y1+1,x0:x1+1][m]=np.clip(albedo*(light[j]/188)**.85,0,255);images[j+2][y0:y1+1,x0:x1+1][m]=light[j]
 return [Image.fromarray(np.rint(np.clip(x,0,255)).astype(np.uint8)) for x in images]
stations=json.load(open(R.parent/'hive-r18/actual-r18-candidate/stations.json'));pairs=[]
for st in stations[:3]:
 imgs=render(st['pose']);canvas=Image.new('RGB',(W*2,H*2+56),(15,18,22));d=ImageDraw.Draw(canvas);d.text((8,7),'BSP-only source projection / baseline',fill='white');d.text((W+8,7),'R20 source relight / candidate',fill='white');d.text((8,H+32),'Baked RGB only (not native render)',fill='white');d.text((W+8,H+32),'Baked RGB only (not native render)',fill='white');canvas.paste(imgs[0],(0,24));canvas.paste(imgs[1],(W,24));canvas.paste(imgs[2],(0,H+56));canvas.paste(imgs[3],(W,H+56));out=R/f"projection-{st['label']}.png";canvas.save(out);pairs.append(out);print(out,flush=True)
