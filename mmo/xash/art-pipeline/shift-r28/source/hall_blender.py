"""Weigh Hall VII. Original Blender meshes in native x,y,z metres. One named collection per slot."""
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt
import bpy, json, numpy as np
D=Path('.').resolve();bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
names=['gunmetal','brass','patina','oxblood','amber','ice','pennant','lacquer'];materials=[]
for i,n in enumerate(names):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.62 if i in (0,1,2) else .84
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(D/'maps'/(n+'.png')));tex.image.pack();nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 if i in (4,5):nt.links.new(tex.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=2.1
 materials.append(m)
groups=[]
def group(name,slot):
 global col
 col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col);groups.append((col,slot))
def obj(n,verts,faces,k,coords=None):
 d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);col.objects.link(o);d.materials.append(materials[k]);o['index']=k
 uv=d.uv_layers.new(name='Worn finish')
 for f in d.polygons:
  if coords:seq=coords[f.index]
  elif len(f.vertices)==4:seq=[(0,0),(1,0),(1,1),(0,1)]
  else:seq=[(.5+.5*cos(2*pi*i/len(f.vertices)),.5+.5*sin(2*pi*i/len(f.vertices))) for i in range(len(f.vertices))]
  for j,(u,v) in zip(f.loop_indices,seq):uv.data[j].uv=(.004+u*.992,.004+v*.992)
 return o
def tube(n,a,b,r,k=0,count=10,r2=None):
 a,b=Vector(a),Vector(b);q=(b-a).to_track_quat('Z','Y');vs=[o+q@Vector((rad*cos(i*2*pi/count),rad*sin(i*2*pi/count),0)) for o,rad in [(a,r),(b,r2 or r)] for i in range(count)]
 return obj(n,vs,[[i,(i+1)%count,count+(i+1)%count,count+i] for i in range(count)]+[list(reversed(range(count))),list(range(count,2*count))],k)
