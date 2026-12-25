#!/usr/bin/env python3
'''Original rigid segmented desert megafauna, native IDST v10. No imported artwork.
Meter convention +X forward, +Z up. Meshes are explicit (no lossy auto-decimator).
''' 
import argparse,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image
TAU=math.tau

def texture(kind,w,h):
 rng=np.random.default_rng(81471+kind); y,x=np.mgrid[0:h,0:w];u=x/w*TAU;v=y/h*TAU
 a=np.sin(u*7+np.sin(v*3)*.65)+.44*np.cos(u*19-v*5)+.22*np.sin(u*39+v*11)
 b=np.sin(v*5+.42*np.sin(u*8)+.22*np.sin(u*17)); n=rng.normal(0,1,(h,w))
 if kind==0:
  # Sculpted grooves, cross-hatched mineral scars and sand deposits; UV wraps.
  crease=np.exp(-((np.sin(v*4+.1*np.sin(u*5)))/.19)**2)
  base=np.array([137,92,55]);signal=12*a+18*b-43*crease+4*n+5*np.sin(u*83-v*31)
  color=base+signal[...,None]*np.array([1,.83,.62])+np.maximum(0,b)[...,None]*[10,8,2]
 elif kind==1:
  base=np.array([70,35,27]);signal=12*a+8*np.sin(v*12+np.sin(u*3))+3*n
  color=base+signal[...,None]*[1,.64,.50]
 elif kind==2:
  base=np.array([201,166,109]);signal=10*np.sin(u*7+v*.45)+9*np.cos(v)+3*n
  color=base+signal[...,None]*[1,.83,.59]
 else:
  base=np.array([95,48,30]);signal=24*a+13*b+3*n
  color=base+signal[...,None]*[1,.70,.45]
 return np.clip(color,0,255).astype('uint8')

def palette(im):
 p=Image.fromarray(im).quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
 return p.tobytes(),bytes((p.getpalette() or [])+[0]*(768-len(p.getpalette() or [])))

def smooth_mesh(pos,uv,tri,mat,name,radial=False):
 p=np.array(pos,dtype=float); t=np.array(tri,dtype=int); n=np.zeros_like(p)
 q=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
 for i in range(3):np.add.at(n,t[:,i],q)
 # Merge UV seam normals, not positions. Each ring duplicates seam exactly.
 for i in range(len(p)):
  if np.linalg.norm(n[i])<1e-8: n[i]=[1,0,0]
 n/=np.linalg.norm(n,axis=1)[:,None];return p,n,np.array(uv),t,mat,name

def shell(profile,mat,name,side=48,inside=False):
 pos=[];uv=[];tri=[];x0=profile[0][0];span=profile[-1][0]-x0
 for i,(x,r,lobe,rim,rough) in enumerate(profile):
  for j in range(side+1):
   a=(j%side)/side*TAU;petal=math.cos(3*a+.27);fold=1+lobe*petal+rough*(.58*math.sin(11*a+.18*x)+.32*math.cos(17*a-.7*x)+.1*math.sin(23*a))
   pos.append([x+rim*petal,r*fold*math.cos(a),r*fold*math.sin(a)]);uv.append((j/side,i/(len(profile)-1)))
 for i in range(len(profile)-1):
  for j in range(side):
   a=i*(side+1)+j;b=a+side+1
   # angle then +x = outward, reverse on interior.
   flip=(span<0)^inside
   tri.extend([(a,b,a+1),(a+1,b,b+1)] if flip else [(a,a+1,b),(a+1,b+1,b)])
 p,n,uv,t,m,name=smooth_mesh(pos,uv,tri,mat,name)
 for i in range(len(profile)):
  a=i*(side+1);b=a+side;av=n[a]+n[b];av/=np.linalg.norm(av);n[a]=n[b]=av
 return p,n,uv,t,m,name

def fang(x,r,a,length,base,seed):
 # Tooth follows curved centerline: rooted radially into fleshy papilla,
 # arches inside and toward opening. Nonconstant curve with tapered tip.
 steps=6;sides=7;p=[];uv=[];tri=[]
 radial=np.array([0,math.cos(a),math.sin(a)]); tangent=np.array([0,-math.sin(a),math.cos(a)])
 for i in range(steps+1):
  t=i/steps;cx=x+length*(.90*t-.48*t*t);rr=r-length*(.16*t+.67*t*t)
  center=np.array([cx,0,0])+rr*radial;derivative=np.array([.90-.96*t,0,0])-(.16+1.34*t)*radial
  derivative/=np.linalg.norm(derivative);cross=np.cross(tangent,derivative);radius=base*(1-t)**.78+.007
  for j in range(sides+1):
   b=j/sides*TAU;v=center+radius*(math.cos(b)*cross+math.sin(b)*tangent);p.append(v);uv.append((j/sides,t))
 for i in range(steps):
  for j in range(sides):
   a=i*(sides+1)+j;b=a+sides+1;tri.extend([(a,a+1,b),(a+1,b+1,b)])
 # verify outward winding against local ring center.
 p=np.array(p);t=np.array(tri);q=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);c=p[:sides].mean(0)
 if np.dot(q[0],p[t[0]].mean(0)-c)<0:t=t[:,::-1]
 return smooth_mesh(p,uv,t,2,'tooth')

