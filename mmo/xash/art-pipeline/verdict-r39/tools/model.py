"""R39 original Blender tribunal architecture. Native x, north (-world z), height in metres."""
import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
M={};groups={}
for f in sorted((D/'art').glob('*.png')):
 m=bpy.data.materials.new(f.stem);m.use_nodes=True;t=m.node_tree;bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.67;bs.inputs['Metallic'].default_value=.48 if f.stem in ['steel','steel_light','brass','bronze','copper'] else .05
 a=t.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(f));a.image.pack();t.links.new(a.outputs['Color'],bs.inputs['Base Color'])
 if f.stem in ['amber','ice','teal']:t.links.new(a.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.16
 M[f.stem]=m

def start(name,anchor):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);groups[name]=(c,anchor)
 if name.startswith('seal_') and name!='seal_pending':c.hide_render=True;c.hide_viewport=True
 return c

def mesh(name,verts,faces,mat,uvs=None):
 me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in verts],[],faces);me.update();assert not me.validate(),name;ob=bpy.data.objects.new(name,me);C.objects.link(ob);me.materials.append(M[mat]);uv=me.uv_layers.new(name='Native face UV')
 for i,f in enumerate(me.polygons):
  q=uvs[i] if uvs else [(0,0),(1,0),(1,1),(0,1)]
  for j,k in enumerate(f.loop_indices):uv.data[k].uv=q[j]
 return ob

def face(name,center,normal,w,h,mat):
 n=Vector(normal).normalized();v=Vector((0,0,1)) if abs(n.z)<.999 else Vector((0,1,0));u=v.cross(n).normalized();v=n.cross(u).normalized();c=Vector(center)
 return mesh(name,[c+u*w*x/2+v*h*y/2 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)],mat)

def beam(name,a,b,w,depth,mat):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((0,1,0))).normalized();v=d.cross(u)
 p=[q+u*w*i*.5+v*depth*j*.5 for q in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return mesh(name,p,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],mat)

def box(name,c,size,mat):
 x,y,z=c;w,d,h=size
 p=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return mesh(name,p,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],mat)

def cylinder(name,a,b,r,mat,sides=12,r2=None):
 a,b=Vector(a),Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,0,1)) if abs(axis.z)<.95 else Vector((0,1,0))).normalized();v=axis.cross(u);verts=[]
 for q,rr in [(a,r),(b,r if r2 is None else r2)]:
  verts += [q+rr*(u*math.cos(2*math.pi*i/sides)+v*math.sin(2*math.pi*i/sides)) for i in range(sides)]
 faces=[tuple(range(sides-1,-1,-1)),tuple(range(sides,sides*2))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 uv=[[(.5+.5*math.cos(2*math.pi*j/sides),.5+.5*math.sin(2*math.pi*j/sides)) for j in range(sides-1,-1,-1)],[(.5+.5*math.cos(2*math.pi*j/sides),.5+.5*math.sin(2*math.pi*j/sides)) for j in range(sides)]]+[[(0,0),(1,0),(1,1),(0,1)]]*sides
 return mesh(name,verts,faces,mat,uv)

def arch(name,pts,w,depth,mat):
 for i,(a,b) in enumerate(zip(pts,pts[1:])):beam(name+str(i),a,b,w,depth,mat)
# A complete nave bay: both physically existing pilasters and connected high gothic arch.
C=start('nave',(0,0,5.2))
for x in [-8,8]:
 for n in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)]:
  n=Vector(n);c=Vector((x,0,2.875))+n*(25/36+.010)
  face('Supported lower native pilaster enamel',c,n,1.386,4.90,'pilaster')
  # Real upper pilaster thickness only beyond conservative 5.4m reach.
  for h,hh in [(6.75,2.40),(9.55,3.04)]:
   cc=Vector((x,0,h))+n*.82
   size=(.26,1.48,hh) if n.x else (1.48,.26,hh)
   box('Upper cast-steel backing',cc,size,'steel')
   u=Vector((0,0,1)).cross(n)
   for s in [-1,1]:
    p=Vector((x,0,h))+n*1.00+u*s*.50
    size=(.22,.16,hh) if n.x else (.16,.22,hh)
    box('Fluted vertical brass arris',p,size,'brass')
   for k in [-.24,0,.24]:
    p=Vector((x,0,h))+n*.99+u*k
    size=(.11,.07,hh*.81) if n.x else (.07,.11,hh*.81)
    box('Upper recess grille',p,size,'dark')
  for h in [5.50,7.99,10.95,11.38]:
   size=(.28,1.68,.14) if n.x else (1.68,.28,.14)
   box('Engraved upper collar',Vector((x,0,h))+n*.83,size,'bronze' if h==5.5 else 'brass')
  # Bearing plate and decorative riveted upper harp attached to real pillar head.
  cc=Vector((x,0,10.67))+n*1.08;u=Vector((0,0,1)).cross(n)
  for a in [-.44,.44]:
   p=cc+u*a;cylinder('Capital bearing',p-n*.06,p+n*.08,.105,'brass',10)
 for h in [11.42,11.60]:box('Bearing cap',(x,0,h),(1.72,1.72,.24),'steel_light' if h<11.5 else 'brass')
