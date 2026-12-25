#!/usr/bin/env python3
'''Original Arrakis R3 environment art, exact old physical world + no-clip details.
No external imagery, game models, franchise artwork, or audio. Native VHLT lightmaps.
'''
import argparse,hashlib,json,math,subprocess,re
from pathlib import Path
from struct import pack
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from collections import Counter
ROOT=Path(__file__).resolve().parent
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TAU=math.tau
MATS={'AR_SAND':(189,148,103),'AR_ROCK':(160,119,84),'AR_FLOOR':(157,129,99),'AR_PLASTER':(204,177,139),'AR_COPPER':(112,78,50),'AR_DARK':(50,58,56),'AR_TRIM':(100,77,52),'AR_FABRIC':(176,143,96),'AR_GRATE':(70,77,72),'AR_LAMP':(172,216,198),'SKY':(177,172,151)}

def point(x,z,y=0):return tuple(round(v*36) for v in (x,-z,y))
def box(lo,hi,texture):
 x,y,z=lo;X,Y,Z=hi;assert x<X and y<Y and z<Z,(lo,hi)
 faces=[((x,y,z),(x,Y,z),(x,Y,Z)),((X,y,z),(X,y,Z),(X,Y,Z)),((x,y,z),(x,y,Z),(X,y,Z)),((x,Y,z),(X,Y,z),(X,Y,Z)),((x,y,z),(X,y,z),(X,Y,z)),((x,y,Z),(x,Y,Z),(X,Y,Z))]
 return '{\n'+'\n'.join(' '.join('( %d %d %d )'%p for p in f)+f' {texture} 0 0 0 1 1' for f in faces)+'\n}'
def entity(classname,**props):return '{\n'+f'"classname" "{classname}"\n'+'\n'.join(f'"{k}" "{v}"' for k,v in props.items())+'\n}'
def tri_prism(vertices,base,mat):
 top=[point(x,z,y) for x,z,y in vertices];det=(top[1][0]-top[0][0])*(top[2][1]-top[0][1])-(top[1][1]-top[0][1])*(top[2][0]-top[0][0]);
 if det<0:top[1],top[2]=top[2],top[1]
 bottom=[(x,y,round(base*36)) for x,y,_ in top];faces=[tuple(bottom),tuple(reversed(top))]
 for i in range(3):j=(i+1)%3;faces.append((bottom[i],top[i],top[j]))
 return '{\n'+'\n'.join(' '.join('( %d %d %d )'%p for p in f)+f' {mat} 0 0 0 4 4' for f in faces)+'\n}'
def prism_xz(poly,y0,y1,mat,scale=1):
 # Convex polygon footprint, uniform vertical extrusion. Counter-clockwise native XY.
 top=[point(x,z,y1) for x,z in poly];det=sum(top[i][0]*top[(i+1)%len(top)][1]-top[(i+1)%len(top)][0]*top[i][1] for i in range(len(top)))
 if det<0:top.reverse()
 bottom=[(x,y,round(y0*36)) for x,y,_ in top];faces=[tuple(bottom[:3]),tuple(reversed(top[:3]))]
 for i in range(len(top)):j=(i+1)%len(top);faces.append((bottom[i],top[i],top[j]))
 return '{\n'+'\n'.join(' '.join('( %d %d %d )'%p for p in f)+f' {mat} 0 0 0 {scale} {scale}' for f in faces)+'\n}'
def slanted_member(start,end,width,depth,mat):
 # Original structural strip in x/y, extruded in z. All geometry noncolliding.
 x,y,z=start;X,Y,Z=end;assert abs(z-Z)<1e-6
 dx,dy=X-x,Y-y;n=math.hypot(dx,dy);px=-dy/n*width/2;py=dx/n*width/2
 q=[(x+px,y+py),(X+px,Y+py),(X-px,Y-py),(x-px,y-py)]
 pts=[point(a,z-depth/2,b) for a,b in q];other=[point(a,z+depth/2,b) for a,b in q]
 # orient planes by centroid; VHLT plane normals point inward per canonical box.
 allp=np.array(pts+other,dtype=float);center=allp.mean(0);faces=[tuple(pts[:3]),tuple(other[:3])]
 for i in range(4):j=(i+1)%4;faces.append((pts[i],other[i],other[j]))
 out=[]
 for f in faces:
  a,b,c=np.array(f,dtype=float);n=np.cross(b-a,c-a)
  if np.dot(n,center-a)<0:f=tuple(reversed(f))
  out.append(' '.join('( %d %d %d )'%t for t in f)+f' {mat} 0 0 0 1 1')
 return '{\n'+'\n'.join(out)+'\n}'

