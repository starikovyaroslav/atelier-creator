"""Original Blender-authored machine cathedral, native metres +Y=-world z,+Z up."""
import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
R=Path(__file__).resolve().parents[1];D=R/'kit';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
NAMES=['steel','bronze','ceramic','inset','copper','teal','amber','sign'];M=[]
for i,n in enumerate(NAMES):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.65 if i in (0,1,4) else .08;bs.inputs['Roughness'].default_value=.65 if i!=2 else .83
 t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(R/'maps'/(n+'.png')));t.image.pack();nt.links.new(t.outputs['Color'],bs.inputs['Base Color'])
 h=nt.nodes.new('ShaderNodeTexImage');h.image=bpy.data.images.load(str(R/'maps'/(n+'_height.png')));h.image.colorspace_settings.name='Non-Color';h.image.pack();b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.023;nt.links.new(h.outputs['Color'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],bs.inputs['Normal'])
 if i in (5,6):nt.links.new(t.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.25
 M.append(m)
C={}
for role in ['stack','arch','wall','relay','rear']:
 c=bpy.data.collections.new(role);bpy.context.scene.collection.children.link(c);C[role]=c
def move(o,role,mat,name):
 for c in list(o.users_collection):c.objects.unlink(o)
 C[role].objects.link(o);o.name=name;o.data.materials.append(M[mat]);return o
def cube(role,name,center,size,mat,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);move(o,role,mat,name)
 # Face-local UV, including readable signs instead of cross-island cube atlas.
 layer=o.data.uv_layers.active
 for poly in o.data.polygons:
  no=poly.normal;axis=max(range(3),key=lambda j:abs(no[j]))
  uaxis,vaxis=((1,2) if axis==0 else (0,2) if axis==1 else (0,1))
  usign=(1 if no[0]>0 else -1) if axis==0 else (-1 if no[1]>0 else 1) if axis==1 else 1
  for li in poly.loop_indices:
   v=o.data.vertices[o.data.loops[li].vertex_index].co
   layer.data[li].uv=(.5+usign*v[uaxis]/size[uaxis],.5+v[vaxis]/size[vaxis])

 if bevel:
  mod=o.modifiers.new('machined chamfer','BEVEL');mod.width=bevel;mod.segments=1
  mod=o.modifiers.new('weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 return o
def cyl(role,name,a,b,r,mat,sides=12,r2=None):
 start,end=Vector(a),Vector(b);delta=end-start
 bpy.ops.mesh.primitive_cone_add(vertices=sides,radius1=r,radius2=r if r2 is None else r2,depth=delta.length,location=(start+end)/2);o=bpy.context.object;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();move(o,role,mat,name);return o
def beam(role,name,a,b,w,depth,mat,bevel=0):
 a,b=Vector(a),Vector(b);o=cube(role,name,(a+b)/2,(w,depth,(b-a).length),mat,bevel);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def arch(role,name,points,w,depth,mat):
 for i,(a,b) in enumerate(zip(points,points[1:])):beam(role,name+str(i),a,b,w,depth,mat,min(w*.15,.055))
# Actual transmission stacks: x ±1.2, y ±1.5, 0..8.5; grounded thin skins stay within native hull inflation.
for s in [-1,1]:
 # Side faces oriented along aisle; use layered frames not blank boxes.
 for h in [1.1,2.4,4,5.75,7.35]:
  t=.08 if h<3.1 else .27
  cube('stack','recess panel', (s*(1.2+t*.18),0,h),(.05 if h<3.1 else .16,2.25,1.10),3,.012)
  for yy in [-1.17,1.17]:
   cube('stack','vertical chassis rail',(s*(1.2+t*.38),yy,h),(.065 if h<3.1 else .22,.16,1.13),1,.018)
  for z in [h-.57,h+.57]:
   cube('stack','panel lip',(s*(1.2+t*.38),0,z),(.065 if h<3.1 else .22,2.46,.11),1,.015)
  for yy in [-.79,-.53,-.27,0,.27,.53,.79]:
   cube('stack','heat exchanger fins',(s*(1.2+t*.63),yy,h),(.047 if h<3.1 else .22,.10,.78),0,0)
  if h>=4:
   for yy in [-.94,.94]:
    cyl('stack','copper return',(s*1.40,yy,h-.43),(s*1.40,yy,h+.43),.075,4,8)
  else:
   cube('stack','tiny machine state',(s*1.247,0,h+.25),(.045,.42,.09),5 if h<2 else 6)
 # lower sign sits above old visible panel, tightly attached
 cube('stack','native signage face',(s*1.248,0,2.95),(.072,.68,.60),7,.008)
 # vertically fluted copper supply paths begin high above floor
 for yy in [-1.0,1.0]:
  cyl('stack','upper supply pipe',(s*1.34,yy,3.8),(s*1.34,yy,8.48),.105,4,10)
 for h in [4.6,6.6,8.3]:
  cube('stack','reinforcing horizontal frame',(s*1.32,0,h),(.21,2.58,.15),1,.02)
 # pointed industrial frame on each side apex high
 for yy in [-1.27,1.27]:
  beam('stack','side pointed braces',(s*1.45,yy,7.68),(s*.9,yy*.46,8.67),.23,.20,0,.035)
# Long-axis faces: existing rear cyan strips at 1.5,3.5,5.5,7.5 remain legible.
# Front and rear panels run in gaps and provide substantial eye-level silhouettes.
for ss in [-1,1]:
 for h in [.78,2.5,4.5,6.5]:
  dep=.06 if h<3.2 else .25
  cube('stack','axis face panel',(0,ss*(1.5+dep*.18),h),(2.12,.07 if h<3.2 else .19,1.15),3,.012)
  for xx in [-1.06,1.06]:
   cube('stack','axis fluted upright',(xx,ss*(1.5+dep*.42),h),(.12,.06 if h<3.2 else .20,1.22),1,0)
  for zz in [h-.57,h+.57]:
   cube('stack','axis rail',(0,ss*(1.5+dep*.42),zz),(2.16,.06 if h<3.2 else .20,.10),1,0)
  if h==2.5:
   cube('stack','axis Sector VII plate',(0,ss*1.548,h),(.70,.056,.71),7,.008)
  else:
   for xx in [-.73,-.48,-.23,.23,.48,.73]:
    cube('stack','axis rib',(xx,ss*(1.5+dep*.54),h),(.12,.045 if h<3.2 else .16,.81),0,0)
 # Gear-like original transmission medallion, no borrowed insignia.
 cyl('stack','circular authority seal',(0,ss*1.52,4.5),(0,ss*1.72,4.5),.40,1,16)
 cyl('stack','inset authority seal',(0,ss*1.715,4.5),(0,ss*1.75,4.5),.29,3,16)
 for a in range(8):
  q=a*2*pi/8;ob=cube('stack','seal tooth',(.43*cos(q),ss*1.64,4.5+.43*sin(q)),(.18,.16,.13),1,0);ob.rotation_euler.y=-q
# cap/rail shaft, main pylon already solid at y8.4–8.7, central rail .5 square from 8.7 to12.8
for z in [8.44,8.67]:
 for s in [-1,1]:
  cube('stack','cap edge',(s*1.32,0,z),(.15,3.15,.15),1,.02)
for y in [9.08,10.45,11.8]:
 cube('stack','insulated coil collar',(0,0,y),(1.19,1.19,.28),1,.06)
 for s in [-1,1]:
  cyl('stack','ceramic isolator',(s*.62,0,y-.33),(s*.62,0,y+.34),.125,2,10)
for x in [-.58,.58]:
 for y in [-.58,.58]:
  cyl('stack','shaft pipe',(x,y,8.75),(x,y,12.76),.08,4,10)
# native structural span across two pylons, grounded cap contacts x±6, y8.6. High-only.
points=[(-6,0,8.62),(-4.75,0,9.12),(-3.65,0,10.44),(-2.05,0,11.62),(0,0,12.26),(2.05,0,11.62),(3.65,0,10.44),(4.75,0,9.12),(6,0,8.62)]
for yy in [-.68,.68]:
 p=[(x,yy,h) for x,_,h in points];arch('arch','pointed rib',p,.36,.33,0);arch('arch','brass ridge',[(x,yy,h+.18) for x,_,h in points],.11,.40,1)
 for i,(x,_,h) in enumerate(points[1:-1]):cube('arch','rib gusset',(x,yy,h-.10),(.30,.48,.42),1,.035)
for x,_,z in points:
 beam('arch','transverse truss',(x,-.68,z),(x,.68,z),.18,.18,0,.022)
for i in range(len(points)-1):
 a,b=points[i],points[i+1];beam('arch','under cable',(a[0],-.38,a[2]-.39),(b[0],-.38,b[2]-.39),.08,.08,4);beam('arch','under cable',(a[0],.38,a[2]-.39),(b[0],.38,b[2]-.39),.08,.08,4)
for x in [-3.6,3.6]:
 cyl('arch','suspended conduit drop',(x,0,10.22),(x,0,8.81),.11,4,10);cube('arch','signal lantern',(x,0,8.74),(.38,.47,.45),0,.04);cube('arch','lantern aperture',(x,-.248,8.74),(.22,.04,.22),5,.015)
cube('arch','crown core',(0,0,12.22),(.55,.95,.50),1,.045)
for yy in [-.30,.30]:beam('arch','crown tie',(0,yy,12.31),(0,yy,13.07),.13,.14,0,.02)
# Wall-side original machine service facades. Local x=0 wall; face toward +X; low projection <=.083m.
for h in [1.6,3.1,4.7,6.5,8.3,10.1]:
 t=.05 if h<=3.1 else .28
 cube('wall','panel field',(t*.22,0,h),(.05 if h<=3.1 else .13,4.5,1.44),0,.018)
 for yy in [-2.27,2.27]:cube('wall','service buttress',(t*.37,yy,h),(.06 if h<=3.1 else .25,.18,1.65),1,.025)
 for z in [h-.72,h+.72]:cube('wall','service rail',(t*.4,0,z),(.06 if h<=3.1 else .24,4.65,.14),1,.018)
 if h>=4.7:
  for yy in [-1.6,-1.2,-.8,.8,1.2,1.6]:cube('wall','louvre',(t*.62,yy,h),(.12,.17,1.17),3,.02)
 else:
  cube('wall','ground inspection sign',(.05,0,h),(.055,.60,.65),7,.008)
for yy in [-1.95,1.95]:
 cyl('wall','copper high riser',(.25,yy,4.3),(.25,yy,11.8),.115,4,10)
for h in [5.50,9.10]:
 cube('wall','long utility light',(.29,0,h),(.15,2.45,.15),5,.018)
# Relay crown on exact rear solid column x ±1.4, native z−22..−21.3 -> y+21.3..22, height3..12.
# Local anchor at world (0,0,-21.6); front face y=-.30. Keep lower decorative elements <=.08 extension.
for s in [-1,1]:
 cube('relay','rear relay chassis rail',(s*1.28,-.33,4.4),(.17,.09,2.55),1,.02)
 cube('relay','upper fluted relay wing',(s*1.28,-.38,8.3),(.20,.33,5.0),0,.03)
 for h in [6.8,8.2,9.6,11.1]:
  cyl('relay','relay winding',(s*.92,-.42,h-.36),(s*.92,-.42,h+.36),.20,4,12)
  for zz in [h-.33,h+.33]:cube('relay','winding collar',(s*.92,-.47,zz),(.50,.42,.11),1,.02)
 for yy in [-.3,.3]:
  beam('relay','crown side ray',(s*1.2,yy,10.7),(s*.58,yy,12.35),.24,.19,1,.03)
  beam('relay','crown buttress',(s*.58,yy,12.35),(0,yy,12.84),.24,.19,0,.03)
cube('relay','low authority plaque',(0,-.335,4.65),(.72,.058,.70),7,.008)
cube('relay','native high crown tie',(0,0,12.66),(.45,.65,.80),0,.035)
for h in [7.05,8.25,9.45,10.5]:
 for s in [-1,1]:cube('relay','signal indicator trim',(s*.46,-.44,h),(.14,.16,.50),5,.025)
# Rear upper relay gallery: independent Gothic frame, anchored directly into
# the actual rear wall at local y=0, below nothing playable. Scope above 7m.
for s in [-1,1]:
 pts=[(s*11,-.72,7.20),(s*9.4,-.72,8.0),(s*7.4,-.72,9.3),(s*4.8,-.72,10.9),(s*2.7,-.72,12.0),(0,-.72,12.62)]
 arch('rear','rear axial buttress',pts,.38,.55,0)
 arch('rear','rear brass ribbon',[(x,y-.27,z) for x,y,z in pts],.105,.13,1)
 for x,_,z in pts[:-1]:
  beam('rear','wall support',(x,.06,z),(x,-.73,z),.32,.30,0,.03)
  cube('rear','bolted gusset',(x,-.89,z),(.39,.17,.42),1,.028)
 for x in [s*10.4,s*8,s*5.9,s*3.6]:
  z=8.1+(.38*(10.4-abs(x)))
  cyl('rear','upper return line',(x,-.40,6.85),(x,-.40,z),.13,4,10)
  beam('rear','rear support bracket',(x,.05,6.98),(x,-.42,6.98),.17,.16,0,.02)
  cube('rear','receiver lens',(x,-.47,7.04),(.42,.22,.33),5,.03)
cube('rear','rear crown mount',(0,-.48,12.66),(.50,1.05,.48),1,.04)
beam('rear','ceiling connection',(0,-.65,12.76),(0,-.65,13.07),.19,.25,0,.02)
# Export evaluated Blender triangles plus exact per-loop normals UV.
dg=bpy.context.evaluated_depsgraph_get();summary={}
for role,c in C.items():
 pos=[];norm=[];uv=[];mat=[]
 for o in c.objects:
  eo=o.evaluated_get(dg);mesh=eo.to_mesh(preserve_all_data_layers=True,depsgraph=dg);mesh.calc_loop_triangles();mx=eo.matrix_world;nm=mx.to_3x3().inverted().transposed()
  if not mesh.uv_layers:raise Exception('no UV '+o.name)
  for t in mesh.loop_triangles:
   pp=[];nn=[];uu=[]
   for loop,vi in zip(t.loops,t.vertices):
    pp.append(tuple(mx@mesh.vertices[vi].co));nn.append(tuple((nm@mesh.corner_normals[loop].vector).normalized()));uu.append(tuple(mesh.uv_layers.active.data[loop].uv))
   pos.append(pp);norm.append(nn);uv.append(uu);mat.append(NAMES.index(o.data.materials[0].name))
  eo.to_mesh_clear()
 a=np.array(pos,dtype=np.float32);np.savez_compressed(D/('vox_r33_'+role+'.npz'),positions=a,normals=np.array(norm,dtype=np.float32),uv=np.array(uv,dtype=np.float32),materials=np.array(mat,dtype=np.int32));summary[role]={'triangles':len(a),'objects':len(c.objects),'bounds':[a.min((0,1)).tolist(),a.max((0,1)).tolist()]}
(D/'scene.json').write_text(json.dumps(summary,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(D/'vox_r33_machine_cathedral.blend'));print(summary)