# The exact native arch’s spring-to-crown profile is visually re-faced with
# thicker high-only ribs and transverse tie rods. All travel remains under it.
pts=[(-7.1,8.0),(-6.0,11.0),(-3.7,13.5),(0,15),(3.7,13.5),(6,11),(7.1,8)]
for y in [-.37,.37]:
 pp=[(x,y,h) for x,h in pts];arch('Nave iron principal',pp,.74,.38,'steel');arch('Bronze fillet',[(x,y,h-.22) for x,h in pts],.18,.42,'brass');arch('Inner gothic moulding',[(x*.94,y,h-.53) for x,h in pts],.23,.20,'dark')
 for x,h in pts[1:-1]:box('Rib joint gusset',(x,y,h),(.44,.55,.44),'bronze')
for x,h in pts:
 beam('Transverse arch tie',(x,-.55,h),(x,.55,h),.23,.23,'steel_light')
# Two period-independent original lantern housings, physically attached high.
for s in [-1,1]:
 x=s*5.7;cylinder('Suspended electrical conduit',(x,0,11.15),(x,0,9.24),.09,'copper',10)
 box('Lantern canopy',(x,0,9.17),(.67,.67,.28),'brass');box('Lantern body',(x,0,8.87),(.45,.45,.52),'steel')
 for n in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)]:
  nn=Vector(n);cc=Vector((x,0,8.87))+nn*.231;ss=(.04,.27,.34) if nn.x else (.27,.04,.34);box('Amber glass louvre',cc,ss,'amber');
 box('Lantern finial',(x,0,8.52),(.26,.26,.18),'bronze')