def noise(u,v,rng):
 n=np.zeros_like(u)
 for i in range(15):
  x,y=rng.integers(1,35,2);n+=rng.uniform(.5,2.1)*np.sin(x*u+y*v+rng.uniform(0,TAU))/(1+i*.08)
 return n

def material(name,size):
 rng=np.random.default_rng(sum(ord(c) for c in name)*18271+27);y,x=np.mgrid[0:size,0:size];u=x/size*TAU;v=y/size*TAU;grain=rng.normal(0,1,(size,size));n=noise(u,v,rng);base=np.array(MATS[name],dtype=float)
 if name=='AR_SAND':
  phase=17*v+3*u+.8*np.sin(2*u-v)+.28*np.sin(5*u+3*v);r=np.sin(phase);m=5*np.exp(-((r-.7)/.30)**2)-7*np.exp(-((r+.82)/.32)**2)+2*n+3*grain
 elif name=='AR_FLOOR':
  # Compact terrace, no regular block grid. Faint mineral aggregate and wind abrasion.
  fleck=np.maximum(0,(np.sin(35*u+21*v)+np.cos(29*v-31*u)-1.5))*7
  m=1.6*n+3*grain+fleck+3*np.sin(19*v+3*u+.4*np.sin(3*u))
 elif name=='AR_ROCK':
  layer=13*v+.68*np.sin(u*2)+.32*np.sin(u*5+v);seam=np.exp(-(np.sin(layer)/.20)**2);m=7*np.sin(layer)-9*seam+1.5*n+4*grain
 elif name=='AR_PLASTER':
  # Wind-worn lime/clay panels; narrow seam once per tile, gentle erosion at base.
  seam=np.exp(-(np.sin(v*.5)/.065)**2);m=1.9*n+2.2*grain-14*seam-4*np.maximum(0,np.sin(v-.9))
 elif name in ('AR_COPPER','AR_TRIM','AR_DARK'):
  grain2=np.sin(31*u+3*np.sin(v*2));m=2*n+3*grain+3*grain2+4*np.sin(v*3)
 elif name=='AR_FABRIC':m=4*np.sin(31*u)+3*np.sin(31*v)+2*n+2*grain
 elif name=='AR_GRATE':m=12*np.sign(np.sin(8*u))*np.sign(np.sin(8*v))+2*n+grain
 elif name=='AR_LAMP':m=4*np.sin(6*u)+grain
 else:m=np.zeros_like(u)
 rgb=np.clip(base+m[...,None]*np.array([1,.84,.69]),0,255).astype('uint8');im=Image.fromarray(rgb);h=m/45;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.35;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.35;norm=np.stack([-dx,-dy,np.ones_like(h)],2);norm/=np.linalg.norm(norm,axis=2,keepdims=True)
 return im,Image.fromarray(np.uint8((norm*.5+.5)*255))
def label(title,sub,accent):
 im=Image.new('RGB',(256,128),(77,68,54));d=ImageDraw.Draw(im);d.rectangle((4,4,251,123),outline=(169,144,104),width=3);d.rectangle((12,12,243,116),fill=(43,48,44));d.rectangle((12,12,243,18),fill=accent)
 d.text((128,53),title,font=ImageFont.truetype(FONT,24),fill=(230,209,171),anchor='mm');d.text((128,90),sub,font=ImageFont.truetype(FONT,13),fill=accent,anchor='mm')
 for x in (8,247):
  for y in (8,119):d.ellipse((x-2,y-2,x+2,y+2),fill=(210,191,153))
 return im,Image.new('RGB',im.size,(128,128,255))
