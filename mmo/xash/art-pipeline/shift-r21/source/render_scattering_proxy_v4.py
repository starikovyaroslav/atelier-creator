"""Offline depth-tested BSP-only + native-like additive beam proxy.
NOT actual gameplay, no actor/MDL/shader/HUD and cannot assert engine appearance.
"""
import json,numpy as np,math
from PIL import Image,ImageDraw
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from source_projection_base import render,clip,W,H
R=Path(__file__).resolve().parent;source=R.parent;proof=json.load(open(source/'shaft-source-air.proof.json'));rows={x['id']:x for x in proof['rows']};ids=['shift_spot_0','shift_spot_1','shift_spot_2','shift_spot_11','shift_spot_12'];ops=[.28,.28,.29,.34,.34];a=np.frombuffer((source/'authority_scatter.spr').read_bytes()[830:],np.uint8).reshape(256,128).astype(float)/255
steam=(R.parent.parent/'hive-transport-shards/hive-v59-packed-shards-checked-dist/xash/atrium/fx/atrium_steam.spr').read_bytes();oldAlpha=np.frombuffer(steam[830:],np.uint8).reshape(64,64).astype(float)/255;oldColor=np.array([185,194,191])/255

def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def texture(alpha,uv):
 x=np.clip(uv[:,0],0,1)*(alpha.shape[1]-1);y=np.clip(uv[:,1],0,1)*(alpha.shape[0]-1);i=np.floor(x).astype(int);j=np.floor(y).astype(int);k=np.minimum(i+1,alpha.shape[1]-1);l=np.minimum(j+1,alpha.shape[0]-1);u=x-i;v=y-j;return (alpha[j,i]*(1-u)+alpha[j,k]*u)*(1-v)+(alpha[l,i]*(1-u)+alpha[l,k]*u)*v

def quad(img,depth,eye,mat,zoom,world,al,col,topAlpha,endAlpha):
 local=(world-eye)@mat.T;uv=np.array([[0,0],[1,0],[1,1],[0,1]],float);p=clip(np.column_stack([local,uv]));
 if len(p)<3:return
 sv=np.column_stack([W/2+p[:,0]/p[:,2]*zoom,H/2-p[:,1]/p[:,2]*zoom]);
 for k in range(1,len(p)-1):
  ii=[0,k,k+1];q=sv[ii];zz=p[ii,2];uv=p[ii,3:];x0=max(0,int(np.floor(q[:,0].min())));x1=min(W-1,int(np.ceil(q[:,0].max())));y0=max(0,int(np.floor(q[:,1].min())));y1=min(H-1,int(np.ceil(q[:,1].max())));
  if x0>x1 or y0>y1:continue
  X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);a0=q[1]-q[0];a1=q[2]-q[0];den=a0[0]*a1[1]-a1[0]*a0[1]
  if abs(den)<1e-8:continue
  b1=((X-q[0,0])*a1[1]-(Y-q[0,1])*a1[0])/den;b2=(a0[0]*(Y-q[0,1])-a0[1]*(X-q[0,0]))/den;b0=1-b1-b2;iv=b0/zz[0]+b1/zz[1]+b2/zz[2];D=np.where(iv>1e-8,1/np.maximum(iv,1e-8),np.inf);sub=depth[y0:y1+1,x0:x1+1];m=(b0>=-1e-6)&(b1>=-1e-6)&(b2>=-1e-6)&(D<sub)
  if not m.any():continue
  co=np.column_stack([b0[m]/zz[0],b1[m]/zz[1],b2[m]/zz[2]])/iv[m,None];tex=co@uv;alpha=texture(al,tex)*(topAlpha+(endAlpha-topAlpha)*tex[:,1]);img[y0:y1+1,x0:x1+1][m]+=alpha[:,None]*col*255

def old_beams(img,depth,eye,mat,zoom,service_only=False):
 beams=[([0,-687.6,186.8],[0,-687.6,14],78,[.95,.66,.30]),([0,-424.8,176.4],[0,-428.4,14],74,[.49,.78,.94]),([0,-115.2,199.4],[0,-75.6,18],70,[1,.74,.32]),([504,108,183.6],[504,140.4,18],52,[.38,.83,.72])]
 for top,bot,wide,color in beams[3 if service_only else 0:]:
  top=np.array(top);bot=np.array(bot);col=np.array(color)*oldColor
  if np.linalg.norm(bot-eye)>740:continue
  for j in range(3):
   ang=j*math.pi/3;n=np.array([math.cos(ang),math.sin(ang),0]);q=np.array([top-9*n,top+9*n,bot+wide*n,bot-wide*n]);quad(img,depth,eye,mat,zoom,q,oldAlpha,col,.35,.045)