box('Crown joint',(0,0,14.95),(.80,.98,.50),'brass')
print('Nave geometry created')
# Four full-height wall bays per half-wall model, two different narrative families.
for side,sign in [('west',-1),('east',1)]:
 C=start(side,(sign*17.4,0,3.5));n=Vector((-sign,0,0));x=sign*20
 for j,u in enumerate([-8.1,-2.7,2.7,8.1]):
  f=(x, u,0)
  # At reachable height, full supported face lamination, no projecting false objects.
  face('Supported lower wall plinth',(x-sign*.009,u,.64),n,5.34,1.24,'dark')
  face('Supported narrative wall plate',(x-sign*.009,u,2.58),n,5.34,2.62,side+'_panel')
  face('Supported upper dado and department label',(x-sign*.009,u,4.66),n,5.34,1.46,side+'_title' if j==1 else 'steel')
  # Genuine depth and silhouette above reachable player hull: Gothic blind arches
  # with dark solid backing, cast iron mullions, ornament, junction housings.
  back=x-sign*.11;box('High fixed wall backing',(back,u,9.85),(.22,5.16,8.65),'stone' if j%2 else 'steel')
  box('Recessed high panel',(x-sign*.24,u,9.1),(.12,3.70,6.35),'dark')
  for y in [u-2.53,u+2.53]:
   box('Upper wall pier',(x-sign*.27,y,10.07),(.54,.42,8.84),'steel_light')
   box('Upper iron fillet',(x-sign*.58,y,10.15),(.075,.19,8.62),'brass')
   for h in [5.65,7,10.8,14.48]:box('Pier collar',(x-sign*.39,y,h),(.78,.66,.23),'bronze')
  for y in [u-1.72,u+1.72]:
   box('Blind arch jamb',(x-sign*.40,y,8.0),(.38,.31,4.6),'steel')
   box('Brass moulding',(x-sign*.62,y,8.1),(.08,.14,4.6),'brass')
  pp=[(x-sign*.43,u-1.72,10.28),(x-sign*.43,u-1.42,11.2),(x-sign*.43,u-.76,12.05),(x-sign*.43,u,12.65),(x-sign*.43,u+.76,12.05),(x-sign*.43,u+1.42,11.2),(x-sign*.43,u+1.72,10.28)]
  arch('Blind arch iron ribs',pp,.28,.27,'steel_light');arch('Blind arch brass ridge',[(q[0]-sign*.19,q[1],q[2]) for q in pp],.085,.11,'brass')
  for y in [u-.86,u,u+.86]:
   box('High archive/service mullion',(x-sign*.35,y,8.9),(.14,.11,5.98),'bronze' if side=='west' else 'copper')
   for h in [7.2,8.15,9.1,10.05]:box('Bladed ventilation grille',(x-sign*.40,y,h),(.18,.61,.09),'steel_light')
  # Distinct department practical housing, attached inside upper bay.
  box('Local practical housing',(x-sign*.49,u,5.91),(.58,2.55,.47),'steel');box('Local practical diffuser',(x-sign*.81,u,5.91),(.05,2.18,.26),'ice' if side=='west' else 'amber');box('Practical hood',(x-sign*.55,u,6.15),(.65,2.7,.16),'brass')
  # Tall equipment conduits backed by real wall.
  for s in [-1,1]:
   y=u+s*2.15;cylinder('Upper service conduit',(x-sign*.33,y,5.64),(x-sign*.33,y,14.65),.075,'copper' if side=='east' else 'steel_light',10)
  box('Horizontal wall crown rail',(x-sign*.22,u,14.84),(.44,5.24,.25),'bronze')
# Rear tribunal physically built on the existing steel plate/back wall.
C=start('rear',(0,21.2,4.2));n=Vector((0,-1,0))
for sign in [-1,1]:
 # Existing steel panel x±5, z=-22.5. Clear native light strip x±.15 h4..8.
 face('Supported tribunal base',(sign*2.64,22.490,.79),n,4.63,1.54,'pilaster')
 face('Supported tribunal upper dado',(sign*2.64,22.490,4.33),n,4.63,1.58,'pilaster')
 # Outer wall sections are exact sealed native masonry, not fake doorway.
 for x in [sign*8.15,sign*14.75]:
  face('Supported rear wall lower panel',(x,23.99,2.7),n,6.4,5.18,'west_panel' if sign<0 else 'east_panel')
  box('Rear high backing',(x,23.77,10.0),(6.42,.46,9.12),'steel')
  for z in [6,9,12,14.3]:box('Rear wall rib',(x,23.46,z),(6.30,.18,.15),'bronze')
  for xx in [x-2.9,x+2.9]:box('Rear high vertical upright',(xx,23.5,10.1),(.32,.55,9.0),'brass')
 # Large frame around existing vertical light, attached to steel h5.4..9 and rear wall above.
 for x in [sign*3.92,sign*4.68]:
  box('Tribunal lower upper-frame pier',(x,22.25,7.15),(.42,.50,3.3),'steel_light');box('Bronze capital fillet',(x,21.95,7.15),(.15,.10,3.2),'brass')
  beam('Tribunal wall-backed frame transition',(x,22.25,8.80),(x,23.48,10.10),.42,.46,'steel')
  box('Tribunal upper-frame pier',(x,23.52,10.74),(.43,.88,2.2),'steel_light')
 # Pointed crown connects physically to rear wall, preserving the existing central light.
 pp=[(sign*4.68,23.55,11.7),(sign*3.88,23.55,12.45),(sign*2.58,23.55,13.36),(sign*1.18,23.55,14.17),(0,23.55,14.65)]
 arch('Tribunal pointed outer rib',pp,.54,.52,'steel_light');arch('Tribunal inner fillet',[(x,y-.30,h-.14) for x,y,h in pp],.17,.20,'brass')
 box('Tribunal side practical housing',(sign*3.55,22.19,5.83),(.50,.62,.68),'steel');box('Tribunal side practical light',(sign*3.55,21.85,5.83),(.33,.04,.38),'amber' if sign<0 else 'ice')