def miptex(name,image):
 w,h=(256,128) if name.startswith('AR_SIGN') else (128,128);im=image.resize((w,h),Image.Resampling.LANCZOS);pal=im.quantize(colors=256,dither=Image.Dither.NONE);p=bytes(pal.getpalette()[:768]).ljust(768,b'\0');levels=[im.resize((w>>i,h>>i),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE).tobytes() for i in range(4)];o=[];n=40
 for l in levels:o.append(n);n+=len(l)
 return pack('<16s6I',name.encode(),w,h,*o)+b''.join(levels)+pack('<H',256)+p+b'\0\0'
def skybox(out,size=512):
 # Continuous directional gradient across cubemap faces. Sun disc/halo confined
 # to one side with no seam contact; all sides share dusty horizon/blue zenith.
 y,x=np.mgrid[0:size,0:size];u=x/(size-1)*2-1;v=1-y/(size-1)*2
 for j,side in enumerate(('ft','rt','bk','lf','up','dn')):
  if side in ('up','dn'):
   elev=np.arctan2(np.full_like(u,1 if side=='up' else -1),np.sqrt(u*u+v*v));az=np.arctan2(v,u)
  else:elev=np.arctan2(v,np.sqrt(1+u*u));az=j*math.pi/2+np.arctan(u)
  f=np.clip((elev+.04)/.92,0,1);f=f*f*(3-2*f);horizon=np.array([229,186,133]);zenith=np.array([83,120,136]);col=horizon+(zenith-horizon)*f[...,None]
  # Narrow horizontal dust/cloud strata, smooth across azimuth, physically subtle.
  band=(np.exp(-((elev-.13-.014*np.sin(4*az))/.055)**2)*.22+np.exp(-((elev-.31-.015*np.sin(5*az+.8))/.036)**2)*.13)*np.clip(.6+.4*np.cos(az*2+.4),0,1)
  col=col*(1-band[...,None])+np.array([235,208,171])*band[...,None]
  if side=='ft':
   d=np.hypot((u+.32)*.85,v-.36);halo=np.exp(-(d/.27)**2)*.36;disc=np.exp(-(d/.043)**8)*.72;light=halo+disc;col=col*(1-light[...,None])+np.array([255,244,207])*light[...,None]
  if side=='dn':col[:]=[211,167,119]
  Image.fromarray(np.uint8(np.clip(col,0,255))).save(out/('arrakis'+side+'.tga'))

