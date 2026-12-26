"""Original Blender-authored service-gallery structural sequence. Existing
native BSP wall backs and inaccessible overhead spans only; no collision
mutation. Authored world (x,h,z) metres mapped into native (x,-z,h)."""
import bpy,sys,json,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True)
materials=[]
for i,n in enumerate(['iron','bronze','ceramic','lamp']):
 m=bpy.data.materials.new('VII '+n);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.65 if i<2 else .15;bs.inputs['Roughness'].default_value=.75
 for suffix,pos in [('',(-600,160)),('_normal',(-600,-40)),('_rough',(-600,-250))]:
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(out/(n+suffix+'.png')));t.image.colorspace_settings.name='sRGB' if not suffix else 'Non-Color';t.image.pack();t.location=pos
  if not suffix:nt.links.new(t.outputs['Color'],bs.inputs['Base Color'])
  elif suffix=='_normal':
   nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.5;nt.links.new(t.outputs['Color'],nn.inputs['Color']);nt.links.new(nn.outputs['Normal'],bs.inputs['Normal'])
  else:nt.links.new(t.outputs['Color'],bs.inputs['Roughness'])
 materials.append(m)
names=['service_arch_spans','service_wall_bays','service_signal_gantry'];cols=[]
for n in names:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);cols.append(c)
G=0;supports=[]
def native(p):return Vector((p[0],-p[2],p[1]))
def attach(ob,n,mat):
 ob.name=n;ob.data.materials.append(materials[mat]);cols[G].objects.link(ob)
 for c in list(ob.users_collection):
  if c!=cols[G]:c.objects.unlink(ob)
 ob['group']=names[G];ob['materialIndex']=mat;return ob
