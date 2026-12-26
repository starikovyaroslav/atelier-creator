"""Original R22 Signal Cathedral Blender architectural sequence. Existing
native BSP wall backs and inaccessible overhead spans only; no collision
mutation. Authored world (x,h,z) metres mapped into native (x,-z,h)."""
import bpy,sys,json,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True)
materials=[]
for i,n in enumerate(['castIron','oxidizedBrass','blueEnamel','redOxide','porcelain','lamp','signAtlas','blackRubber','dialFace']):
 m=bpy.data.materials.new('VII '+n);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.65 if i in (0,1) else .08;bs.inputs['Roughness'].default_value=.75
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
# Readable relief on the wall in native coordinates. UVs explicitly aligned to
# the visible surface and a single row of the original sign atlas.
def sign(n,p,size,row,axis):
 ob=box(n,p,size,6,0);me=ob.data;uv=me.uv_layers.active
 for face in me.polygons:
  for li in face.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co
   u=(v.x/size[0]+.5) if axis=='back' else ((-v.y/size[2]+.5) if axis=='right' else (v.y/size[2]+.5))
   vv=v.z/size[1]+.5;uv.data[li].uv=(max(0,min(1,u)),1-(row+1-max(0,min(1,vv)))/4)
 return ob
def bolt(n,a,b,r=.047,mat=1):return pipe(n,a,b,r,mat,8)
# 21: deep sculpted pointed iron spans. Old clear head envelope >252u;
# spring bearings and suspension use existing native x18 and roof support.
G=0;left,right,spring,apex=7.18,18.04,7.74,11.05;mid=(left+right)/2
for zi,z in enumerate([3.6,-1.15,-6.0]):
 pts=[]
 for i in range(9):
  t=i/8;pts.append((left+(mid-left)*t,spring+(apex-spring)*(1-(1-t)**2),z))
 for i in range(1,9):
  t=i/8;pts.append((mid+(right-mid)*t,spring+(apex-spring)*(1-t*t),z))
 for j,(a,b) in enumerate(zip(pts,pts[1:])):
  beam(f'Cast structural voussoir {zi}/{j}',a,b,.57,.68,0,.025)
  beam('Inset bronze flange',(a[0],a[1]-.02,z+.36),(b[0],b[1]-.02,z+.36),.11,.07,1,.005)
  if j in [2,5,10,13]:
   # Upper gusset reads as real load transfer, not a decorative thin bar.
   c=((a[0]+b[0])/2,(a[1]+b[1])/2+.35,z);beam('Load bearing upper gusset',c,(c[0],min(13.5,c[1]+1.2),z),.31,.33,0,.014)
 for x in [left,right]:
  box('Heavy spring key',(x,spring-.14,z),(.72,.62,.94),0,.028)
  box('Spring bronze trim',(x,spring-.12,z+.45),(.53,.39,.09),1,.009)
  if x==left:
   beam('Suspended spring tension support',(x,spring+.21,z),(x,16.08,z),.24,.3,0);box('Ceiling suspension collar',(x,15.83,z),(.62,.44,.72),1,.012);supports.append(dict(name='new-span ceiling anchor',world=[x,16.12,z],type='old-world-solid'))
  else:supports.append(dict(name='new-span wall spring',world=[x,spring-.15,z],type='old-world-solid'))
 box('Crown locking boss',(mid,apex,z),(.56,.56,.79),1,.023)
# Heavy original industrial cable trunk and side branch raceways continue
# across three spans above the physically reachable jump/head envelope.
for x in [8.1,17.15]:
 beam('Deep longitudinal carrier',(x,8.28,3.95),(x,8.28,-6.32),.43,.48,0,.025)
 beam('Oxidized flange rail',(x,8.08,3.95),(x,8.08,-6.32),.10,.14,1,.009)
for x in [10.65,12.61,14.55]:
 beam('Duct backbone',(x,10.85,3.95),(x,10.85,-6.32),.37,.29,0,.016)
 pipe('Power insulation trunk',(x+.24,10.61,3.95),(x+.24,10.61,-6.32),.09,7,10)
 for z in [3.6,-1.15,-6.0]:box('Duct clamp',(x+.18,10.71,z),(.53,.23,.18),1,.012)