def cap(x,r,mat,inside=False,side=40):
 p=[[x,0,0]]+[[x,r*math.cos(j/side*TAU),r*math.sin(j/side*TAU)] for j in range(side)]
 uv=[[.5,.5]]+[[.5+.5*math.cos(j/side*TAU),.5+.5*math.sin(j/side*TAU)] for j in range(side)]
 t=[(0,j+1,(j+1)%side+1) for j in range(side)]
 if inside:t=[x[::-1] for x in t]
 return smooth_mesh(p,uv,t,mat,'cap')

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
  h,ww=im.shape[:2];ind,pal=palette(im);o=w.reserve(len(ind)+768);d=ti+i*80;w.s(d,'worm_'+str(i)+'.bmp');w.i(d+68,ww);w.i(d+72,h);w.i(d+76,o);w.b[o:o+len(ind)]=ind;w.b[o+len(ind):o+len(ind)+768]=pal;w.pack(skin+i*2,'h',i)
 w.i(72,len(w.b));assert nt<=7000 and len(w.b)<2097152 and len(parts)<=32
 return bytes(w.b),{'triangles':nt,'parts':len(parts),'boundsMeters':[list(lo/36),list(hi/36)]}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 imgs=[texture(i,*s) for i,s in enumerate([(512,256),(256,256),(128,128),(256,256)])]
 # Adjacent rigid segments have short overlapping open collars, no sphere caps.
 # 4.25m centers, 5.5m shell: exactly 1.25m overlap at straight pose.
 profile=[(-2.75,3.28,.018,0,.026),(-2.35,3.27,.018,0,.026),(-2.13,3.39,.02,.025,.031),(-1.92,3.82,.024,.035,.04),(-1.61,4.04,.025,.04,.045),(-1.27,3.89,.025,.035,.042),(-1.03,3.40,.018,0,.03),(-.78,3.41,.018,0,.03),(-.51,3.90,.024,.04,.045),(-.17,4.12,.025,.04,.046),(.20,3.92,.025,.04,.042),(.40,3.43,.018,0,.03),(.67,3.45,.018,0,.03),(.89,3.94,.025,.04,.045),(1.24,4.05,.025,.035,.04),(1.58,3.83,.023,.02,.036),(1.84,3.35,.018,0,.028),(2.20,3.24,.018,0,.025),(2.75,3.24,.018,0,.025)]
 body=[shell(profile,0,'three interlocking annuli',side=40),cap(-2.75,3.28,0,inside=True),cap(2.75,3.24,0)]
 hood=[(-3.85,3.26,.02,0,.025),(-3.35,3.27,.02,0,.029),(-2.95,3.48,.03,.03,.036),(-2.56,3.95,.04,.05,.04),(-2.12,3.72,.035,.04,.036),(-1.67,3.76,.04,.04,.039),(-1.2,4.22,.05,.07,.045),(-.65,4.02,.06,.10,.043),(0,4.35,.09,.16,.045),(.65,4.65,.12,.24,.046),(1.32,4.90,.15,.38,.047),(2.0,5.08,.18,.55,.045),(2.68,4.97,.23,.78,.045),(3.48,4.68,.27,.95,.04),(4.10,4.26,.28,1.10,.035)]
 lip=[hood[-1],(4.05,3.94,.26,1.04,.036),(3.55,3.66,.22,.85,.042),(3.05,3.47,.18,.62,.045)]
 maw=[lip[-1],(2.55,3.27,.16,.48,.042),(1.82,3.18,.13,.30,.043),(1.24,2.77,.10,.20,.034),(.55,2.57,.08,.15,.030),(-.25,2.15,.06,.10,.032),(-1.05,1.56,.04,.07,.025),(-2.0,.62,.03,0,.02),(-2.35,.20,0,0,0)]
 head=[shell(hood,0,'radial armoured hood',side=48),cap(-3.85,3.26,0,inside=True),shell(lip,3,'scalloped protective rim',side=48,inside=True),shell(maw,1,'deep layered gullet',side=48,inside=True),cap(-2.35,.22,1)]
 for layer,n in enumerate([24,19]):
  for j in range(n):
   angle=(j+.37*layer)/n*TAU;petal=math.cos(3*angle+.27);r=(3.47 if layer==0 else 2.77)*(1+(.18 if layer==0 else .10)*petal);x=(3.05 if layer==0 else 1.24)+(.62 if layer==0 else .20)*petal
   head.append(fang(x,r,angle,(1.02 if layer==0 else .71)*(1+.23*math.sin(j*2.39+layer)),(.20 if layer==0 else .15)*(1+.12*math.cos(j*2.7)),j))
 models=[]
 for name,meshes,used in [('arrakis_worm_body',body,[0]),('arrakis_worm_head',head,[0,1,2,3])]:
  raw,stats=native(name,meshes,[imgs[i] for i in used]);p=a.out/(name+'.mdl');p.write_bytes(raw);models.append({'id':name,'file':p.name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),**stats})
  # Diagnostic source mesh for numerical analysis, not a game screenshot.
  np.savez_compressed(a.out/(name+'.npz'),positions=np.concatenate([m[0] for m in meshes]),bounds=np.array(stats['boundsMeters']))
 for i,im in enumerate(imgs):Image.fromarray(im).save(a.out/('source_texture_'+str(i)+'.png'))
 (a.out/'manifest.json').write_text(json.dumps({'version':1,'segmentLength':5.5,'segmentSpacing':4.25,'headGap':5.9,'models':models},indent=2)+'\n');print(json.dumps(models,indent=2))
if __name__=='__main__':main()
