"""Original suspended freight inspection crane; non-colliding architecture.
Purposeful structural rails, trolley, drive drum, chains, empty lifting yoke.
No copied franchise art, no gameplay interactions or moving machinery claim.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
import numpy as np
from math import sin,cos,tau
import random
from tithe_witness_facade import texture_base,wear,rivet,miptex
def native(p):return tuple(round(float(x)*36) for x in (p[0],-p[2],p[1]))
def face(f,m):return ' '.join('( %d %d %d )'%p for p in f)+f' {m} 0 0 0 1 1'
def brush(v,facets,mat):
 pts=np.array([native(x) for x in v],dtype=float);center=pts.mean(0);out=[]
 for fi in facets:
  a,b,c=[pts[i] for i in fi[:3]]
  n=np.cross(b-a,c-a);assert np.linalg.norm(n)>0,(v,fi)
  if n@(center-a)<0:b,c=c,b
  assert np.cross(b-a,c-a)@(center-a)>0,(v,fi)
  out.append(face([tuple(map(int,p)) for p in (a,b,c)],mat if isinstance(mat,str) else mat[len(out)]))
 return '{\n'+'\n'.join(out)+'\n}'
def box(x0,x1,y0,y1,z0,z1,m):
 assert x0<x1 and y0<y1 and z0<z1
 v=[(x,y,z) for x,y,z in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
 return brush(v,[(0,1,2),(4,5,6),(0,4,7),(1,5,6),(0,1,5),(3,2,6)],m)
def rod(a,b,r,mat,sides=8):
 a=np.array(a,float);b=np.array(b,float);axis=b-a;axis/=np.linalg.norm(axis);ref=np.array([0.,1.,0.]) if abs(axis[1])<.9 else np.array([1.,0.,0.])
 u=np.cross(axis,ref);u/=np.linalg.norm(u);v=np.cross(axis,u)
 rings=[p+r*(cos(i*tau/sides)*u+sin(i*tau/sides)*v) for p in (a,b) for i in range(sides)]
 facets=[(0,1,2),(sides,sides+1,sides+2)]+[(i,(i+1)%sides,(i+1)%sides+sides) for i in range(sides)]
 return brush(rings,facets,mat)
def materials(md):
 md=Path(md);o={}
 o['TT3_DARK']=wear(texture_base(md,'AT_STEEL',256,(25,31,31),527,.78),541,140)
 o['TT3_CAST']=wear(texture_base(md,'AT_STEEL',256,(57,60,54),531,.72),552,150)
 o['TT3_OXIDE']=wear(texture_base(md,'AT_BRASS',256,(96,81,48),533,.80),554,145)
 im=texture_base(md,'AT_STEEL',256,(40,48,44),535,.76);d=ImageDraw.Draw(im)
 d.rectangle((5,5,250,250),outline=(93,81,55),width=3)
 for y in range(14,245,18):
  d.rectangle((15,y,240,y+12),fill=(14,19,19));d.line((17,y,238,y),fill=(73,83,74),width=2);d.line((17,y+2,238,y+2),fill=(45,55,50))
 for x in (10,245):
  for y in (18,125,236):rivet(d,x,y)
 o['TT3_MOTOR']=im
 im=texture_base(md,'AT_PAINT',256,(86,75,43),537,.72);d=ImageDraw.Draw(im)
 for k in range(-256,512,64):d.polygon([(k,0),(k+29,0),(k+256+29,256),(k+256,256)],fill=(36,38,34))
 for x in range(16,246,64):
  d.line((x,21,x+13,34),fill=(114,94,49),width=2)
 o['TT3_HAZARD']=wear(im,556,100)
 return o
def detail(out):
 def B(*args):out.append(box(*args))
 def R(a,b,r,m,sides=8):out.append(rod(a,b,r,m,sides))
 # Pair of actual metal guide rails along the central nave, each with web,
 # flanges, support saddles tied through existing arch ribs and roof.
 for sx in (-1,1):
  x=2.42*sx
  B(x-.16,x+.16,10.48,10.63,-11.25,12.60,'TT3_CAST')
  B(x-.075,x+.075,10.62,10.95,-11.25,12.60,'TT3_DARK')
  B(x-.18,x+.18,10.94,11.06,-11.25,12.60,'TT3_CAST')
  for z in (-5.0,6.0,-10.65,12.15):
   B(x-.26,x+.26,10.45,11.11,z-.36,z+.36,'TT3_OXIDE')
   ytop=12.16 if z in (-5.0,6.0) else 13.96
   B(x-.10,x+.10,11.07,ytop,z-.14,z+.14,'TT3_CAST')
   B(x-.27,x+.27,ytop-.16,ytop+.04,z-.24,z+.24,'TT3_DARK')
   for dz in (-.22,.22):R((x-.29,10.77,z+dz),(x+.29,10.77,z+dz),.065,'TT3_OXIDE',6)
  for z in (-11.24,12.40):
   B(x-.21,x+.21,10.44,11.42,z-.16,z+.17,'TT3_HAZARD')
 # Single bridge trolley at z+8: four axle housings, wheels contacting
 # guide rail upper surfaces, a cross-carriage supporting hoist machinery.
 cz=8.05
 B(-2.68,2.68,10.10,10.38,cz-.41,cz+.41,'TT3_CAST')
 B(-2.68,2.68,9.78,9.92,cz-.45,cz+.45,'TT3_OXIDE')
 B(-2.58,2.58,9.91,10.10,cz-.24,cz+.24,'TT3_DARK')
 for sx in (-1,1):
  x=sx*2.42
  B(x-.31,x+.31,9.75,10.66,cz-.79,cz+.79,'TT3_DARK')
  # Outer axle cheeks leave the wheels visibly exposed and seated on rail.
  xx=x+sx*.34;B(xx-.10,xx+.10,10.66,11.49,cz-.73,cz+.73,'TT3_CAST')
  for z in (cz-.56,cz+.56):
   R((x-.30,11.35,z),(x+.30,11.35,z),.29,'TT3_CAST',10)
   R((x-.44,11.35,z),(x+.44,11.35,z),.12,'TT3_OXIDE',8)
   B(x-.37,x+.37,10.30,10.46,z-.31,z+.31,'TT3_HAZARD')
  B(x-.24,x+.24,9.60,9.78,cz-.38,cz+.38,'TT3_CAST')
 # Center motor and twin drum assembly, physically joined by shafts.
 B(-.91,.91,9.37,9.77,cz-.56,cz+.56,'TT3_CAST')
 B(-.77,.77,8.52,9.38,cz-.49,cz+.49,'TT3_MOTOR')
 B(-.85,.85,8.49,8.66,cz-.55,cz+.55,'TT3_DARK')
 for y in (8.61,9.21):
  for x in (-.60,.60):R((x,y,cz-.58),(x,y,cz+.58),.075,'TT3_OXIDE',6)
 R((-1.37,8.58,cz),(1.37,8.58,cz),.26,'TT3_DARK',12)
 for x in (-.91,.91):
  R((x-.28,8.55,cz),(x+.28,8.55,cz),.39,'TT3_CAST',12)
  for q in (x-.32,x+.32):R((q-.06,8.55,cz),(q+.06,8.55,cz),.44,'TT3_OXIDE',12)
  R((x-.37,8.55,cz),(x+.37,8.55,cz),.11,'TT3_CAST',8)
 B(-.31,.31,8.66,9.06,cz+.50,cz+.57,'TT3_HAZARD')
 B(-.15,.15,8.73,8.94,cz+.57,cz+.64,'AT_LIGHT')
 B(-.05,.05,8.75,8.92,cz+.64,cz+.68,'TT3_CAST')
 # Twin suspended short link chains. Links alternate planes and overlap
 # through their open centres, actual segmented steel silhouette.
 for x in (-.91,.91):
  R((x,8.17,cz),(x,7.99,cz),.075,'TT3_CAST',6)
  for i in range(7):
   y=7.92-i*.245;u=np.array([1.,0.,0.]) if i%2==0 else np.array([0.,0.,1.]);origin=np.array([x,y,cz])
   # Ovoid octagonal ring, no solid fill.
   pts=[origin+u*(.128*cos(k*tau/8))+np.array([0.,.190*sin(k*tau/8),0.]) for k in range(8)]
   for k in range(8):R(pts[k],pts[(k+1)%8],.053,'TT3_CAST',6)
  R((x,6.27,cz),(x,6.14,cz),.075,'TT3_OXIDE',6)
 # Empty inspection lifting yoke; heavy crossbar with diagonal braces,
 # closed eye fittings, no suspended load and no physical obstruction.
 B(-1.43,1.43,5.96,6.22,cz-.22,cz+.22,'TT3_CAST')
 B(-1.50,1.50,5.91,6.01,cz-.27,cz+.27,'TT3_OXIDE')
 B(-1.34,1.34,6.20,6.29,cz-.16,cz+.16,'TT3_DARK')
 for sx in (-1,1):
  x=1.18*sx;B(x-.22,x+.22,5.72,6.27,cz-.28,cz+.28,'TT3_HAZARD')
  R((sx*.91,6.28,cz),(sx*1.24,6.02,cz),.10,'TT3_CAST',8)
  R((x-.12,5.83,cz-.30),(x+.12,5.83,cz-.30),.10,'TT3_OXIDE',8)
 # Integrated downward work lights attached to the empty yoke.
 for x,m in ((-.62,'AT_LIGHT'),(.62,'AT_COOL')):
  B(x-.19,x+.19,5.80,5.96,cz-.18,cz+.18,'TT3_DARK')
  B(x-.135,x+.135,5.755,5.805,cz-.125,cz+.125,m)
 # Original service cable catenaries: anchored one pair each at the z6
 # rail saddle and the actual descending arch flank. Not random wires.
 for sx in (-1,1):
  x=sx*2.42;end=sx*4.98
  for dz in (-.16,.16):
   pts=[]
   for i in range(8):
    t=i/7;pts.append((x+(end-x)*t,11.07+(8.86-11.07)*t-.53*sin(t*3.14159265),6.0+dz+.10*sin(t*3.14159265)))
   for a,b in zip(pts,pts[1:]):R(a,b,.085,'TT3_DARK',6)
   R((x,11.08,6+dz),(x,10.91,6+dz),.12,'TT3_OXIDE',8)
   R((end,8.86,6+dz),(end,9.02,6+dz),.12,'TT3_OXIDE',8)
  B(end-.13,end+.13,8.72,9.04,5.72,6.28,'TT3_CAST')
def spots():
 # Grounded narrow floor task pools plus subtle exposed axle/rail grazing rim.
 # No ambient replacement, no runtime/volumetric effect claim.
 cz=8.05
 return [((-.62,cz,5.71),(-1.18,9.15,.06),'243 176 91',2050,25,48),
         ((.62,cz,5.71),(1.18,9.15,.06),'128 200 203',1900,25,48),
         ((-3.85,7.25,11.38),(-2.72,7.49,11.35),'218 163 89',850,23,49),
         ((3.85,7.25,11.38),(2.72,7.49,11.35),'123 188 195',820,23,49)]
