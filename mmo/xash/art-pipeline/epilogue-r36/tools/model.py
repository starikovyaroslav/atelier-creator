"""Blender 4.3.2. R36 · After Shift. World XYZ = east, north, up in metres."""
import bpy,math,random,json
from math import sin,cos,pi,tau
import numpy as np
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
bpy.context.preferences.filepaths.save_version=0
rng=random.Random(3611);rand=rng.uniform
mats={}
for path in sorted(Path('art').glob('*.png')):
 m=bpy.data.materials.new(path.stem);m.use_nodes=True;t=m.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(path.resolve()));n.image.pack()
 bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.85;t.links.new(n.outputs[0],bs.inputs[0]);mats[path.stem]=m
groups=[]
def begin(slot,name,anchor):
 global co
 co=bpy.data.collections.new(name);sc.collection.children.link(co);groups.append((slot,name,anchor,co))
def form(name,p,f,material,uv=None,smooth=False):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([xf(*v) for v in p],[],f);mesh.update()
 assert not mesh.validate(),name
 ob=bpy.data.objects.new(name,mesh);co.objects.link(ob)
 layer=mesh.uv_layers.new(name='Cut / strata')
 for i,poly in enumerate(mesh.polygons):
  ma=material if type(material)==str else material[i]
  if not mesh.materials.get(ma):mesh.materials.append(mats[ma])
  poly.material_index=mesh.materials.find(ma);poly.use_smooth=smooth
  mapped=uv[i] if uv else [(0,0),(1,0),(1,1),(0,1)]
  for j,k in enumerate(poly.loop_indices):layer.data[k].uv=mapped[j]
 return ob