def original_world(layout):
    world=['{','"classname" "worldspawn"','"mapversion" "100"','"wad" "arrakis.wad"','"skyname" "arrakis"','"message" "ARRAKIS BASIN"']
    def B(x,z,y,m,scale=1):
        b=box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),m)
        if scale!=1:b=b.replace(f'{m} 0 0 0 1 1',f'{m} 0 0 0 {scale} {scale}')
        world.append(b)
    B([-46,46],[-63,47],[-2,-.05],'AR_SAND');B([-46,46],[-63,47],[34,35],'SKY')
    for x in ([-46,-45],[45,46]):B(x,[-63,47],[-.05,34],'SKY')
    for z in ([-63,-62],[46,47]):B([-45,45],z,[-.05,34],'SKY')
    # Solid rock terrace fills near ground; distant dunes are sloped brushes.
    B([-45,45],[-29,46],[-.05,0],'AR_ROCK',4)
    # Connected triangular brush heightfield. Broad dunes overlap in
    # silhouette and avoid rectangular hill blocks. Behind the parapet.
    xs=[-45,-35,-24,-12,0,12,24,35,45];zs=[-62,-55,-48,-41,-34,-30]
    def dune(x,z):
        side=min(1,(abs(x)/32)**1.8)
        broad=2.4+2.4*math.sin((x/15+z/11)*1.2)+1.6*math.cos((z+52)/5)
        edge=.45 if z>=-34 else 1
        return max(.12,min(7.2,(broad+side*1.7)*edge))
    for ix in range(len(xs)-1):
        for iz in range(len(zs)-1):
            x,X=xs[ix:ix+2];z,Z=zs[iz:iz+2]
            a,b,c,d=[(xx,zz,dune(xx,zz)) for xx,zz in [(x,z),(X,z),(X,Z),(x,Z)]]
            world.append(tri_prism([a,b,c],-.05,'AR_SAND'));world.append(tri_prism([a,c,d],-.05,'AR_SAND'))
    # Parapet separates safe observer from far field. Rock shelter and shade
    # structures leave direct, dry paths around their central support.
    B([-45,45],[-30,-29],[0,1.35],'AR_ROCK')
    for x in ([-25,-24],[-12,-11]):B(x,[4,12],[0,4.4],'AR_PLASTER')
    B([-25,-11],[4,12],[4.2,4.6],'AR_COPPER')
    B([-24,-12],[3.7,4.1],[0,3.6],'AR_ROCK')
    for x in ([-20,-19],[-7,-6]):B(x,[22,31],[0,5.0],'AR_PLASTER')
    B([-20,-6],[22,31],[4.7,5.2],'AR_PLASTER')
    for x in ([15,16],[25,26]):B(x,[-18,-11],[0,4.8],'AR_PLASTER')
    B([15,26],[-18,-11],[4.5,4.9],'AR_COPPER')
    # Smooth, monumental walls at the departure terrace.
    for x in ([-39,-34],[-26,-21]):B(x,[-28,-26],[0,7.5],'AR_PLASTER')
    B([-39,-21],[-28,-26],[6.9,7.7],'AR_PLASTER')
    B([-39.35,-33.65],[-25.95,-25.65],[0,.42],'AR_COPPER');B([-26.35,-20.65],[-25.95,-25.65],[0,.42],'AR_COPPER')
    for x in (-38,-36,-24,-22):B([x-.18,x+.18],[-26.3,-25.72],[.4,7.6],'AR_COPPER')
    for x in (-19,-8,16,25):
        for y in (1.3,2.6,3.9):B([x-.12,x+.12],[21.8,22.0] if x<0 else [-11.1,-10.9],[y,y+.15],'AR_DARK')
    # Stone flanks establish nearer silhouettes without blocking authored
    # arrival / water / shelter / lookout / station routes.
    for x,z,w,h in [(-38,24,5,4),(-37,5,6,5),(-38,-14,5,6),(37,22,5,4),(37,1,6,5),(36,-17,7,6)]:
        B([x-w/2,x+w/2],[z-3,z+3],[0,h*.46],'AR_ROCK',3)
        B([x-w*.37,x+w*.40],[z-2,z+2],[h*.46,h*.78],'AR_ROCK',3)
        B([x-w*.21,x+w*.27],[z-1.3,z+1.3],[h*.78,h],'AR_ROCK',3)

    l=layout
    for p in l['heroProps'].values():
        f=p['foundation'];B(f['x'],f['z'],f['y'],'AR_DARK');B(f['x'],f['z'],[f['y'][1],f['y'][1]+.06],'AR_COPPER')
    world.append('}')
    return world

def printed(x,z,y,name):
 lines=box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),'AR_TRIM').splitlines();u,v,top=point(x[0],z[0],y[1]);end,back,bottom=point(x[1],z[1],y[0]);sx=(end-u)/256;sy=(top-bottom)/128
 lines[3]=lines[3].split(' AR_TRIM')[0]+f' {name} {-u/sx:.6f} {top/sy:.6f} 0 {sx:.6f} {sy:.6f}'
 return '\n'.join(lines)