for s in [-1,1]:
 beam('Diagonal tension transfer',(mid+s*2.4,9.45,3.6),(mid+s*1.4,10.3,-1.15),.22,.26,0,.011)
 beam('Diagonal tension transfer',(mid+s*1.4,10.3,-1.15),(mid+s*2.4,9.45,-6.0),.22,.26,0,.011)
# 19: four DIFFERENT actual wall bay functions. All new front faces remain
# behind native blocked standing/crouch margin, x>=17.58; no phantom assets.
G=1
for k,z in enumerate([7.0,4.35,1.70,-.95]):
 box('Recessed machine housing '+str(k),(17.985,2.94,z),(.22,4.9,2.38),0,.025)
 box('Inlaid maintenance face '+str(k),(17.84,2.94,z),(.10,4.45,2.10),[0,2,3,2][k],.018)
 for s in [-1,1]:
  box('Cast edge bearing',(17.72,2.94,z+s*1.06),(.19,4.86,.17),0,.015)
  box('Brass rail inset',(17.60,2.94,z+s*1.06),(.034,4.22,.07),1,.003)
  for h in [.72,2.25,3.75,5.18]:bolt('Anchor bolt',(17.67,h,z+s*1.06),(17.59,h,z+s*1.06),.045)
 for h in [.55,5.34]:box('Load bearing horizontal rail',(17.70,h,z),(.13,.18,2.2),0,.012)
 # Wide equipment label framed as part of housing, not separately pasted.
 box('Equipment cartouche',(17.70,4.91,z),(.12,.44,1.89),1,.015)
 sign('Numbered equipment legend',(17.625,4.91,z),(.024,.35,1.79),k,'right')
 if k==0:
  # Intake: recessed black ventilation duct with strong cast louvre silhouette.
  box('Intake throat recess',(17.72,3.00,z),(.10,2.78,1.73),7,.012)
  for h in np.linspace(1.78,4.22,7):box('Air intake slanted louver',(17.62,float(h),z),(.075,.16,1.62),0,.014)
  box('Low removable strainer',(17.66,1.06,z),(.105,.56,1.60),1,.01)
  for zz in [-.54,0,.54]:box('Strainer narrow black panel',(17.58,1.06,z+zz),(.035,.39,.43),7,.006)
 elif k==1:
  # Pressure regulator: three visible mechanical gauge bezels, copper manifold.
  for zz,h,r0 in [(-.49,3.51,.37),(.49,3.51,.37),(0,2.55,.43)]:
   pipe('Pressure dial cast ring',(17.73,h,z+zz),(17.59,h,z+zz),r0,1,16)
   ob=pipe('Calibrated original dial face',(17.60,h,z+zz),(17.57,h,z+zz),r0*.80,8,24);bpy.context.view_layer.update();rr=r0*.80;uv=ob.data.uv_layers.active
   for loop in ob.data.loops:
    v=ob.matrix_world@ob.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(max(0,min(1,(-v.y-(z+zz))/(2*rr)+.5)),max(0,min(1,(v.z-h)/(2*rr)+.5)))
  pipe('Pressure manifold',(17.65,1.36,z-.76),(17.65,1.36,z+.76),.078,1,10)
  for zz in [-.49,.49]:pipe('Branch feed',(17.65,1.36,z+zz),(17.65,2.05,z+zz),.055,1,10)
 elif k==2:
  # Red sealed section: two inset interlocked cast door leaves and locks.
  for s in [-1,1]:
   box('Sealed access leaf',(17.71,2.82,z+s*.47),(.10,2.88,.87),3,.022)
   box('Door relief press',(17.64,2.83,z+s*.47),(.042,2.56,.67),0,.014)
   for h in [1.63,4.02]:box('Door cast hinge',(17.60,h,z+s*.83),(.043,.21,.092),1,.005)
  box('Interlock iron bar',(17.61,2.55,z),(.05,.13,1.51),1,.009)
  pipe('Interlock security seal',(17.66,2.55,z),(17.565,2.55,z),.14,1,12)
  box('Seal inset charcoal',(17.565,2.55,z),(.018,.08,.12),7,.004)
 elif k==3:
  # Distribution: dark ceramic bus bank, insulated terminals, cable channels.
  box('Distribution recess',(17.71,2.78,z),(.12,2.88,1.79),7,.018)
  for i in range(6):
   zz=z-.70+i*.28;box('Ceramic fuse block',(17.64,3.12,zz),(.074,.85,.20),4,.012)
   box('Fuse mounting end',(17.58,3.12,zz),(.028,.62,.14),2,.005)
   pipe('Insulated drop cable',(17.63,1.63,zz),(17.63,2.71,zz),.045,7,8)
  box('Distribution mounting rail',(17.61,2.28,z),(.045,.16,1.74),1,.009)
 supports.append(dict(name='wall bay structural bearing '+str(k),world=[18.06,2.94,z],type='old-world-solid'))
