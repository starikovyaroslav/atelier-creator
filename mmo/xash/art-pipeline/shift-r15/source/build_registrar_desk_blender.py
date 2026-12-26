"""Original VII registration counter cladding and readable paper/stamp station.
All authored geometry in Blender; preserve existing native brush and prior
hero visual envelope. Tiny paper/tray decor only above the solid counter.
"""
import bpy,sys,json,math
from pathlib import Path
import numpy as np
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.read_factory_settings(use_empty=True)
mats=[]
for name in ['iron','bronze','dark','sign','paper']:
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(out/(name+'.png')));t.image.pack();nt.links.new(t.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.72;mats.append(m)
def coord(p):return (p[0],-p[2],p[1])
def finish(o,n,material):
 o.name=n;o.data.materials.append(mats[material]);return o
def box(n,center,size,material,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=coord(center));o=bpy.context.object;o.scale=(size[0],size[2],size[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel and n in ('Cast counter post','Main counter sign recessed steel','Overhead registration sign bronze frame','Lower charcoal service rail','Upper bronze work rail'):
  b=o.modifiers.new('Eased foundry edge','BEVEL');b.width=bevel;b.segments=1;b.affect='EDGES';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=b.name)
 return finish(o,n,material)
def plate(n,x,h,z,w,t,material):
 # native world convention Blender x,-z,h. Front face normal corresponds +z world.
 vertices=[coord((x-w/2,h-t/2,z)),coord((x+w/2,h-t/2,z)),coord((x+w/2,h+t/2,z)),coord((x-w/2,h+t/2,z))]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(vertices,[],[(0,1,2,3)]);mesh.update();o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o);uv=mesh.uv_layers.new(name='UVMap')
 for i,uvc in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=uvc
 return finish(o,n,material)
def screw(n,x,h,z,r=.025):
 bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=.025,location=coord((x,h,z)),rotation=(math.pi/2,0,0));return finish(bpy.context.object,n,1)
# Old physical foundation x±2.4,z[-.8,.2],h[0,1.15]. Visual fascia
# extends at most old model .11m front, no new blocking shape.
box('Lower charcoal service rail',(0,.12,.225),(4.68,.12,.05),2,.009)
box('Upper bronze work rail',(0,1.05,.235),(4.69,.12,.07),1,.012)
for x in [-2.22,2.22]:
 box('Cast counter post',(x,.565,.243),(.21,1.02,.075),0,.015)
 box('Bronze vertical inlay',(x,.565,.285),(.075,.82,.035),1,.006)
 for h in (.18,.42,.72,.99):screw('Counter post rivet',x,h,.290)
for x in [-1.82,1.82]:
 box('Inset panel',(x,.57,.227),(.68,.78,.045),2,.012)
 for off in [-.21,0,.21]:box('Original steel stamped rib',(x+off,.57,.258),(.064,.64,.027),0,.004)
# Central readable signage on counter front, previous anchor unchanged.
box('Main counter sign recessed steel',(0,.65,.242),(2.75,.64,.054),2,.008)
box('Main sign thin bronze bezel',(0,.65,.277),(2.70,.60,.023),1,.005)
plate('Main plaque typography',0,.65,.293,2.64,.54,3)
for x in [-1.36,1.36]:
 for h in (.37,.93):screw('Plaque corner rivet',x,h,.291,.021)
# Upper sign preserves old visual placement and envelope subject to old
# scene supports. No new large vertical ghost obstacles.
box('Overhead registration sign bronze frame',(0,3.04,.244),(2.86,.74,.08),1,.008)
box('Overhead dark recessed label',(0,3.04,.282),(2.75,.65,.028),2,.005)
plate('Upper wayfinding typography',0,3.04,.300,2.68,.60,3)
for x in [-1.38,1.38]:
 for h in (2.72,3.35):screw('Upper sign rivet',x,h,.291,.021)
# Low, non-solid everyday desk objects placed on old native counter itself;
# shallow ledger, tray and stamped papers, not interactable obstruction.
box('Left shallow docket tray',(-1.42,1.167,-.29),(.67,.03,.53),2,.006)
for x in [-1.72,-1.12]:box('Tray shallow side',(x,1.193,-.29),(.035,.038,.50),1,.004)
for z in [-.52,-.06]:box('Tray shallow edge',(-1.42,1.193,z),(.62,.038,.035),1,.004)
box('Stack of stamped paper',(-1.42,1.192,-.29),(.47,.033,.40),4,.002)
box('Open thick duty ledger',(1.04,1.178,-.28),(.78,.045,.51),4,.004)
box('Ledger spine binding',(1.04,1.207,-.28),(.036,.016,.50),1,.003)
box('Small brass seal stamp',(1.64,1.196,-.31),(.16,.07,.15),1,.006)
box('Stamp wax pad',(1.64,1.153,-.31),(.26,.012,.23),2,.002)
# Actual evaluated Blender triangle export.
dg=bpy.context.evaluated_depsgraph_get();positions=[];normals=[];uvs=[];ids=[];record=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();v=e.matrix_world;normalMat=v.to_3x3().inverted().transposed();uv=m.uv_layers.active.data
 n0=len(positions)
 for t in m.loop_triangles:
  positions.append([list(v@m.vertices[i].co) for i in t.vertices]);normals.append([list((normalMat@m.corner_normals[i].vector).normalized()) for i in t.loops]);uvs.append([list(uv[i].uv) for i in t.loops]);ids.append(mats.index(o.data.materials[t.material_index]))
 record.append({'name':o.name,'tris':len(positions)-n0});e.to_mesh_clear()
pos=np.array(positions);nor=np.array(normals);uv=np.array(uvs);mi=np.array(ids)
print('triangle count',len(pos));assert len(pos)<=1600 and pos.shape==nor.shape and uv.shape==(len(pos),3,2)
# Explicit prior hero envelope x±2.39, native y rel[-.61,.48],
# world z[-.78,.31], floor h[.046,3.43]. Native x,-z,h here.
lo=pos.reshape(-1,3).min(0);hi=pos.reshape(-1,3).max(0)
assert np.all(lo>=np.array([-2.39,-.31,.046])-1e-5) and np.all(hi<=np.array([2.39,.78,3.43])+1e-5),(lo,hi)
np.savez_compressed(out/'registrar_desk.npz',positions=pos,normals=nor,uv=uv,materials=mi)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'registrar_desk.blend'))
(out/'blender.proof.json').write_text(json.dumps({'status':'Blender-original-desk','objects':record,'triangles':len(pos),'boundsNativeMeters':[lo.tolist(),hi.tolist()],'priorEnvelopeRetained':True,'foundationUnchanged':True,'lowCounterDecorMaxM':1.231},indent=2)+'\n')
print('desk',len(pos),lo,hi)
