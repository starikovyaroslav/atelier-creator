"""Blender 4.3.2. R35 · Watershed / salt sails. World XYZ = east, north, up in metres."""
import bpy,math,random,json
from math import sin,cos,pi,tau
import numpy as np
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
bpy.context.preferences.filepaths.save_version=0
rng=random.Random(3511);rand=rng.uniform
mats={}
for path in sorted(Path('art').glob('*.png')):
 m=bpy.data.materials.new(path.stem);m.use_nodes=True;t=m.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(path.resolve()));n.image.pack()
 bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.85;t.links.new(n.outputs[0],bs.inputs[0]);mats[path.stem]=m
groups=[]
def begin(slot,name,anchor):
 global co
 co=bpy.data.collections.new(name);sc.collection.children.link(co);groups.append((slot,name,anchor,co))
def form(name,p,f,material,uv=None,smooth=False):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(p,[],f);mesh.update()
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
def beam(a,b,w,h,m='bronze',name='Extrusion'):
 a,b=Vector(a),Vector(b);d=(b-a).normalized()
 u=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((0,1,0))).normalized();v=d.cross(u)
 p=[q+u*w*i*.5+v*h*j*.5 for q in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 form(name,p,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
def box(x,y,z,w,d,h,m,name='Rib'):beam((x,y,z-h/2),(x,y,z+h/2),w,d,m,name)
def shaft(name,x,y,profile,m,N=10):
 p=[];f=[];uv=[];mm=[]
 for k,(z,w,d,dx,dy) in enumerate(profile):
  for i in range(N):
   t=tau*i/N+pi/N;p.append((x+w*cos(t)+dx,y+d*sin(t)+dy,z))
   if k:
    a=(k-1)*N+i;b=(k-1)*N+(i+1)%N;f.append((a,b,b+N,a+N));mm.append(m if type(m)==str else m[k-1])
    uv.append([(i/N,0),((i+1)/N,0),((i+1)/N,1),(i/N,1)])
 for k in [0,len(profile)-1]:
  inds=list(range(k*N,(k+1)*N))[::1 if k else -1];f.append(inds);mm.append(mm[-1] if k else mm[0]);uv.append([(.5+.49*cos(tau*i/N),.5+.49*sin(tau*i/N)) for i in inds])
 form(name,p,f,mm,uv)
def pillar(x,y,a,b,r,m):
 shaft('Spindle',x,y,[(a,r,r,0,0),(b,r,r,0,0)],m)
# R35V2 native fit: all reachable landscape surfaces are conformal (14mm vertical
# offset) to the exact V73 native supporting BSP faces. No artificial climbable
# monolith, dune or storm-gauge protrusion in the accessible northern terrain.
# Retain authored procedural material families, exact source face attribution and
# Blender triangulation/UV source. The V73 terrain itself supplies the silhouette.
source=json.load(open('work/native-skin-source.json'))
def skin(region):
 for row in source[region]:
  boundary=np.array(row['vertices'],dtype=float);boundary_uv=np.array(row['uv'],dtype=float);n=np.array(row['normal']);centre=boundary.mean(0);uv_centre=boundary_uv.mean(0);p=[tuple(centre)]+boundary.tolist();f=[];uv=[]
  for i in row['keep']:
   j=(i+1)%len(boundary);cross=np.cross(boundary[i]-centre,boundary[j]-centre)
   if float(cross@n)<=2e-6:continue
   f.append((0,i+1,j+1));uv.append([tuple(uv_centre),tuple(boundary_uv[i]),tuple(boundary_uv[j])])
  assert f,row['face'];form('R35V2 native face %d'%row['face'],p,f,row['material'],uv)
begin(3,'west',[-37,42,12]);skin('west')
begin(4,'east',[34,44,12]);skin('east')
begin(5,'divide',[1,59,14]);skin('divide')
begin(6,'erg_w',[-19,34,7]);skin('erg_w')
begin(7,'erg_e',[19,34,8]);skin('erg_e')
begin(44,'weir',[0,29.7,3.6]);skin('weir')
# Four original storm-gauge motifs relocated to the physically isolated native
# condenser roof (actual top 176 units = 4.8889m). Maintain their small visible
# roof silhouette instead of leaving traversable solid-looking props on parapet.
for k,x in enumerate([16.1,17.8,23.1,24.9]):
 y=16.48;z=6.82-.22*(k%2);scale=.57
 shaft('Roof storm gauge',x,y,[(4.87,.55*scale,.45*scale,0,0),(5.16,.52*scale,.42*scale,0,0),(5.30,.53*scale,.43*scale,0,0),(z-.44,.51*scale,.35*scale,0,0),(z-.28,.56*scale,.42*scale,0,0),(z,.42*scale,.36*scale,0,0)],['black','bronze','chalk','bronze','oxide'],8)
 box(x,y-.265,z-1.08,.54,.08,1.10,'mark','Collector seal')
 box(x,y-.285,z-.26,.65,.07,.115,'light')
 pillar(x,y,z-.1,z+.64,.043,'black');pillar(x,y,z+.38,z+.49,.08,'saffron')
 for j in [-1,1]:beam((x+.18*j,y,z-.72),(x+.69*j,y,5.08),.13,.14,'bronze')
# Inlaid route. All triangles sit within half a native unit of the BSP floor.
def tile(a,b,w,m,z=.011):
 u=Vector((a[0],a[1],z));v=Vector((b[0],b[1],z));d=(v-u).normalized();k=Vector((-d.y,d.x,0))*w*.5
 form('Flush inlay',[u-k,v-k,v+k,u+k],[(0,1,2,3)],m)
def run(a,b,n):
 d=Vector(b)-Vector(a);k=Vector((-d.y,d.x)).normalized()
 for i in range(n):
  for offset,width,ma in [(-.241,.052,'bronze'),(.241,.052,'bronze'),(0,.356,'oxide')]:
   tile(Vector(a)+d*((i+.034)/n)+offset*k,Vector(a)+d*((i+.966)/n)+offset*k,width,ma)
  if i%3==1:
   c=Vector(a)+d*((i+.53)/n)
   for j in [-1,1]:tile(c+k*j*.15-d.normalized()*.14,c+d.normalized()*.11,.058,'chalk',.0135)
run((-3.83,-2.11),(-.94,4.74),7)
run((2.56,7),(15.1,7),11)
run((15.21,7.08),(17.93,9.8),4)
def radial(t,r):return (r*cos(t),7+r*sin(t))
for i in range(48):
 t=tau*i/48;u=t+tau*.92/48
 for a,b,m in [(1.88,1.97,'bronze'),(2.025,2.29,'oxide'),(2.34,2.41,'bronze')]:
  form('Azimuth dial',[(*radial(v,r),.011) for v,r in [(t,a),(t,b),(u,b),(u,a)]],[(0,1,2,3)],m)
 tile(radial(t,1.81),radial(t,1.21 if i%6==0 else 1.58),.15 if i%6==0 else .067,'bronze')
for j in [-1,1]:tile((j*.44,6.81),(0,7.97),.117,'oxide')
tile((0,6),(0,7.45),.133,'bronze')

# Four turbine cheeks fold around each air intake. Stacks have different heights and mouth angles.
def tower(x,y,z,s,side):
 def level(a,r,q=1):return (a,r*s,q*r*s,0,0)
 shaft('Collecting throat',x,y,[level(4.74,2.01),level(5.48,2),level(5.73,1.84),level(z-1.07,1.29),level(z-.94,1.41),level(z-.68,1.44),level(z-.34,1.32),level(z,1.36)],['black','bronze','chalk','black','bronze','oxide','black'],12)
 for j in range(12):
  a=tau*(j+.5)/12
  def dot(r,b):return (x+cos(a)*s*r,y+sin(a)*s*r,b)
  beam(dot(1.92,5.48),dot(1.33,z-1),.18,.22,'bronze' if j%3 else 'oxide')
  if j%3==1:beam(dot(1.98,5.4),dot(1.45,z-1.2),.16,.11,'black')
 box(x,y,z-.04,3.62*s,3.3*s,.28,'bronze','Intake flange')
 H=4.84*s
 box(x,y+.65*s,z+H*.39,3.38*s,1.82*s,H*.81,'black','Intake cavity')
 for j in range(8):
  t=j/7;box(x,y+(-.82+.5*t)*s,z+(.44+3.16*t)*s,(2.83+.21*t)*s,.56*s,.18*s,'oxide' if j%3 else 'bronze','Lamella')
 for j in [-1,1]:
  # tapered fins with a swept prow
  prof=[(-1.68,0),(-.45,4.3),(1.2,5.23),(1.72,5.23),(1.72,.16),(.7,-.38)]
  p=[(x+s*(1.77*j+k),y+s*a,z+s*b) for k in (-.19,.19) for a,b in prof]
  f=[tuple(range(6)),tuple(range(11,5,-1))]+[(i,i+6,6+(i+1)%6,(i+1)%6) for i in range(6)]
  form('Scoop cheek',p,f,['chalk','chalk','bronze','chalk','bronze','oxide','black','chalk'],[[(a/4+.47,b/6+.07) for a,b in prof],[(a/4+.47,b/6+.07) for a,b in prof[::-1]]]+[[(0,0),(1,0),(1,1),(0,1)]]*6)
  for k in range(4):box(x+s*(1.98*j),y+.71*s,z+(1+k*.73)*s,.051,1.7*s,.26*s,'black')
  beam((x+s*1.78*j,y-1.68*s,z),(x+s*1.78*j,y-.45*s,z+4.3*s),.17,.18,'saffron')
  box(x+j*1.49*s,y-.97*s,z+1.9*s,.105,.17,3.24*s,'light')
 beam((x-1.97*s,y-.5*s,z+4.16*s),(x+1.97*s,y-.5*s,z+4.16*s),.56,.33,'bronze')
 box(x,y-1.64*s,z-.4,2.3*s,.12,.24,'light')
 box(x,y-1.76*s,z-2.12,1.33*s,.12,2.65*s,'mark','Collector seal')
 for j in (-1,1):
  beam((x+.54*j*s,y-1.7*s,z-1.17),(x+.54*j*s,y-1.28*s,z-1.17),.094,.103)
  beam((x+.54*j*s,y-1.7*s,z-3.17),(x+.54*j*s,y-1.28*s,z-3.17),.094,.103)
 # pressure piping
 for k in range(2):
  xx=x+side*s*(1.61+.44*k);yy=y-.83*s
  pillar(xx,yy,4.85,z-.24,.176,'oxide')
  for l in [5.48,z-2.91,z-.64]:pillar(xx,yy,l,l+.18,.215,'bronze')
  beam((xx,yy,z-.36),(x+side*1.03,yy,z-.36),.26,.26,'bronze')
begin(45,'breather',[16.5,12.8,9.8])
tower(16.62,12.88,11.15,1,-1)
for j in range(2):
 y=12.6+.91*j
 beam((17.81,y,7.6),(24.9,y,7.6),.32,.33,'oxide')
 for i in range(6):box(18.7+i,y,7.6,.14,.41,.45,'bronze')
box(20.5,11.01,5.36,11.5,.82,1.03,'oxide','Header')
for i in range(24):box(15.02+i*.48,10.5,5.39,.11,.28,.77,'bronze')
box(20.5,10.57,5.92,11.57,.48,.19,'chalk')
box(18,10.57,5.1,2.74,.11,.17,'light')
begin(46,'tithe',[24.4,12.4,11])
tower(24.04,12.71,13.92,.88,1)
for i in range(3):
 x=19.37+i*1.19
 pillar(x,12.4,4.8,7.64,.41,'black')
 for j in (5.25,6.21,7.35):pillar(x,12.4,j,j+.16,.445,'bronze')
 pillar(x,12.4,7.6,7.98,.39,'oxide')
# Read triangles, UV loops and normals back from Blender's actual source meshes.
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
bpy.ops.wm.save_as_mainfile(filepath=str(Path('kit/Watershed.blend').resolve()),compress=True)
print(rows)