# Wall conduits stay within previous backing envelope.
for h,r2,mat in [(5.64,.078,0),(5.91,.058,1)]:
 pipe('Main wall service feed',(17.67,h,8.40),(17.67,h,-2.1),r2,mat,10)
 for z in [7,4.35,1.7,-.95]:box('Old-wall cable clamp',(17.72,h,z),(.23,.24,.15),0,.01)
# 20: massive signal focal portal. Preserve native fan bank and actual
# interactive terminal; no replacement model or covered collision/quest.
G=2
for x in [11.25,16.92]:
 box('Signal foundation pier',(x,3.55,-7.37),(.64,5.8,.20),0,.02)
 box('Signal dark inset rib',(x,3.55,-7.24),(.34,5.15,.085),2,.013)
 for h in [1.1,2.8,4.5,6.1]:box('Heavy pier flange',(x,h,-7.23),(.78,.28,.16),0,.015)
 for h in [1.1,2.8,4.5,6.1]:box('Pier flange brass lip',(x,h,-7.13),(.69,.105,.04),1,.006)
 supports.append(dict(name='signal pier source back',world=[x,3.55,-7.56],type='old-world-solid'))
beam('Signal portal cast header',(10.70,6.52,-7.35),(17.10,6.52,-7.35),.62,.34,0,.026)
beam('Portal header brass inset',(10.98,6.45,-7.14),(16.82,6.45,-7.14),.12,.075,1,.008)
# Pointed portal top, above existing equipment and physically backed at rear.
beam('Portal crowned left inset',(11.30,7.15,-7.30),(14.08,8.55,-7.30),.31,.15,0,.016)
beam('Portal crowned right inset',(14.08,8.55,-7.30),(16.90,7.15,-7.30),.31,.15,0,.016)
beam('Brass crowned left lip',(11.30,7.18,-7.19),(14.08,8.59,-7.19),.075,.04,1,.005)
beam('Brass crowned right lip',(14.08,8.59,-7.19),(16.90,7.18,-7.19),.075,.04,1,.005)
for x in [11.30,16.90]:
 box('Crown bearing splice from existing pier',(x,6.71,-7.60),(.30,1.18,.15),0,.012)
 box('Crown embedded structural joint',(x,7.22,-7.40),(.37,.31,.37),0,.015)
 supports.append(dict(name='crown bearing splice existing solid',world=[x,6.20,-7.60],type='old-world-solid'))
for x in [12.75,14,15.25]:
 pipe('Signal upper armored cable',(x,7.78,-7.16),(x,7.78,-4.15),.13,7,10)
 pipe('Copper gland elbow',(x,7.78,-4.15),(x,7.52,-3.10),.105,1,10)
 pipe('Vertical lamp service drop',(x,7.52,-3.10),(x,7.25,-3.1),.105,0,10)
 for z in [-6.2,-4.9]:box('Armored guide clamp',(x,7.78,z),(.36,.29,.19),1,.014)