def details():
 out=[];counts=Counter()
 def B(x,z,y,m):out.append(box(point(x[0],z[1],y[0]),point(x[1],z[0],y[1]),m));counts[m]+=1
 def P(x,z,y,n):out.append(printed(x,z,y,n));counts[n]+=1
 def S(x0,y0,x1,y1,z,w,d,m):out.append(slanted_member((x0,y0,z),(x1,y1,z),w,d,m));counts[m]+=1
 def T(vertices,base,m):out.append(tri_prism(vertices,base,m));counts[m]+=1
 # Main inhabited terraces: structural bands, roof beams, diagonal ribs,
 # inset dark ventilation panels and a visible purpose at every quest stop.
 # Walls/supports occupy original footprints; new face trim protrudes only ~0.15m.
 stations=[(-20,-6,22,31,5.2,'AR_SIGN_WATER'),(-25,-11,4,12,4.6,'AR_SIGN_SHADE'),(15,26,-18,-11,4.9,'AR_SIGN_STATION')]
 for left,right,z0,z1,h,sign in stations:
  # Roof top edge and alternating beam teeth, no floor geometry across entrances.
  for z in (z0+.3,z1-.3):
   B([left-.10,right+.10],[z-.19,z+.19],[h,h+.28],'AR_TRIM')
   B([left+.7,right-.7],[z-.09,z+.09],[h+.28,h+.39],'AR_COPPER')
  for x in (left+.3,right-.3):
   B([x-.20,x+.20],[z0-.10,z1+.10],[h-.10,h+.27],'AR_TRIM')
   for z in (z0+.6,(z0+z1)/2,z1-.6):
    B([x-.30,x+.30],[z-.18,z+.18],[h-.18,h+.40],'AR_COPPER')
   # thin exterior stone/metal bands along an original support, not doorway.
   for y in (.22,2.1,h-.55):B([x-.29,x+.29],[z0-.08,z1+.08],[y,y+.15],'AR_TRIM')
  for x in np.linspace(left+1.4,right-1.4,6):
   B([x-.11,x+.11],[z0+.2,z1-.2],[h-.36,h-.23],'AR_COPPER')
   B([x-.18,x+.18],[z0+.25,z0+.65],[h-.58,h-.23],'AR_TRIM')
  # Two diagonal face members and top fascia frame the physical opening.
  S(left+.7,h-.8,left+2.6,h-.25,z1+.08,.22,.20,'AR_COPPER')
  S(right-.7,h-.8,right-2.6,h-.25,z1+.08,.22,.20,'AR_COPPER')
  mid=(left+right)/2;P([mid-2.5,mid+2.5],[z1+.10,z1+.21],[h-.95,h+.03],sign)
  for x in (mid-2.85,mid+2.85):
   B([x-.12,x+.12],[z1+.08,z1+.23],[h-.85,h+.08],'AR_TRIM')
   B([x-.07,x+.07],[z1+.23,z1+.28],[h-.72,h-.14],'AR_LAMP')
 # Entry water rack: original physical rack retained and visible. Above it
 # a frame and dark service trunk visually connect the mechanical installation.
 for x in (-19.4,-7.6):
  B([x-.30,x+.30],[22.0,22.26],[1.0,4.55],'AR_GRATE')
  for y in (1.0,2.25,3.55,4.40):B([x-.34,x+.34],[22.26,22.36],[y,y+.16],'AR_COPPER')
 B([-18.8,-7.8],[22.2,22.54],[3.75,4.18],'AR_DARK')
 for x in (-17.5,-15.0,-11.8,-9.6):B([x-.16,x+.16],[22.15,22.61],[3.62,4.30],'AR_TRIM')
 # Shade sanctuary: fabric-like canopy ribs suspended above standing route.
 for za,zb in ((5.15,7.05),(7.35,9.25),(9.55,11.15)):
  B([-23.7,-12.3],[za,zb],[3.91,4.02],'AR_FABRIC')
 for z in (5.0,7.2,9.4,11.3):
  B([-24.15,-11.85],[z-.12,z+.12],[4.05,4.22],'AR_COPPER')
  for x in (-23.8,-12.2):B([x-.14,x+.14],[z-.19,z+.19],[3.83,4.25],'AR_TRIM')
 # Station side cabinets are mounted above eye level to original outer wall.
 for x in (15.8,25.2):
  B([x-.29,x+.29],[-16.4,-12.5],[2.25,4.05],'AR_DARK')
  for z in (-16.0,-14.5,-13.0):
   B([x-.33,x+.33],[z-.10,z+.10],[2.31,4.08],'AR_COPPER')
  for y in (2.43,3.1,3.77):B([x-.35,x+.35],[-16.3,-12.6],[y,y+.12],'AR_GRATE')
 # Exit gate: original two massive monoliths receive inward-looking tapered
 # relief, layered horizontal cornice and a clear header. No obstruction in gate.
 for xa,xb in ((-39,-34),(-26,-21)):
  B([xa-.12,xb+.12],[-26.05,-25.72],[.42,.85],'AR_TRIM')
  B([xa-.08,xb+.08],[-26.06,-25.71],[6.40,6.70],'AR_COPPER')
  for x in (xa+.55,xb-.55):
   B([x-.17,x+.17],[-26.12,-25.76],[.85,6.42],'AR_TRIM')
   S(x,1.05,(xa+xb)/2,6.0,-25.72,.24,.18,'AR_COPPER')
  B([xa+.8,xb-.8],[-26.08,-25.79],[2.1,4.65],'AR_GRATE')
  for y in (2.1,3.35,4.52):B([xa+.70,xb-.70],[-25.79,-25.66],[y,y+.14],'AR_COPPER')
 P([-33.5,-26.5],[-25.95,-25.73],[6.88,7.92],'AR_SIGN_EXIT')
 B([-39.5,-20.5],[-28.10,-25.87],[7.72,8.05],'AR_TRIM')
 B([-38.9,-21.1],[-28.04,-26.02],[8.05,8.28],'AR_COPPER')
 # Faceted stone skirts around existing flanks. Detail geometry is confined
 # to marginal volumes, with tapered triangles wrapping the old squared rock.
 for x,z,w,h in [(-38,24,5,4),(-37,5,6,5),(-38,-14,5,6),(37,22,5,4),(37,1,6,5),(36,-17,7,6)]:
  for i in range(8):
   a=i*TAU/8;b=(i+1)*TAU/8;rx=w*.60;rz=3.45
   # Sloping irregular mantle meets solid lower core; no walkable route here.
   p=(x+rx*math.cos(a),z+rz*math.sin(a),.28+h*.08*(1+math.sin(i*2.7)))
   q=(x+rx*math.cos(b),z+rz*math.sin(b),.28+h*.08*(1+math.sin((i+1)*2.7)))
   c=(x+w*.19*math.cos((a+b)/2),z+1.2*math.sin((a+b)/2),h*.89+.24*math.sin(i*1.9))
   T([p,q,c],.05,'AR_ROCK')
 # Only far flank ridges, well outside centerline sightlines and sandworm.
 for x,z in [(-43,-40),(42,-39),(-43,-53),(43,-53)]:
  for i in range(4):
   a=i*TAU/4;b=(i+1)*TAU/4;p=(x+1.3*math.cos(a),z+3.1*math.sin(a),2.3);q=(x+1.3*math.cos(b),z+3.1*math.sin(b),2.3);c=(x+.1,z-.3,4.8+1.3*math.sin(i))
   T([p,q,c],.06,'AR_ROCK')
 # Parapet restrained trim and angular end pylons. Keep center +/-9m open
 # and height below horizon to retain the accepted V33 creature silhouette.
 for x0,x1 in ((-44,-16),(16,44)):
  B([x0,x1],[-29.98,-28.95],[1.30,1.53],'AR_TRIM')
  for x in np.linspace(x0+2,x1-2,5):B([x-.22,x+.22],[-30.0,-28.85],[1.30,1.95],'AR_COPPER')
 return out,dict(counts)

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--tools',type=Path);a=p.parse_args();out=a.output;out.mkdir(parents=True,exist_ok=True);mats=out/'materials';mats.mkdir(exist_ok=True);sky=out/'sky';sky.mkdir(exist_ok=True);layout=json.loads((ROOT/'view/arrakis-layout.json').read_text());manifest=[];chunks=[];entries=[];pos=12
 im={n:material(n,1024 if n in ('AR_ROCK','AR_FLOOR') else 256 if n=='SKY' else 512) for n in MATS}
 for key,title,sub,accent in [('AR_SIGN_WATER','ВОДНЫЙ ПУНКТ','РЕЗЕРВ / 01',(113,177,167)),('AR_SIGN_SHADE','УКРЫТИЕ','КАМЕНЬ / 02',(222,178,107)),('AR_SIGN_STATION','КОНДЕНСАТОР','РАСПРЕДЕЛЕНИЕ / 03',(113,177,167)),('AR_SIGN_EXIT','ВЫХОД','ТЕРРАСА / 04',(222,178,107))]:im[key]=label(title,sub,accent)
 for name,(diff,norm) in im.items():
  for suffix,image in [('',diff),('_normal',norm)]:
   q=mats/(name+suffix+'.tga');image.save(q);manifest.append({'file':q.name,'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'bytes':q.stat().st_size})
  tex=miptex(name,diff);chunks.append(tex);entries.append(pack('<iiiBBH16s',pos,len(tex),len(tex),67,0,0,name.encode()));pos+=len(tex)
 (out/'arrakis.wad').write_bytes(pack('<4sii',b'WAD3',len(entries),pos)+b''.join(chunks)+b''.join(entries));(mats/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');skybox(sky)
 old=original_world(layout);(out/'baseline-world.map').write_text('\n'.join(old)+'\n',encoding='ascii');world=list(old)
 # Only texture mapping on exact terrace slab, not geometry; native plane strings unchanged.
 floor=box(point(-45,46,-.05),point(45,-29,0),'AR_ROCK').replace('AR_ROCK 0 0 0 1 1','AR_ROCK 0 0 0 4 4');assert world.count(floor)==1;world[world.index(floor)]=floor.replace('AR_ROCK','AR_FLOOR')
 detail,counts=details();world.extend(['{','"classname" "func_detail"','"zhlt_detaillevel" "1"','"zhlt_noclip" "1"',*detail,'}'])
 x,y,z=layout['spawn'];world.append(entity('info_player_start',origin=' '.join(map(str,point(x,z,y))),angle=90))
 world.append(entity('light_environment',origin='0 0 1000',angle=120,pitch=-32,_light='255 205 151 245'))
 for x,z,y,c,power in [(0,35,10,'240 201 156',250),(-13,25,3.9,'150 207 204',225),(13,21,5,'219 194 155',170),(-18,8,3.4,'144 177 194',210),(0,-7,7,'247 207 159',230),(18,-12,4.0,'146 202 199',260),(0,-45,18,'247 194 136',620),(-30,-25,6.5,'241 189 112',245)]:world.append(entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {power}'))
 for k,(x,z,y,tx,tz,ty,c,power) in enumerate([(-13,30.75,4.7,-13,26,1,'142 207 201',350),(-18,11.8,4.1,-18,8,1,'136 177 197',320),(20.5,-11.15,4.4,18,-12,.8,'147 212 198',390),(-30,-25.8,7.2,-30,-24,1.5,'245 181 104',300)]):
  tag='arrakis_r3_spot_'+str(k);world.append(entity('info_target',targetname=tag,origin=' '.join(map(str,point(tx,tz,ty)))));world.append(entity('light_spot',origin=' '.join(map(str,point(x,z,y))),target=tag,_light=f'{c} {power}',_cone=28,_cone2=50))
 (out/'arrakis_basin.map').write_text('\n'.join(world)+'\n',encoding='ascii');(out/'source-counts.json').write_text(json.dumps({'detailBrushes':len(detail),'byMaterial':counts,'exactOriginalWorldPhysicalBrushes':len([s for s in old if s.startswith('{\n')]),'lights':8,'spots':4},indent=2)+'\n');print('ARRAKIS R3 SOURCE',len(detail),counts)
 if a.tools:
  for tool,args in [('hlcsg',['-wadinclude','arrakis.wad']),('hlbsp',[]),('hlvis',['-full']),('hlrad',['-extra'])]:
   with (out/(tool+'.out')).open('wb') as log:subprocess.run([str((a.tools/tool).resolve()),'-threads','2',*args,'arrakis_basin.map'],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':main()
