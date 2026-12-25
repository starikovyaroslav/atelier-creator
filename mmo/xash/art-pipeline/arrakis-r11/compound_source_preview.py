"""Non-game engineering silhouette/elevation preview of Blender-evaluated mesh.
Not an engine render, no screenshot compositing. Uses albedo samples on triangles
and reference native roof surfaces for orientation."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import argparse
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True);a=p.parse_args();A=a.assets;groups=['roof_main','roof_secondary','wall_west','wall_east_entry'];mats=['stone_field','stone_tower','copper','utility'];tex=[np.array(Image.open(A/(s+'.png')).convert('RGB')) for s in mats]
pos=[];col=[]
for k in groups:
 d=np.load(A/(k+'.npz'));p=d['positions']*36;uv=d['uv'].mean(1);m=d['materials'];n=d['normals'].mean(1);n/=np.maximum(1e-8,np.linalg.norm(n,axis=1,keepdims=True));light=np.clip(.75+.25*(n@np.array([-.62,-.51,.59])),.56,1.)
 for i,x in enumerate(uv):
  y=int(np.clip(round((1-x[1])*511),0,511));xx=int(np.clip(round(x[0]*511),0,511));col.append(tuple(np.uint8(np.clip(tex[m[i]][y,xx]*light[i],0,255))))
 pos.extend(p)
pos=np.array(pos)
# Reference native shell only, not added mesh. Existing native wall/roof visible volume.
def refbox(lo,hi,color):
 x,y,z=lo;X,Y,Z=hi;v=np.array([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]])
 for a,b,c,d in [(0,3,7,4),(1,5,6,2),(0,4,5,1),(3,2,6,7),(4,7,6,5),(0,1,2,3)]:
  yield v[[a,b,c]],color;yield v[[a,c,d]],color
refs=list(refbox((540,396,0),(576,648,173),(156,132,100)))+list(refbox((900,396,0),(936,648,173),(156,132,100)))+list(refbox((540,396,162),(936,648,176),(99,74,51)))
pos=np.concatenate([pos,np.array([x for x,c in refs])]);col.extend(c for x,c in refs)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
def draw(name,eye,target,fov,w=1000,h=560):
 e=np.array(eye,dtype=float);f=np.array(target,dtype=float)-e;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);up=np.cross(r,f);d=pos-e;z=d@f;scale=w/(2*np.tan(np.deg2rad(fov)/2));uv=np.stack([w/2+(d@r)*scale/z,h/2-(d@up)*scale/z],axis=2)
 im=Image.new('RGB',(w,h),(104,111,113));D=ImageDraw.Draw(im);D.rectangle((0,h*.64,w,h),fill=(160,143,118));order=np.argsort(np.mean(z,axis=1))[::-1]
 for i in order:
  if z[i].min()<2:continue
  q=uv[i]
  if q[:,0].max()<0 or q[:,0].min()>w or q[:,1].max()<0 or q[:,1].min()>h:continue
  D.polygon([tuple(x) for x in q],fill=col[i])
 D.rectangle((0,0,w,38),fill=(24,31,34));D.text((12,10),'BLENDER-EVALUATED SOURCE • '+name+' • NOT GAME',font=font,fill=(245,235,216));im.save(A/('source-preview-'+name.replace(' ','-')+'.png'))
draw('root silhouette',[0,-1296,64],[0,-296,64],90)
draw('mid approach',[250,-150,70],[738,525,165],76)
draw('close compound',[400,190,115],[738,525,160],70)