# Original scales-of-records relief, recessed in the high sealed wall.
box('Tribunal crown backplate',(0,23.75,11.96),(5.4,.50,2.85),'dark')
cylinder('Circular cast scale seal',(0,23.55,12.0),(0,23.12,12.0),1.22,'bronze',32)
cylinder('Seal inward face',(0,23.12,12.0),(0,23.05,12.0),.99,'steel',32)
beam('Scale upright',(0,22.99,11.25),(0,22.99,12.74),.16,.13,'brass');beam('Scale balance',(-.82,22.97,12.48),(.82,22.97,12.48),.10,.10,'brass')
for sign in [-1,1]:
 for k in [-1,1]:beam('Scale chain',(sign*.67,22.95,12.47),(sign*.67+k*.27,22.95,11.68),.04,.035,'brass')
 beam('Scale pan',(sign*.67-.29,22.95,11.68),(sign*.67+.29,22.95,11.68),.10,.12,'brass')
box('Tribunal top sign housing',(0,23.80,10.27),(7.50,.40,.65),'bronze');face('Tribunal high title',(0,23.585,10.27),n,7.25,.56,'tribunal')
# State evidence is a supported paint/enamel plate on exact existing rear steel face;
# only immutable verdict result chooses one of four original art variants.
for mode in ['pending','order','compromise','residents']:
 C=start('seal_'+mode,(0,21.2,2.2));face('Supported exact verdict seal',(0,22.488,2.58),n,8.20,1.48,'seal_'+mode)
# Thin physical floor guide, never passing through hero foundations or native pillar base.
C=start('inlay',(0,0,.8))
for x in [-2.08,2.08]:
 for a,b in [(11.1,22.8),(-12.65,8.40),(-21.8,-15.65)]:
  N=math.ceil((b-a)/2.0)
  for i in range(N):
   z0=a+(b-a)*i/N;z1=a+(b-a)*(i+1)/N;face('Supported floor inlay',(x,-(z0+z1)/2,.010),(0,0,1),.42,z1-z0,'inlay')
# Extract exact Blender triangulated loops and UV (all original geometry/baked diffuse material).
rows=[];names=list(M)
for name,(co,anchor) in groups.items():
 p=[];nn=[];uv=[];mat=[]
 for ob in co.objects:
  me=ob.data;me.calc_loop_triangles()
  for t in me.loop_triangles:
   p.append([tuple(me.vertices[v].co) for v in t.vertices]);nn.append([tuple(t.normal) for _ in t.vertices]);uv.append([tuple(me.uv_layers.active.data[k].uv) for k in t.loops]);mat.append(names.index(me.materials[t.material_index].name))
 arr=np.array(p,'f4');assert len(arr)>0 and arr.min()>=-25 and arr.max()<=25
 np.savez_compressed(D/'kit'/f'{name}.npz',positions=arr,normals=np.array(nn,'f4'),uv=np.array(uv,'f4'),materials=np.array(mat,'i4'))
 rows.append({'name':name,'anchorLocalNative':anchor,'triangles':len(arr),'objects':len(co.objects),'bounds':[[float(x) for x in arr.reshape(-1,3).min(0)],[float(x) for x in arr.reshape(-1,3).max(0)]]});print(rows[-1])
(D/'kit'/'scene.json').write_text(json.dumps({'models':rows,'materials':names},indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(D/'kit'/'Tribunal-R39.blend'),compress=True)