def box(n,p,size,mat=0,bevel=.016,quat=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=native(p));ob=bpy.context.object;ob.scale=(size[0],size[2],size[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if quat is not None:ob.rotation_mode='QUATERNION';ob.rotation_quaternion=quat
 attach(ob,n,mat)
 if bevel>0:
  mod=ob.modifiers.new('Cast edge','BEVEL');mod.width=min(bevel,min(size)*.22);mod.segments=1;mod.affect='EDGES'
 return ob
def beam(n,a,b,width,depth,mat=0,bevel=.018):
 A=native(a);B=native(b);d=B-A;L=d.length;assert L>.01
 # box() converts friendly dims to native dimensions: local native Z length.
 p=((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2)
 return box(n,p,(width,L,depth),mat,bevel,d.to_track_quat('Z','Y'))
def pipe(n,a,b,r,mat=0,verts=10):
 A=native(a);B=native(b);d=B-A;bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=d.length,end_fill_type='NGON',location=(A+B)/2)
 ob=bpy.context.object;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=d.to_track_quat('Z','Y');attach(ob,n,mat)
 for f in ob.data.polygons:f.use_smooth=len(f.vertices)==4
 return ob
# G0: two connected pointed industrial arch spans; left spring backed by
# existing x7.05 wall, right spring by x18 outer wall. No near floor solids.
G=0;spring=7.55;apex=10.25;left=7.18;right=18.04;mid=(left+right)/2
for zi,depth in enumerate([3.6,-6.0]):
 points=[]
 for i in range(7):
  t=i/6;x=left+(mid-left)*t;y=spring+(apex-spring)*(2*t-t*t);points.append((x,y,depth))
 for i in range(1,7):
  t=i/6;x=mid+(right-mid)*t;y=spring+(apex-spring)*(1-t*t);points.append((x,y,depth))
 for i,(a,b) in enumerate(zip(points,points[1:])):
  beam(f'Span {zi} cast voussoir {i}',a,b,.46,.46,0)
  za=depth+.245;beam(f'Span {zi} bronze facing {i}',(a[0],a[1]-.03,za),(b[0],b[1]-.03,za),.10,.075,1,.008)
 for x in (left,right):
  box('Built-in spring bearing',(x,spring-.20,depth),(.66,.66,.82),0)
  box('Spring edge',(x,spring-.20,depth+.37),(.52,.42,.10),1,.008)
  if x==right:supports.append(dict(name=f'arch{zi}-right-spring',world=[x,spring-.2,depth],type='old-world-solid'))
  else:
   beam('Suspended load-bearing steel rod',(x,spring+.20,depth),(x,16.08,depth),.20,.25,0)
   box('Ceiling suspension collar',(x,15.83,depth),(.58,.46,.65),1)
   supports.append(dict(name=f'arch{zi}-ceiling',world=[x,16.12,depth],type='old-world-solid'))
 box('Crown splice',(mid,apex-.04,depth),(.45,.49,.61),1)
for x in (7.55,17.52):
 beam('Longitudinal spring rail',(x,7.67,3.6),(x,7.67,-6.0),.34,.36,0)
 beam('Lower brass cable cover',(x,7.45,3.6),(x,7.45,-6.0),.11,.13,1)
# Upper longitudinal tie and restrained diagonal gussets. Geometry carries
# actual lamp/cable logic rather than floating decoration.
beam('Crown longitudinal tie',(mid,10.14,3.6),(mid,10.14,-6.0),.33,.34,0)
for s in (-1,1):
 beam('Upper diagonal transfer',(mid+s*2.2,9.45,3.6),(mid+s*1.0,9.95,-6.0),.19,.25,0)
# G1: outer wall continuous steel inspection bays within existing wall player
# margin. Panels do not extend further than x17.56 at reachable heights.
G=1
for k,z in enumerate([7.0,4.35,1.70,-.95]):
 box(f'Wall bearing panel {k}',(17.94,2.94,z),(.18,4.9,2.38),0)
 box(f'Inset ceramic panel {k}',(17.83,2.94,z),(.085,4.42,2.06),2,.014)
 for q in (-1,1):
  box(f'Cast vertical rib {k}',(17.70,2.94,z+q*1.055),(.20,4.86,.19),0)
  box(f'Rib bronze strip {k}',(17.59,2.94,z+q*1.055),(.07,4.21,.075),1,.006)
  for h in (.68,2.24,3.80,5.28):
   pipe('Masonry anchor bolt',(17.64,h,z+q*1.055),(17.57,h,z+q*1.055),.045,1,8)
 for h in (.55,5.34):
  box('Panel structural rail',(17.72,h,z),(.15,.19,2.20),0)
 box('Maintenance cover',(17.70,1.32,z),(.18,.65,1.54),0)
 box('Maintenance cover rebate',(17.60,1.32,z),(.07,.48,1.36),1,.012)
 for h in (3.70,3.94,4.18):box('High vent rib',(17.64,h,z),(.11,.085,1.28),0,.007)
 if k==1:
  box('Wall practical bronze housing',(17.65,3.35,z),(.15,.42,.62),1,.025)
  box('Wall practical pale lens',(17.55,3.35,z),(.06,.31,.49),3,.016)
 supports.append(dict(name='wall-bay-back',world=[18.06,2.94,z],type='old-world-solid'))
# Continuous conduits sit high, carried by real wall brackets. Distinct from
# repeated former stock pipes; end bends lead toward source shaft.
for h,radius,mat in ((5.61,.10,0),(5.88,.075,1)):
 pipe('Main signal cable',(17.55,h,8.4),(17.55,h,-2.1),radius,mat)
 for z in [7,4.35,1.7,-.95]:
  box('Wall cable clamp',(17.67,h,z),(.26,.28,.16),0)
# Exact native fit v1 identified reachable wall trim protruding below
# existing blocked hull margin at several z positions. Move only these wall
# objects +0.10 m toward the verified outer wall; no new collision added.
for ob in cols[1].objects:
 ob.location.x+=.12
bpy.context.view_layer.update()
# G2: existing panel remains the actual interactable. Build frame around the
# backdrop, conduit above player and source lamp exactly at the native shaft
# origin x14,z−3,height5.1. No new misleading object prompts.
G=2
for x in (11.25,16.92):
 box('Signal backwall pier',(x,3.55,-7.37),(.55,5.8,.20),0)
 box('Pier bronze datum',(x,3.55,-7.25),(.22,5.23,.08),1,.009)
 for h in (1.1,2.8,4.5,6.1):box('Heavy pier flange',(x,h,-7.24),(.65,.23,.18),0)
 supports.append(dict(name='signal-pier-back',world=[x,3.55,-7.56],type='old-world-solid'))
beam('Signal overhead backwall header',(10.7,6.42,-7.35),(17.1,6.42,-7.35),.49,.38,0)
beam('Signal bronze header inset',(10.95,6.36,-7.14),(16.85,6.36,-7.14),.12,.08,1,.008)
# Three conduit lines form a believable link from existing wall fan bank
# to the functional signal node (upper support avoids physical trace).
for x in (12.75,14.0,15.25):
 pipe('Signal input conduit',(x,7.78,-7.16),(x,7.78,-4.15),.10,0)
 pipe('Angular elbow',(x,7.78,-4.15),(x,7.52,-3.10),.10,1)
 pipe('Vertical lamp/service drop',(x,7.52,-3.10),(x,7.25,-3.10),.09,0)
 for z in (-6.2,-4.9):
  box('Conduit guide clamp',(x,7.78,z),(.29,.27,.16),0)
# One large practical source aligns exactly with the approved engine shaft.
box('Signal luminaire structural yoke',(14,7.54,-3.0),(1.24,.35,.76),0)
box('Lamp bronze gasket',(14,7.38,-3.0),(1.14,.14,.65),1)
box('Pale ceramic lamp lens',(14,7.285,-3.0),(1.00,.11,.51),3,.014)
for x in (13.70,14.00,14.30):box('Lamp protective cage',(x,7.22,-3.0),(.065,.06,.58),0,.004)
for z in (-3.31,-2.69):box('Lamp long side shade',(14,7.36,z),(1.18,.24,.09),0)
# Original source located in free space: use no substantial geometry at h5.1.
pipe('Thin non-solid light feed',(14,7.22,-3.0),(14,5.16,-3.0),.018,0,6)
box('Tiny decorative emitter',(14,5.10,-3.0),(.16,.07,.16),3,.006)
# Small original Roman VII emboss on the upper backing (not a copied emblem).
for i,(x0,x1) in enumerate([(13.50,13.70),(13.70,13.90),(14.08,14.08),(14.29,14.29)]):
 ha=5.95 if i!=1 else 5.68;hb=5.68 if i==0 else 5.95 if i==1 else 5.68
 beam('Original VII raised mark',(x0,ha,-7.10),(x1,hb,-7.10),.07,.04,1,.004)
# Model source geometry is actually evaluated in Blender and exported with
# per-corner native UV/normals. No procedural engine geometry.
anchors=[(12.55,11.1,-1.20),(17.82,3.25,3.0),(14.0,4.2,-5.5)];records=[]
for k,c in enumerate(cols):
 dep=bpy.context.evaluated_depsgraph_get();pos=[];norm=[];uv=[];mats=[]
 for ob in c.objects:
  ev=ob.evaluated_get(dep);me=ev.to_mesh();me.calc_loop_triangles();mt=int(ob['materialIndex'])
  for t in me.loop_triangles:
   q=[tuple(ev.matrix_world@me.vertices[vi].co) for vi in t.vertices];nn=[tuple((ev.matrix_world.to_3x3()@me.corner_normals[l].vector).normalized()) for l in t.loops];tt=[tuple(me.uv_layers.active.data[l].uv) for l in t.loops]
   if np.linalg.norm(np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]))<1e-10:continue
   pos.append(q);norm.append(nn);uv.append(tt);mats.append(mt)
  ev.to_mesh_clear()
 pos=np.array(pos,dtype=np.float32);norm=np.array(norm,dtype=np.float32);uv=np.array(uv,dtype=np.float32);mats=np.array(mats,dtype=np.int32);cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);L=np.linalg.norm(cross,axis=1);dot=((cross/L[:,None])*norm.mean(1)).sum(1)
 assert L.min()>0 and dot.min()>.01 and len(pos)<6800
 np.savez_compressed(out/(names[k]+'.npz'),positions=pos,normals=norm,uv=uv,materials=mats)
 nativeAnchor=(native(anchors[k])*36);lo=pos.reshape(-1,3).min(0)*36;hi=pos.reshape(-1,3).max(0)*36
 records.append(dict(group=k,id=names[k],objects=len(c.objects),triangles=len(pos),anchorNative=list(nativeAnchor),boundsNative=[lo.tolist(),hi.tolist()],minOutwardDot=float(dot.min())))
# Inspectable editable view camera, not user game screenshot.
camd=bpy.data.cameras.new('Service approach study');cam=bpy.data.objects.new('Service approach study',camd);bpy.context.collection.objects.link(cam);cam.location=native((11.5,1.78,9.4));d=native((14,4,-3.9))-cam.location;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();camd.lens=24;bpy.context.scene.camera=cam
bpy.context.scene['nativeScope']='V54 Shift exact service wall/gate, wall-backed and inaccessible overhead only; no physical new solids'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'shift_r14_service_architecture.blend'),compress=True)
proof=dict(status='Blender-authored-service-architecture',groups=records,supports=supports,sourceShaftWorld=[14,5.1,-3.0],nativeModelScope='original steel/bronze/ceramic fixture kit; no combat or new traces',objects=sum(x['objects'] for x in records),triangles=sum(x['triangles'] for x in records))
(out/'service-kit-blender.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