def beam(a,b,w,h,m='brass',name='Extrusion'):
 a,b=Vector(a),Vector(b);d=(b-a).normalized()
 u=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((0,1,0))).normalized();v=d.cross(u)
 p=[q+u*w*i*.5+v*h*j*.5 for q in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 form(name,p,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
# The local x coordinate runs right along each face. Local -y points toward the viewer.
def box(x,y,z,w,d,h,m,name="Rib"):beam((x,y,z-h/2),(x,y,z+h/2),w,d,m,name)
def xf(u,d,h):
 x,y,a=axis
 return (x+u*cos(a)-d*sin(a),y+d*cos(a)+u*sin(a),h)
def face(x,d,z,w,h,m,flip=False):
 p=[(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)]
 form('Enamel / '+m,p,[(3,2,1,0) if flip else (0,1,2,3)],m)
def disc(u,d,z,r,n,col,rot=0):
 p=[(u,d,z)]+[(u+r*cos(i*tau/n+rot),d,z+r*sin(i*tau/n+rot)) for i in range(n)]
 form('Cast seal',p,[(0,i+1,1+(i+1)%n) for i in range(n)],col,[[(.5,.5)]+[(.5+.5*cos(a*tau/n),.5+.5*sin(a*tau/n)) for a in (j,j+1)] for j in range(n)])
def link(a,b,d,w,m,t=.065):
 beam((a[0],d,a[1]),(b[0],d,b[1]),t,w,m)
def floor(x0,x1,y0,y1,m):
 form('Inlaid guide',[(x0,y0,.011),(x1,y0,.011),(x1,y1,.011),(x0,y1,.011)],[(0,1,2,3)],m)
faces=json.load(open('base/epilogue-native-faces.json'))
def rect(f):return [round(p*36) for p in f['min']+f['max']]
panes=json.load(open('kit/panels.json'))
for j in range(8):
 sign=-1 if j<4 else 1;Z=(-15,-5,5,15)[j%4];tag='sector'+str(j)
 begin(16+j,'hab'+str(j+1),[sign*14.45,3.15,Z])
 axis=(sign*547/36,-Z,-sign*pi/2)
 col=['oxide','claret','basalt','ochre','claret','oxide','umber','ochre'][j]
 # Surveyed seven masonry regions plus two protruding AT_LIGHT rectangles.
 cuts=[]
 for f in faces:
  x,h,z,X,H,t=rect(f)
  if x!=X or x*sign not in (547,543) or abs((z+t)/2-36*Z)>112 or f['normal'][0]!=-sign:continue
  u=sign*((z+t)/72-Z);w=(t-z)/36
  cuts.append((x,h,z,X,H,t))
  if x*sign==547:
   face(u,-.009,(h+H)/72,w-.004,(H-h)/36-.004,tag if h==0 else col if h==194 else 'basalt')
  else:
   # Leave the luminous BSP visible between the physical slats.
   for k in range(1,6):
    face(u,-4/36-.01,(h+(H-h)*k/6)/36,w-.006,.039,'black')
   for k in (-.44,0,.44):face(u+k*w,-4/36-.014,4.5,.048,(H-h)/36-.013,'brass')
 assert len(cuts)==7,(j,cuts)
 # Closed return walls and roofs, same BSP depths. No doorway props.
 for s in [-1,1]:
  old=axis
  xx,yy,H=xf(s*112/36,101/36,0)
  axis=(xx,yy,old[2]+s*pi/2)
  face(0,-.011,1.8,202/36-.018,3.58,tag)
  face(0,-.01,5.8,202/36-.018,4.38,'basalt')
  for k in [-2.52,-1.58,0,1.58,2.52]:
   box(k,-.12,6.1,.185,.24,3.64,col)
   box(k,-.247,6.07,.057,.04,3.57,'brass')
  for k in [-1,1]:
   for h in [5.45,5.75,6.05,6.35]:box(k*.84,-.078,h,1.12,.13,.18,'black')
  axis=old
 # Upper service galleries, leaded arches, oxidised risers, different equipment families.
 for s in [-1,1]:
  u=s*57.5/36
  for k in [-1,1]:
   box(u+.72*k,-.19,4.99,.145,.38,1.33,'basalt')
   box(u+.72*k,-.394,5,.056,.04,1.32,'brass')
   pts=[(u+k*a,5.49+b*(1+.055*(j%4))) for a,b in [(.72,0),(.65,.4),(.48,.75),(0,1.18)]]
   for a,b in zip(pts,pts[1:]):
    link(a,b,-.2,.198,'black',.37);link(a,b,-.397,.077,'brass')
  disc(u,-.302,5.96,.294,12,'brass')
  disc(u,-.316,5.96,.216,12,'black')
  disc(u,-.331,5.96,.145,8,'amber' if j%3 else 'ice')
  box(s*2.82,-.21,6.13,.38,.42,3.68,col)
  for k in range(5):box(s*2.82,-.45,4.68+k*.73,.51,.13,.103,'brass')
 for y in [7.4,7.7]:box(0,-.21,y,6.21,.42,.155,'black')
 for k in range(-4,5):
  box(k*.69,-.48,7.52,.119,.17,.57,'brass')
 box(0,-.145,5.99,1.21,.28,2.15,'black')
 if j%4==0:
  for k in range(8):box(0,-.33,5.16+k*.24,1.04,.25,.103,'oxide')
 elif j%4==1:
  for k in range(4):box((k-1.5)*.234,-.38,5.97,.155,.24,1.68,'ochre')
  for k in [-1,1]:box(0,-.54,6+k*.57,1.17,.145,.14,'brass')
 elif j%4==2:
  for k in [-1,1]:
   disc(0,-.31,6+k*.49,.455,16,'brass');disc(0,-.325,6+k*.49,.34,16,'oxide')
   for d in [-.15,0,.15]:face(0,-.34,6+k*.49+d,.47,.05,'black')
 else:
  for k in range(5):box(0,-.34,5.34+.31*k,.88,.14,.15,'amber' if k%2 else 'basalt')
 # Paired iron trusses meet above the promenade. Each spring is tied to its own physical roof.
 arch=[(-.14,7.77),(.48,9.68),(2.08,11.6),(4.52,12.81),(8.2,13.38),(12.44,13.86),(547/36,14.49)]
 for (a,b),(c,d) in zip(arch,arch[1:]):
  beam((0,-a,b),(0,-c,d),.54,.36,'black','Vault')
  for u in [-.27,.27]:
   beam((u,-a,b-.08),(u,-c,d-.08),.06,.109,'brass')
  beam((0,-a,b+.42),(0,-c,d+.42),.29,.17,col)
  for t in [.05,.5]:
   e=a+(c-a)*t;g=b+(d-b)*t
   box(0,-e,g+.187,.6,.138,.68,'basalt')
  if a>=2:
   box(0,-a,(b+15)/2,.23,.23,15-b,'black')
   box(0,-a,b+.74,.36,.36,.14,'brass')
 box(0,-.026,8.19,1.41,1.19,.49,'basalt')
 box(0,-.026,8.42,1.58,1.26,.142,'brass')
 # A floor channel on each side of the existing route. Never crosses the board or NPC target.
 saved=axis;axis=(0,0,0)
 for k in range(9):
  x=13.1*sign;y=-Z-5+k*1.1
  floor(x-.164,x+.164,y,y+1.03,'basalt')
  floor(x+.19,x+.24,y,y+1.03,'brass')
  x=4.46*sign
  floor(x-.2,x+.2,y,y+1.03,'basalt')
  floor(x-.32,x-.27,y,y+1.03,'brass')
  floor(x+.27,x+.32,y,y+1.03,'brass')
 axis=saved
for j,(a,b) in enumerate(panes):
 x=(a+b)/72;w=(b-a)/36;ref=[-15.18,-10.5,-3.5,3.5,10.5,15.18][j]
 begin(24+j,'optics'+str(j+1),[ref,4.2,-21.6])
 axis=(x,833/36,0)
 face(0,-.013,(432+79)/72,w,(432-79)/36,'lens'+str(j))
 face(0,2/36-.011,79/72,w-.017,79/36-.01,'basalt')
 for h in [.34,.58,1.93,2.11]:
  face(0,2/36-.014,h,w-.02,.058,'brass')
 for k in range(1 if w<2 else 5):
  u=0 if w<2 else (k-2)*1.2
  for i in range(6):face(u,2/36-.014,.85+.148*i,.92,.059,'black')
 # The entire arch and raised rib sit inside the native 9-unit recess.
 for s in [-1,1]:
  box(s*(w/2-.089),-.12,8.08,.16,.2,7.72,'black')
  box(s*(w/2-.093),-.227,8.08,.044,.024,7.67,'brass')
  pts=[(s*(w/2-.085)*t,z) for t,z in [(1,8.33),(.935,9.51),(.66,10.36),(.32,10.94),(0,11.4)]]
  for p,q in zip(pts,pts[1:]):
   link(p,q,-.118,.152,'black',.15);link(p,q,-.207,.049,'brass',.04)
  for k in [4.6,6.35,8.1,9.8]:
   box(s*(w/2-.16),-.131,k,.284,.19,.155,'brass')
   face(s*(w/2-.16),-.231,k,.148,.056,'ice')
 for k in range(4):box(0,-.101,11.48+k*.144,w-.025,.16,.103,'basalt')
 for h in [5.85,8.41]:box(0,-.048,h,w-.024,.060,.029,'black')
 # Deliberately retain the physical steel uprights.
def seal(x,z,r,m,kind):
 disc(x,-.239,z,r,24,'black')
 disc(x,-.249,z,.945*r,24,'brass')
 disc(x,-.257,z,.84*r,24,m)
 for j in range(12):
  a=j*pi/6;disc(x+r*.89*cos(a),-.268,z+r*.89*sin(a),r*.032,6,'black')
 if kind=='stamp':
  box(x,-.31,z,.155*r,.1,1.25*r,'ivory')
  for s in [-1,1]:
   for j in range(3):
    h=z+r*(.27-j*.24)
    link((x+s*r*.12,h),(x+s*r*(.64-j*.09),h+r*.16),-.304,.128*r,'amber',.065)
  disc(x,-.37,z-.43*r,r*.177,4,'amber')
 else:
  for j in range(3):
   a=pi/2+j*tau/3
   disc(x+r*.482*cos(a),-.3,z+r*.482*sin(a),.177*r,12,'ice')
   link((x+r*.28*cos(a-.61),z+r*.28*sin(a-.61)),(x+r*.28*cos(a+.61),z+r*.28*sin(a+.61)),-.32,r*.11,'ivory')
  disc(x,-.33,z,r*.155,6,'amber')
for mode in ['order','compromise','residents']:
 for j,x in enumerate([-8,8]):
  begin(30+j,mode+str(j),[x,3.05,-8.5])
  co.hide_render=co.hide_viewport=mode!='compromise'
  axis=(x,7,0);primary={'order':'claret','residents':'oxide','compromise':'basalt'}[mode]
  light='amber' if mode=='order' or (mode=='compromise' and not j) else 'ice'
  # Crown suspended between load hangers. No solids below 4.28 m apart from face films.
  face(0,-.012,127.5/36,5.99,.282,primary)
  for k in range(15):face((k-7)*.377,-.014,3.53,.222,.12,light if k%4==j else 'brass')
  face(0,338/36-7-.01,1.695,.589,3.37,primary)
  for k in (.39,.55,2.73,2.92,3.14):face(0,338/36-7-.014,k,.583,.074,'brass')
  for s in [-1,1]:
   box(2.58*s,-.016,9.76,.119,.142,10.48,'black')
   box(2.58*s,-.105,10,.048,.038,9.91,'brass')
   for h in (5.24,7.12,11.3,14.73):box(2.58*s,-.05,h,.28,.24,.22,'brass')
   link((s*2.58,10.14),(s*.78,7.41),.038,.108,'black',.133)
   link((s*2.58,8.46),(s*1.15,7.39),-.011,.089,'brass',.066)
   box(2.938*s,-.192,4.856,.071,.083,.956,light)
  box(0,0,4.856,5.95,.325,1.04,'black')
  face(0,-.181,4.856,5.82,.89,mode)
  for z in (4.35,5.36):box(0,-.03,z,6.06,.42,.109,'brass')
  if mode=='order':
   box(0,.023,6.78,3.13,.28,2.78,'claret')
   for s in [-1,1]:
    for k in range(3):
     box((1.68+.31*k)*s,-.01,6.43,.255,.25,2.64-.43*k,'brass')
    link((s*1.67,8.16),(0,8.67),-.02,.152,'brass',.24)
   seal(0,6.84,1.354,primary,'stamp')
  elif mode=='compromise':
   for k in [-1,1]:
    x0=k*1.27;col='claret' if k<0 else 'oxide'
    box(x0,.026,6.55,2.44,.26,2.29,col)
    seal(x0,6.57,1.075,col,'stamp' if k<0 else 'hands')
    for s in [-1,1]:link((x0+1.195*s,7.67),(x0,8.12),0,.135,'brass',.235)
    box(x0,-.18,7.5,1.9,.088,.095,'amber' if k<0 else 'ice')
   box(0,.03,6.55,.104,.382,2.54,'brass')
  else:
   for i in range(-7,8):
    h=3.44-abs(i)*.232
    box(i*.334,.02,5.42+h/2,.301,.22,h,'oxide' if i%2 else 'basalt')
    box(i*.334,-.103,5.37+h,.303,.044,.096,'ice')
   seal(0,6.9,1.317,'oxide','hands')
   for s in [-1,1]:
    for k in [0,1,2]:link((s*.81,5.56+k*.3),(s*2.37,6.43+k*.3),-.193,.095,'brass',.048)
rows=[]
for slot,name,anchor,co in groups:
 pp=[];nn=[];uu=[];mm=[]
 for ob in co.objects:
  me=ob.data;me.calc_loop_triangles()
  for t in me.loop_triangles:
   pp.append([tuple(me.vertices[v].co) for v in t.vertices])
   nn.append([tuple(me.vertices[v].normal if t.use_smooth else t.normal) for v in t.vertices])
   uu.append([tuple(me.uv_layers.active.data[k].uv) for k in t.loops]);mm.append(list(mats).index(me.materials[t.material_index].name))
 np.savez_compressed('kit/'+name+'.npz',positions=np.array(pp,'f4'),normals=np.array(nn,'f4'),uv=np.array(uu,'f4'),materials=np.array(mm,'i4'))
 rows.append(dict(slot=slot,name=name,anchor=anchor,triangles=len(pp),objects=len(co.objects)))
Path('kit/scene.json').write_text(json.dumps(dict(rows=rows,mats=list(mats)),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(Path('kit/AfterShift.blend').resolve()),compress=True)
print(rows)