def box(n,o,d,k=0,q=Matrix.Identity(3)):
 vs=[Vector(o)+q@Vector((d[0]*x*.5,d[1]*y*.5,d[2]*z*.5)) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return obj(n,vs,[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],k)
def beam(n,a,b,w,d,k):
 a,b=Vector(a),Vector(b);u=(b-a).normalized();v=Vector((0,1,0));v=(v-u*v.dot(u)).normalized()
 return box(n,(a+b)/2,(w,d,(a-b).length),k,Matrix((v.cross(u),v,u)).transposed())
def ring(n,x,y,z,r,w,d,k,N=40):
 vs=[(x+R*cos(i*2*pi/N),Y,z+R*sin(i*2*pi/N)) for R,Y in [(r,y-d/2),(r,y+d/2),(r-w,y+d/2),(r-w,y-d/2)] for i in range(N)]
 return obj(n,vs,[[j*N+i,j*N+(i+1)%N,((j+1)%4)*N+(i+1)%N,((j+1)%4)*N+i][::-1] for j in range(4) for i in range(N)],k)
def standard(x,y,z,r,h,k=4):
 tube('Opal cylinder',(x,y,z-h*.5),(x,y,z+h*.5),r,k,12)
 for s in [-1,1]:
  H=z+s*h/2
  tube('Cast cap',(x,y,H),(x,y,H+s*r*.73),r*1.36,0,12,r*.8)
  tube('Lock ring',(x,y,H-s*r*.17),(x,y,H+s*r*.10),r*1.39,1,12)
 for i in range(6):
  a=i*pi/3;xx=x+r*1.16*sin(a);yy=y+r*1.16*cos(a)
  tube('Guard',(xx,yy,z-h*.5),(xx,yy,z+h*.5),r*.108,7,5)
def hanging(x,y,z,w,h):
 # Split-tail damask, both sides modelled. Coordinates preserve a continuous grain seal.
 rows=9;cols=12;vs=[];fs=[];uv=[]
 for j in range(rows+1):
  v=j/rows
  for i in range(cols+1):
   u=i/cols;vs.append((x+w*(u-.5),y+.052*sin(6*pi*u+v)+.10*v*v,z-h*v+.24*w*(1-abs(2*u-1))*v**8))
 for j in range(rows):
  for i in range(cols):
   points=[(i,j+1),(i+1,j+1),(i+1,j),(i,j)]
   for seq in (points,points[::-1]):fs.append([a+b*(cols+1) for a,b in seq]);uv.append([(a/cols,1-b/rows) for a,b in seq])
 obj('Quota standard',vs,fs,6,uv);tube('Halyard',(x-.62*w,y,z),(x+.62*w,y,z),.055,1)
def lancet(x,y,z,w,h,k=1):
 for side in (-1,1):
  pts=[(x+side*w*.5*cos(a*pi*.5/7),y,z+h*(a/7)**.89) for a in range(8)]
  for a,b in zip(pts,pts[1:]):beam('Ogive',a,b,.085,.14,k)
def sprig(x,y,z,s):
 beam('Stalk',(x,y,z-s),(x,y,z+s),.073*s,.10,1)
 for i in range(4):
  h=z+(.29*i-.55)*s
  for sign in (-1,1):beam('Grain',(x,y,h),(x+sign*.37*s,y,h+.35*s),.116*s,.095,1)
group('hive_weigh_counter',37)
# Leave ration mode plates, lettering and attendant clear.
for s in [-1,1]:
 x=-4+s*1.19
 box('Green cast jamb',(x,15.695,2.31),(.31,.205,2.40),2)
 for dx in (-.139,.139):box('Fluted edge',(x+dx,15.56,2.31),(.045,.067,2.40),1)
 for h in (1.25,2.43,3.38):box('Plinth',(x,15.608,h),(.38,.22,.128),0);box('Reveal',(x,15.49,h+.042),(.395,.044,.041),1)
 for h in (1.84,):
  box('Shield',(x,15.523,h),(.19,.072,.78),7)
  standard(x,15.46,h,.063,.566)
 for i in range(4):box('Voucher drawer',(x,15.535,2.62+i*.15),(.217,.10,.127),3);box('Index tab',(x,15.462,2.62+i*.15),(.099,.044,.027),1)
box('Drip hood',(-4,15.643,3.48),(2.90,.28,.23),0);box('Rim',(-4,15.49,3.535),(2.96,.07,.072),1)
for i in range(17):box('Pressed cornice',(-5.3+i*.1625,15.47,3.415),(.103,.07,.112),2)
# Recessed split brass seal above the individual payment plate.
tube('Enamel seal',(-4,15.48,3.40),(-4,15.69,3.40),.204,3,24)
ring('Seal rim',-4,15.456,3.40,.223,.032,.097,1,24);sprig(-4,15.46,3.40,.17)
for side,slot in [(-1,41),(1,42)]:
 group('hive_weigh_'+('west' if side<0 else 'east'),slot)
 # Suspended handling gallery catches the three existing transverse beams.
 x=side*6.5
 for y in (12.4,17.21,22.3):
  box('Carrier seat',(x,y,8.19),(1.05,.89,.36),0)
  for j in (-1,1):
   tube('Main lift',(x+j*.29,y,8.22),(x+j*.29,y,15.99),.163,2,10)
   for h in (8.62,10.8,13.1,15.65):tube('Compression collar',(x+j*.29,y,h),(x+j*.29,y,h+.16),.22,1,10)
   beam('Knee',(x+j*.22,y,9.05),(x+j*1.46,y,11.59),.168,.34,0)
  for h in (9.07,11.67,14.9):box('Cast saddle',(x,y,h),(1.13,.75,.25),1)
  standard(x,y-.63,8.16,.204,1.58,4 if side<0 else 5)
  box('Socket',(x,y-.43,9.07),(.53,.88,.195),0)
  for i in [-1,1]:
   for a in (0,1):
    pts=[(x+i*(.38+6.12*(1-cos(t*pi/16))),y+a*.21,8.37+5.65*t/8) for t in range(9)]
    if i==side:pts=[(x+i*(.38+5.32*(1-cos(t*pi/16))),y+a*.21,8.37+4.73*t/8) for t in range(9)]
    for u,v in zip(pts,pts[1:]):beam('Flying truss',u,v,.115 if not a else .39,.21 if not a else .27,1 if not a else 0)
    for u in pts[2:8:2]:beam('Pendant strut',u,(u[0],u[1],15.95),.117,.13,0)
 for h in (10.9,11.25,14.72):tube('Return main',(x,12.4,h),(x,22.3,h),.128,2 if h==10.9 else 0,10)
 for y in (12.4,22.3):
  xx=x-side*1.71
  hanging(xx,y-.29,10.97,1.31,3.91)
  for d in (-.54,.54):beam('Rod',(xx+d,y-.29,10.97),(xx+d,y-.29,15.97),.059,.081,1)
group('hive_weigh_rose',45)
# Instrument ten metres across. Fixed pointer, graduated radial face, pierced petal spokes.
Z=11.42;Y=26.54
for r,w,y,d,k in [(4.21,.46,26.98,.49,0),(4.12,.111,26.62,.23,1),(3.84,.081,26.62,.132,1),(3.61,.12,26.72,.16,5),(3.31,.19,26.84,.25,2),(1.7,.28,26.76,.31,0),(1.54,.083,26.55,.14,1),(1.37,.08,26.54,.08,4)]:
 ring('Graduated annulus',0,y,Z,r,w,d,k,48)
for i in range(48):
 a=i*pi/24;u=sin(a);v=cos(a)
 def pt(t,y):return (u*t,y,Z+v*t)
 beam('Index',pt(3.84,26.36),pt(4.33 if i%4==0 else 4.08,26.36),.105 if i%4==0 else .045,.21,1)
 if i%4:continue
 beam('Spoke',pt(1.4,26.67),pt(3.79,26.67),.136,.276,1)
 for sign in [-1,1]:
  x,y,h=pt(2.58,26.69);p=(x+v*.46*sign,y,h-u*.46*sign)
  for r in (1.54,3.38):beam('Petal',pt(r,26.69),p,.13,.19,2)
 tube('Stud',pt(3.99,26.18),pt(3.99,26.29),.071,4,8)
tube('Weighing hub',(0,26.58,Z),(0,27.59,Z),1.36,3,32)
sprig(0,26.35,Z,1.17)
for side in (-1,1):
 for dz in (-2,2):tube('Gusset',(side*3.38,26.88,Z+dz),(side*3.38,28,Z+dz),.25,0)
# Load-spreading frame sits on the solid rear wall, above the exit beam.
for sign in [-1,1]:
 for j in range(2):
  pts=[(sign*3.99*cos(pi*k/20),27.785-j*.11,5.52+1.77*(k/10)**.94+j*.17) for k in range(11)]
  for a,b in zip(pts,pts[1:]):beam('Crown rib',a,b,.28 if j==0 else .075,.164,2 if j==0 else 1)
  if not j:
   for k,a in enumerate(pts[1:9]):
    x,y,z=a
    box('Lintel tooth',(x,27.821,z+.33),(.165,.32,.62),0)
    box('Tooth tip',(x,27.635,z+.57),(.135,.06,.11),1)
 for x in (2.54,3.18,3.82):
  x=x*sign
  box('Mantel',(x,27.83,6.38),(.38,.345,1.24),0)
  box('Inlaid register',(x,27.622,6.38),(.19,.064,.88),1)
  box('Glass slit',(x,27.58,6.38),(.087,.034,.66),5)
 for h in (5.7,6.99):box('Cantilever',(3.16*sign,27.76,h),(1.96,.307,.12),1)
group('hive_weigh_piers',46)
for side in (-1,1):
 x=side*4.194
 box('Pilaster shell',(x,26.645,2.70),(.694,.154,5.37),0)
 for i in (-1,0,1):
  xx=x+i*.201
  tube('Draw pipe',(xx,26.512,.22),(xx,26.512,5.32),.094,2 if i else 1,10)
 for h in (.24,1.36,3.8,4.95,5.36):
  box('Crosshead',(x,26.51,h),(.817,.276,.18),0)
  box('Bronze trim',(x,26.368,h),(.825,.043,.046),1)
 standard(x,26.467,2.59,.127,1.94,5)
 # Back wall organ loft and slotted lancets
 for i in range(7):
  xx=side*(4.65+.60*i);h=13.9-.84*i
  tube('Organ conduit',(xx,27.772,7.94),(xx,27.772,h),.173,2 if i%2 else 0,10)
  for z in (8.04,h-.25):tube('Ferrule',(xx,27.772,z),(xx,27.772,z+.195),.226,1,10)
 for y in (27.55,):
  box('Console sill',(side*6.47,y,8.08),(4.73,.61,.39),0)
  box('Edge',(side*6.47,y-.31,8.02),(4.83,.07,.085),1)
  for i in range(3):
   xx=side*(5.16+1.19*i);lancet(xx,27.35,8.28,1.02,3.61-.68*i)
   box('Pilot glass',(xx,27.39,9.14-.17*i),(.113,.145,1.44-.34*i),5)
 # Long grain standards in the two blank wall bays beyond the existing painted texts
 xx=13.86*side
 box('Wall socket',(xx,27.934,7.56),(3.90,.17,.47),0)
 hanging(xx,27.697,7.44,2.82,6.98)
 for dx in [-1.82,1.82]:
  box('Raised pilaster',(xx+dx,27.878,4.1),(.297,.252,8.19),2)
  box('Inlay',(xx+dx,27.706,4.1),(.095,.112,7.74),1)
  for z in (.62,2.64,5.27,7.53):box('Moulding',(xx+dx,27.81,z),(.43,.362,.164),0)
# R28: keep all five retired stock props' physical standing/crouch footprints
# visually occupied. Original compact sealed supply modules, based on exact
# old CC0 native world bounds (no geometry copied). Native BSP is unchanged.
def at_collection(name):
 global col
 col=bpy.data.collections[name]
def supply_case(x,y,z,w,d,h,cart=False):
 # Integral floor skirt, coherent hardened enamel body and bronze edging.
 # Use inset dimensions and no overhang beyond old native bounds.
 box('Stock casing',(x,y,z+h*.54),(w*.94,d*.91,h*.84),0)
 box('Stock plinth',(x,y,z+h*.1),(w*.99,d*.98,h*.18),2)
 box('Sealed cap',(x,y,z+h*.965),(w*.98,d*.98,h*.065),2)
 for dx in (-.42,.42):
  for dy in (-.407,.407):box('Stock corner iron',(x+w*dx,y+d*dy,z+h*.56),(w*.13,d*.10,h*.80),1)
 for side in (-1,1):
  yy=y+side*d*.465
  box('Recessed stock panel',(x,yy,z+h*.55),(w*.68,d*.045,h*.63),7)
  for dz in (.22,.82):box('Register frame',(x,yy,z+h*dz),(w*.80,d*.058,h*.047),1)
  for dx in (-.37,.37):box('Register rail',(x+w*dx,yy,z+h*.52),(w*.042,d*.062,h*.65),1)
  for dx in (-.255,.255):
   for dz in (.38,.72):box('Lock plate',(x+w*dx,yy,z+h*dz),(w*.10,d*.062,h*.095),2)
  box('Sealed stock badge',(x,yy,z+h*.57),(w*.21,d*.067,h*.17),3)
  for dx in (-.055,0,.055):box('Quota tally',(x+w*dx,yy,z+h*.57),(w*.019,d*.075,h*.105),1)
 if cart:
  # Small wheel housings make the volume read as a freight trolley, while
  # the full-width low skirt keeps the existing invisible hull visually honest.
  for dx in (-.35,.35):
   for side in (-1,1):
    xx=x+w*dx;yy=y+d*.41*side;r=min(h*.107,w*.097,d*.2)
    tube('Freight wheel',(xx,yy-d*.06,z+r),(xx,yy+d*.06,z+r),r,7,12)
    tube('Wheel hub',(xx,yy+d*.063*side,z+r),(xx,yy+d*.079*side,z+r),r*.44,1,10)
def sealed_drum(x,y,z,r,h):
 tube('Sealed ration drum',(x,y,z),(x,y,z+h),r*.95,2,16)
 for dz in (.04,.23,.74,.96):tube('Cast retaining band',(x,y,z+h*(dz-.025)),(x,y,z+h*(dz+.025)),r,0,16)
 tube('Top seal',(x,y,z+h*.985),(x,y,z+h*.998),r*.78,7,16)
 for dz in (.115,.86):tube('Stamped brass rim',(x,y,z+h*dz),(x,y,z+h*(dz+.025)),r*.97,1,16)
 for i in range(8):
  a=2*pi*i/8;u=x+r*.925*cos(a);v=y+r*.925*sin(a)
  box('Drum cage strip',(u,v,z+h*.49),(r*.12,r*.12,h*.42),1,Matrix.Rotation(a,3,'Z'))
at_collection('hive_weigh_counter');supply_case(-7.2267,16.29385,.222,.674,.398,.645)
at_collection('hive_weigh_west');supply_case(14.65,11.9,.152,1.597,1.096,1.367,True)
at_collection('hive_weigh_east');supply_case(14.65,20.3,.152,1.597,1.096,1.367,True)
at_collection('hive_weigh_rose');sealed_drum(16,11.9,.152,.309,.926)
at_collection('hive_weigh_piers');sealed_drum(16,20.3,.152,.309,.926)
bpy.context.view_layer.update()
records=[]
for c,slot in groups:
 dep=bpy.context.evaluated_depsgraph_get();pos=[];norm=[];uv=[];mats=[]
 for ob in c.objects:
  ev=ob.evaluated_get(dep);me=ev.to_mesh();me.calc_loop_triangles();mt=int(ob['index'])
  for t in me.loop_triangles:
   q=[tuple(ev.matrix_world@me.vertices[vi].co) for vi in t.vertices];nn=[tuple((ev.matrix_world.to_3x3()@me.corner_normals[l].vector).normalized()) for l in t.loops];tt=[tuple(me.uv_layers.active.data[l].uv) for l in t.loops]
   if np.linalg.norm(np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]))<1e-10:continue
   pos.append(q);norm.append(nn);uv.append(tt);mats.append(mt)
  ev.to_mesh_clear()
 pos=np.array(pos,dtype=np.float32);norm=np.array(norm,dtype=np.float32);uv=np.array(uv,dtype=np.float32);mats=np.array(mats,dtype=np.int32);cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);L=np.linalg.norm(cross,axis=1);dot=((cross/L[:,None])*norm.mean(1)).sum(1)
 assert dot.min()>.1
 np.savez_compressed(D/'kit'/(c.name+'.npz'),positions=pos,normals=norm,uv=uv,materials=mats)
 records.append(dict(id=c.name,slot=slot,triangles=len(pos),objects=len(c.objects)))
print(records,flush=True)
(D/'kit/scene.json').write_text(json.dumps(records,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(D/'kit/weigh-hall.blend'),compress=True)
