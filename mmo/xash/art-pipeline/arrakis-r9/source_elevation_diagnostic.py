#!/usr/bin/env python3
'''Technical offline orthographic source-elevation diagnostic from exported Blender
triangles and their actual UV source materials. Not a game screenshot/engine render.'''
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--assets',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);args=parser.parse_args();p=args.assets;out=args.out;out.mkdir(parents=True,exist_ok=True);tex=[np.array(Image.open(p/n).convert('RGB')) for n in ('stone_westhalf.png','stone_easthalf.png','copper_patina.png','ceramic_utility_atlas.png')]
def source_view(group,w,h):
 q=np.load(p/(group+'_facade.npz'));P=q['positions'];N=q['normals'];U=q['uv'];M=q['materials'];bg=np.zeros((h,w,3),float)+[43,39,34];zbuf=np.full((h,w),-1e9)
 if group=='east':x=(P[:,:,1]+31)*w/9;dep=P[:,:,0];yy=(5.25-P[:,:,2])*h/5.25;light=np.array([.88,-.25,.44]);
 else:x=(P[:,:,0]+20)*w/14;dep=-P[:,:,1];yy=(5.25-P[:,:,2])*h/5.25;light=np.array([.18,-.89,.42]);# source opening remains empty
  # Existing native sign is not part of new Blender model; indicate preserved
  # opening/reference wall in source diagram, never pretend it is new art.
 light/=np.linalg.norm(light);xy=np.stack([x,yy],axis=-1)
 for i,t in enumerate(xy):
  x0=max(0,int(np.floor(t[:,0].min())));x1=min(w-1,int(np.ceil(t[:,0].max())));y0=max(0,int(np.floor(t[:,1].min())));y1=min(h-1,int(np.ceil(t[:,1].max())));den=np.cross(t[1]-t[0],t[2]-t[0]);
  if abs(den)<1e-8 or x0>x1 or y0>y1:continue
  yy0,xx0=np.mgrid[y0:y1+1,x0:x1+1];v=np.stack([xx0+.5-t[0,0],yy0+.5-t[0,1]],axis=-1);u=(v[:,:,0]*(t[2,1]-t[0,1])-v[:,:,1]*(t[2,0]-t[0,0]))/den;v1=((t[1,0]-t[0,0])*v[:,:,1]-(t[1,1]-t[0,1])*v[:,:,0])/den;w0=1-u-v1;dd=w0*dep[i,0]+u*dep[i,1]+v1*dep[i,2];mask=(u>=-1e-6)&(v1>=-1e-6)&(w0>=-1e-6)&(dd>zbuf[y0:y1+1,x0:x1+1]);
  if not mask.any():continue
  uv=w0[...,None]*U[i,0]+u[...,None]*U[i,1]+v1[...,None]*U[i,2];norm=w0[...,None]*N[i,0]+u[...,None]*N[i,1]+v1[...,None]*N[i,2];norm/=np.maximum(np.linalg.norm(norm,axis=-1,keepdims=True),1e-6);shade=np.clip(.75+.25*(norm@light),.57,1.05);im=tex[M[i]];colors=im[np.clip(np.int32((1-uv[:,:,1])*511),0,511),np.clip(np.int32(uv[:,:,0]*511),0,511)]*shade[...,None];dst=bg[y0:y1+1,x0:x1+1];dst[mask]=colors[mask];zz=zbuf[y0:y1+1,x0:x1+1];zz[mask]=dd[mask]
 return Image.fromarray(np.uint8(np.clip(bg,0,255)))
W,H=1180,800;im=Image.new('RGB',(W,H),(31,31,29));d=ImageDraw.Draw(im);f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';big=ImageFont.truetype(f,25);small=ImageFont.truetype(f,15);d.text((20,12),'ARRAKIS / WATER DEPOT · ORIGINAL BLENDER SOURCE ELEVATIONS',font=big,fill=(229,205,170));d.text((20,47),'Technical UV/geometry inspection · not an in-game screenshot · exact physical wall retained',font=small,fill=(190,190,182));east=source_view('east',1120,440);im.paste(east,(30,76));d.text((30,520),'EAST SERVICE ELEVATION · stone courses / tapered ribs / pressure network / ceramic reserve ledger',font=small,fill=(224,206,176));front=source_view('entry',1120,215);im.paste(front,(30,547));d.text((W//2-100,625),'EXISTING OPEN ENTRY',font=small,fill=(178,177,166));d.text((W//2-83,651),'SIGN PRESERVED',font=small,fill=(178,177,166));d.text((30,765),'SOUTH ENTRY · original endcaps / side fascia; central opening and sign not modified',font=small,fill=(224,206,176));im.save(out/'water-depot-source-elevation.png')