def new_beams(img,depth,eye,mat,zoom):
 count=0
 for k,op in zip(ids,ops):
  row=rows[k];top=np.array(row['top']);bot=np.array(row['bottom']);axis=np.array(row['normal']);u,v=np.array(row['basis']);mid=(top+bot)/2;d=eye-mid;dist=np.linalg.norm(d)
  if dist>=1120 or dist<.01:continue
  seg=bot-top;t=np.clip((eye-top)@seg/(seg@seg),0,1);near=np.linalg.norm(eye-top-t*seg);fade=(.18+.82*smooth(22,94,near))*(1-smooth(850,1120,dist))*(.45+.55/(1+(dist/400)**2));
  if fade<.015:continue
  dirs=np.array([math.cos(j*math.pi/4)*u+math.sin(j*math.pi/4)*v for j in range(4)]);weights=np.abs(np.cross(axis,dirs)@(d/dist));total=weights.sum()
  if total<.04:continue
  angular=smooth(.12,.65,total);col=np.array(row['sourceColor'])/255
  for n,w in zip(dirs,weights):
   alpha=op*fade*angular*w/total
   if alpha<.004:continue
   q=np.array([top-row['topRadius']*n,top+row['topRadius']*n,bot+row['bottomRadius']*n,bot-row['bottomRadius']*n]);quad(img,depth,eye,mat,zoom,q,a,col,alpha,alpha);count+=1
 return count

def plaza_shell(img,depth,eye,mat,zoom):
 row=json.load(open(R/'plaza-scatter-air.proof.json'))['rows'][0];assert row['status']=='PASS';top=np.array(row['top']);bot=np.array(row['bottom']);axis=np.array(row['normal']);u,v=np.array(row['basis']);mid=(top+bot)/2;delta=eye-mid;dist=np.linalg.norm(delta);seg=bot-top;t=np.clip((eye-top)@seg/(seg@seg),0,1);near=np.linalg.norm(eye-top-t*seg)
 if dist<=.01:return 0
 # Source-local diffuse near-plaza shell, not screen overlay. Fade to zero
 # beyond the Cold source's near neighborhood; original texture, lower alpha.
 fade=(1-smooth(100,310,near))*(.78+.22*smooth(20,90,near))*(.5+.5/(1+(dist/450)**2));
 if fade<.015:return 0
 dirs=np.array([math.cos(j*math.pi/3)*u+math.sin(j*math.pi/3)*v for j in range(3)]);weights=np.abs(np.cross(axis,dirs)@(delta/dist));total=weights.sum()
 if total<.04:return 0
 col=np.array(row['sourceColor'])/255*oldColor;drawn=0
 for n,w in zip(dirs,weights):
  topAlpha=.30*fade*w/total;endAlpha=.18*fade*w/total
  if topAlpha<.004:continue
  q=np.array([top-row['topRadius']*n,top+row['topRadius']*n,bot+row['bottomRadius']*n,bot-row['bottomRadius']*n]);quad(img,depth,eye,mat,zoom,q,oldAlpha,col,topAlpha,endAlpha);drawn+=1
 return drawn
stations=json.load(open(R.parent.parent/'hive-r18/actual-r18-candidate/stations.json'))[:3];stats=[]
for st in stations:
 imgs,depth,eye,mat,zoom=render(st['pose']);base=imgs[1];old=base.copy();new=base.copy();old_beams(old,depth,eye,mat,zoom);count=new_beams(new,depth,eye,mat,zoom);shellPlanes=plaza_shell(new,depth,eye,mat,zoom);old_beams(new,depth,eye,mat,zoom,True);old=np.clip(old,0,255);new=np.clip(new,0,255);img=Image.new('RGB',(W*2,H+30),(15,18,22));d=ImageDraw.Draw(img);d.text((8,7),'R20 base + original native beam proxy (not gameplay)',fill='white');d.text((W+8,7),'R20 base + R21 V4 beam + diffuse proxy (not gameplay)',fill='white');img.paste(Image.fromarray(np.rint(old).astype('uint8')),(0,30));img.paste(Image.fromarray(np.rint(new).astype('uint8')),(W,30));img.save(R/f"proxy-{st['label']}.png");lum=lambda a:a@np.array([.2126,.7152,.0722]);delta=lum(new)-lum(base);od=lum(old)-lum(base);stats.append(dict(station=st['label'],newPlanes=count,shellPlanes=shellPlanes,oldPeak=float(od.max()),newPeak=float(delta.max()),newPixelsGain5=int((delta>5).sum()),newPixelsGain20=int((delta>20).sum()),newPixelsGain50=int((delta>50).sum()),meanPositive=float(delta[delta>0].mean()) if np.any(delta>0) else 0));print(stats[-1],flush=True)
(R/'proxy.proof.json').write_text(json.dumps(stats,indent=2)+'\n')