box('Signal luminaire structural yoke',(14,7.54,-3),(1.35,.36,.82),0,.02)
box('Lamp bronze gasket',(14,7.38,-3),(1.22,.14,.68),1,.012)
box('Restrained pale ceramic lens',(14,7.285,-3),(1.05,.11,.51),5,.012)
for x in [13.70,14,14.30]:box('Lamp protective cage',(x,7.22,-3),(.065,.06,.58),0,.005)
for z in [-3.31,-2.69]:box('Lamp deep side shade',(14,7.36,z),(1.21,.24,.085),0,.009)
# Pre-existing R14 tiny non-solid emitter and cable exact footprint.
pipe('Thin non-solid light feed',(14,7.22,-3),(14,5.16,-3),.018,0,6)
box('Tiny decorative emitter',(14,5.10,-3),(.16,.07,.16),5,.006)
# Opposite wall has verified full height structural support x7.05,
# z[-1.2,3.6] only, avoid both openings. A continuous original duct and
# control vault architecture breaks the bare wall without collision.
for z in [-.15,2.52]:
 box('Opposite wall load-bearing conduit casing',(7.20,2.66,z),(.16,3.95,1.65),0,.018)
 box('Opposite enamel inset',(7.30,2.66,z),(.055,3.61,1.33),2,.012)
 for h in [1.17,4.15]:box('Opposite forged strap',(7.35,h,z),(.055,.18,1.51),1,.008)
 for zz in [-.62,.62]:
  for h in [1.12,4.21]:bolt('Opposite anchor',(7.30,h,z+zz),(7.39,h,z+zz),.045)
 supports.append(dict(name='opposite verified wall support',world=[7.05,2.66,z],type='old-world-solid'))
# Functional left duct faces differentiated: one air filter and a separate sealed pressure manifold.
box('Opposite filter dark recess',(7.33,2.50,-.15),(.045,1.65,1.09),7,.008)
for h in [1.88,2.19,2.50,2.81,3.12]:box('Horizontal filter vane',(7.38,h,-.15),(.035,.16,.94),0,.007)
box('Filter low inspection relief',(7.35,1.48,-.15),(.045,.37,.89),1,.009)
for zz in [2.21,2.82]:
 pipe('Opposite insulated valve feed',(7.355,1.68,zz),(7.355,2.95,zz),.041,7,8)
 pipe('Opposite valve wheel flange',(7.32,2.41,zz),(7.39,2.41,zz),.15,1,12)
 pipe('Opposite valve dark hub',(7.38,2.41,zz),(7.397,2.41,zz),.095,0,12)
box('Opposite pressure manifold transverse cast rail',(7.345,1.79,2.52),(.07,.18,1.02),3,.012)
box('Opposite pressure service warning frame',(7.33,3.55,2.52),(.075,.54,1.21),1,.012)
sign('Opposite service label',(7.38,3.55,2.52),(.02,.44,1.10),3,'left')
for h in [1.15,4.25]:
 pipe('Linked wall signal conduit',(7.29,h,-1.10),(7.29,h,3.35),.065,7,10)
 for z in [-.15,1.08,2.52]:box('Opposite signal conduit clamp',(7.26,h,z),(.18,.20,.13),1,.009)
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
 assert L.min()>0 and dot.min()>.01 and len(pos)<12000
 np.savez_compressed(out/(names[k]+'.npz'),positions=pos,normals=norm,uv=uv,materials=mats)
 nativeAnchor=(native(anchors[k])*36);lo=pos.reshape(-1,3).min(0)*36;hi=pos.reshape(-1,3).max(0)*36
 records.append(dict(group=k,id=names[k],objects=len(c.objects),triangles=len(pos),anchorNative=list(nativeAnchor),boundsNative=[lo.tolist(),hi.tolist()],minOutwardDot=float(dot.min())))
# Inspectable editable view camera, not user game screenshot.
camd=bpy.data.cameras.new('Service approach study');cam=bpy.data.objects.new('Service approach study',camd);bpy.context.collection.objects.link(cam);cam.location=native((11.5,1.78,9.4));d=native((14,4,-3.9))-cam.location;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();camd.lens=24;bpy.context.scene.camera=cam
bpy.context.scene['nativeScope']='V61 Shift exact service wall/gate, wall-backed and inaccessible overhead only; no physical new solids; slot21/19/20 only'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'shift_r22_signal_cathedral.blend'),compress=True)
proof=dict(status='Blender-authored-service-architecture',groups=records,materials=['castIron','oxidizedBrass','blueEnamel','redOxide','porcelain','lamp','signAtlas','blackRubber','dialFace'],supports=supports,sourceShaftWorld=[14,5.1,-3.0],nativeModelScope='original distinct industrial signal cathedral fixture kit; no combat or new traces',objects=sum(x['objects'] for x in records),triangles=sum(x['triangles'] for x in records))
(out/'signal-kit-blender.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
