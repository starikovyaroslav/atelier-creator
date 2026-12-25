"""Original R11 coherent condenser / wind-harvesting compound.
All authored 3D meshes are actual Blender objects, with packed PBR materials,
native UVs, editable source .blend and evaluated native triangle exports.
Native coordinates in meters: x, y=-world_z, z=height."""
import bpy,bmesh,sys,math,json
from pathlib import Path
import numpy as np
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
materials=[]
for i,name in enumerate(['stone_field','stone_tower','copper','utility']):
 m=bpy.data.materials.new(name.replace('_',' ').title());m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.30 if i==2 else .0
 color=nt.nodes.new('ShaderNodeTexImage');color.image=bpy.data.images.load(str(out/(name+'.png')));color.image.pack();color.extension='EXTEND';color.location=(-600,240);nt.links.new(color.outputs['Color'],bs.inputs['Base Color'])
 norm=nt.nodes.new('ShaderNodeTexImage');norm.image=bpy.data.images.load(str(out/(name+'_normal.png')));norm.image.colorspace_settings.name='Non-Color';norm.image.pack();norm.extension='EXTEND';norm.location=(-600,-90)
 normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.38;normal.location=(-300,-80);nt.links.new(norm.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],bs.inputs['Normal'])
 rough=nt.nodes.new('ShaderNodeTexImage');rough.image=bpy.data.images.load(str(out/(name+'_rough.png')));rough.image.colorspace_settings.name='Non-Color';rough.image.pack();rough.extension='EXTEND';rough.location=(-600,-420);nt.links.new(rough.outputs['Color'],bs.inputs['Roughness']);materials.append(m)
groups={k:[] for k in ['roof_main','roof_secondary','wall_west','wall_east_entry']};collections={}
for name in groups:
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);collections[name]=c
group='roof_main';clips=[];stone=0;pale=1;metal=2;util=3
green=(.025,.53,.475,.975);dark=(.525,.53,.975,.975);cream=(.025,.025,.475,.475);label=(.525,.025,.975,.475)
def assign(ob,mat,rect=None,explicit_uv=None,clip=False):
 ob.data.materials.clear();ob.data.materials.append(materials[mat]);ob['native_material']=mat;ob['compound_group']=group;ob['native_roof_clip_core']=bool(clip)
 for c in list(ob.users_collection):c.objects.unlink(ob)
 collections[group].objects.link(ob)
 me=ob.data;me.update();layer=me.uv_layers.new(name='Native authored UV')
 if explicit_uv is not None:
  for loop in me.loops:layer.data[loop.index].uv=explicit_uv[loop.vertex_index]
 else:
  xyz=np.array([list(ob.matrix_world@v.co) for v in me.vertices]);lo=xyz.min(0);span=np.maximum(xyz.max(0)-lo,.00001);r=rect or (0,0,1,1)
  for f in me.polygons:
   norm=np.array(ob.matrix_world.to_3x3()@f.normal);axis=int(np.argmax(np.abs(norm)));aa,bb=({0:(1,2),1:(0,2),2:(0,1)})[axis]
   for li in f.loop_indices:
    q=xyz[me.loops[li].vertex_index];u=(q[aa]-lo[aa])/span[aa];v=(q[bb]-lo[bb])/span[bb]
    # Native camera right +X on the south face; +Y on the east face.
    if (axis==0 and norm[0]<0) or (axis==1 and norm[1]>0):u=1-u
    layer.data[li].uv=(r[0]+u*(r[2]-r[0]),r[1]+v*(r[3]-r[1]))
 groups[group].append(ob)
 if clip:
  pts=np.array([list(ob.matrix_world@v.co) for v in me.vertices]);clips.append(dict(name=ob.name,group=group,vertices=pts.tolist()))
 return ob
def mesh(name,verts,faces,mat,rect=None,uv=None,bev=0,smooth=False,clip=False):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 if len(faces)>1:
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 if bev:
  mod=ob.modifiers.new('Stone or metal corner radius','BEVEL');mod.width=bev;mod.segments=1;mod.affect='EDGES';bpy.ops.object.modifier_apply(modifier=mod.name)
 for f in ob.data.polygons:f.use_smooth=smooth
 return assign(ob,mat,rect,uv,clip)
def box(name,center,dims,mat,bev=.016,rect=None,rot=0,clip=False):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);ob=bpy.context.object;ob.name=name;ob.scale=dims;ob.rotation_euler[0]=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bev>0:
  mo=ob.modifiers.new('Chamfer','BEVEL');mo.width=min(bev,min(dims)*.30);mo.segments=1;mo.affect='EDGES';bpy.ops.object.modifier_apply(modifier=mo.name)
 return assign(ob,mat,rect,None,clip)
def ring(cx,cy,z,hx,hy,c,slope=0):
 pts=[(-hx+c,-hy),(hx-c,-hy),(hx,-hy+c),(hx,hy-c),(hx-c,hy),(-hx+c,hy),(-hx,hy-c),(-hx,-hy+c)]
 return [(cx+x,cy+y,z+slope*y) for x,y in pts]
def loft(name,rings,mat,rect=None,clip=False):
 vs=[p for r in rings for p in r];n=len(rings[0]);f=[tuple(range(n-1,-1,-1)),tuple(range((len(rings)-1)*n,len(vs)))]
 for j in range(len(rings)-1):
  f.extend([(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)])
 return mesh(name,vs,f,mat,rect,clip=clip)
def cylinder(name,center,axis,r1,r2,length,mat,rect=None,sides=16,clip=False):
 c=np.array(center);A=np.array(axis,dtype=float);A/=np.linalg.norm(A);u=np.array([1.,0,0]) if abs(A[0])<.9 else np.array([0.,1.,0]);u-=A*np.dot(u,A);u/=np.linalg.norm(u);v=np.cross(A,u);pts=[]
 for z in (-length/2,length/2):
  for i in range(sides):
   ang=2*np.pi*i/sides;pts.append(tuple(c+A*z+u*r1*np.cos(ang)+v*r2*np.sin(ang)))
 f=[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 return mesh(name,pts,f,mat,rect,bev=.007,smooth=True,clip=clip)
def pipe(name,path,r,mat=metal,sides=10,clip_segments=False):
 p=np.array(path,dtype=float);pts=[];uv=[];dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 for i,q in enumerate(p):
  tang=p[min(i+1,len(p)-1)]-p[max(i-1,0)];tang/=np.linalg.norm(tang);u=np.array([0.,0,1.]) if abs(tang[2])<.85 else np.array([1.,0,0]);u-=tang*np.dot(u,tang);u/=np.linalg.norm(u);v=np.cross(tang,u)
  for k in range(sides+1):
   ang=2*np.pi*k/sides;pts.append(tuple(q+u*r*np.cos(ang)+v*r*np.sin(ang)));uv.append((k/sides,dist[i]/max(dist[-1],1e-8)))
 f=[]
 for i in range(len(p)-1):
  for k in range(sides):a=i*(sides+1)+k;b=a+sides+1;f.append((a,a+1,b+1,b))
 ob=mesh(name,pts,f,mat,uv=uv,smooth=True)
 if clip_segments:
  for i in range(len(p)-1):clips.append(dict(name=name+' segment '+str(i),group=group,vertices=pts[i*(sides+1):(i+2)*(sides+1)]))
 return ob
# ===================== Roof: one memorable asymmetrical windcatcher =====================
cx,cy=23.18,15.92
loft('Windcatcher octagonal foot anchored to solid copper roof',[ring(cx,cy,4.87,1.44,1.22,.31),ring(cx,cy,5.08,1.44,1.22,.31),ring(cx,cy,5.25,1.16,.98,.25)],stone,clip=True)
loft('Tapered mineral support shaft',[ring(cx,cy,5.16,1.15,.97,.25),ring(cx+.07,cy+.05,6.36,.98,.87,.23),ring(cx+.11,cy+.08,6.57,1.19,1.05,.29)],pale,clip=True)
loft('Aged copper transition collar',[ring(cx+.1,cy+.08,6.39,1.23,1.09,.29),ring(cx+.1,cy+.08,6.56,1.24,1.10,.29)],metal)
# Upper distinctive cowl: wide angled ram intake, forward-facing dark
# baffle interior and nonrectangular swept crown. Solid core behind louvers.
loft('Windcatcher ram intake outer shell',[ring(cx+.1,cy+.06,6.52,1.18,1.06,.22),ring(cx+.03,cy-.02,7.17,1.36,1.13,.23),ring(cx-.06,cy-.11,8.35,1.38,1.16,.20),ring(cx-.22,cy+.06,8.77,1.18,.99,.23,.22)],pale,clip=True)
loft('Swept dark bronze crown',[ring(cx-.06,cy-.11,8.28,1.44,1.23,.20),ring(cx-.22,cy+.05,8.77,1.25,1.07,.23,.22),ring(cx-.36,cy+.17,8.98,1.04,.91,.26,.25)],metal,clip=True)
# Real sculpted front baffle panels. South face y approximately14.65. Frame
# lies against core; no arbitrary floating decorative panels.
box('Deep graphite intake recess appearance',(cx-.05,14.70,7.72),(2.08,.14,1.28),util,.025,dark)
for x in (cx-1.10,cx+1.00):
 box('South intake flared aged bronze frame',(x,14.63,7.73),(.12,.22,1.48),metal,.024)
for z in (7.00,8.45):box('South intake upper and lower collar',(cx-.05,14.62,z),(2.24,.23,.14),metal,.022)
for k in range(7):
 z=7.15+k*.178;box('Angled mechanical intake vane '+str(k),(cx-.05,14.58,z),(2.00,.24,.093),metal,.015,rot=math.radians(-18))
# West face service grilles and high ceramic pressure strips.
box('West intake graphite field',(21.79,15.91,7.70),(.13,1.45,1.14),util,.018,dark)
for k in range(5):box('West intake diagonal slat '+str(k),(21.72,15.91,7.25+k*.205),(.18,1.31,.088),metal,.012,rot=math.radians(14))
for y in (15.22,16.60):box('West grille frame',(21.74,y,7.70),(.18,.085,1.23),metal,.012)
# Vertical ceramic condensation tubes at trunk, in warm/cool contrast
# with mineral walls, physically joined by copper transfer collars.
for j,y in enumerate((15.45,16.05,16.65)):
 cylinder('Main shaft external ceramic cooling channel '+str(j),(22.24,y,5.78),(0,0,1),.115,.115,.96,util,green,12)
 for z in (5.30,6.26):cylinder('Bronze channel termination',(22.24,y,z),(0,0,1),.14,.14,.12,metal,None,12)
pipe('Main shaft copper transfer trunk',[(22.24,15.45,5.29),(22.24,16.7,5.29),(22.15,16.84,5.34),(22.15,16.84,5.57)],.085)
for z in (5.47,6.19):
 box('Integrated brace to main shaft',(22.22,16.07,z),(.22,1.55,.10),metal,.012)
# Narrow antenna/vent protrusion on crown, silhouette variation, not walkable.
cylinder('Upper short exhaust neck',(23.04,16.49,8.91),(0,0,1),.21,.21,.53,metal,None,12)
loft('Swept exhaust hood',[ring(23.04,16.49,9.12,.33,.31,.08),ring(22.94,16.6,9.39,.24,.22,.07,.17)],metal)
# ===================== Roof secondary: horizontal condensation bank =====================
group='roof_secondary';sx,sy=19.17,15.82
loft('Broad compression assembly foot',[ring(sx,sy,4.87,2.38,1.32,.37),ring(sx,sy,5.02,2.38,1.32,.37),ring(sx,sy,5.23,2.12,1.16,.30)],stone,clip=True)
# Horizontal tapered pressure vessel with paired end caps, not another tower.
cylinder('Horizontal collector pressure vessel',(sx,sy,6.04),(1,0,0),.88,.84,3.55,pale,None,20,True)
for x in (sx-1.68,sx+1.68):
 cylinder('Rounded collector endcap',(x,sy,6.04),(1,0,0),.91,.87,.24,metal,None,20)
for x in (sx-1.42,sx-.47,sx+.48,sx+1.42):
 cylinder('Collector bronze circular retaining band',(x,sy,6.04),(1,0,0),.93,.89,.12,metal,None,20)
for x in (sx-1.16,sx+.28,sx+1.24):
 box('Cast collector support saddle',(x,sy,5.30),(.40,1.54,.34),stone,.08)
# Distinct south heat exchanger: oblique fin bank leaned on pressure tank.
box('Collector dark exchange core',(sx,14.91,6.05),(3.22,.21,1.26),util,.04,dark,clip=True)
for k in range(8):
 x=sx-1.42+k*.405;box('Exchanger ceramic vertical fin '+str(k),(x,14.73,6.01),(.12,.28,1.16),util,.025,cream,rot=math.radians(-12))
for z in (5.38,6.69):box('Exchange bank bronze framing',(sx,14.75,z),(3.38,.22,.12),metal,.022)
# Short off-center valve/filter chimney contrasts main tall windcatcher.
loft('West pressure relief base',[ring(17.37,16.5,5.03,.54,.56,.14),ring(17.45,16.5,6.12,.47,.45,.12)],pale,clip=True)
cylinder('Relief ceramic vent neck',(17.45,16.5,6.44),(0,0,1),.34,.34,.72,util,green,16,True)
loft('Raised relief cowl',[ring(17.45,16.5,6.75,.48,.45,.12),ring(17.34,16.58,7.05,.34,.32,.09,.19)],metal)
# Roof manifold physically links both models across the copper roof.
pipe('Continuous paired water transfer conduit',[(20.80,16.17,5.85),(21.10,16.17,5.85),(21.32,16.20,5.90),(21.50,16.37,5.91),(21.73,16.68,5.69),(22.15,16.84,5.57)],.13,clip_segments=True)
pipe('Parallel return line',[(20.73,15.47,5.52),(21.24,15.48,5.52),(21.67,15.53,5.52),(22.24,15.45,5.29)],.082)
for x in (20.88,21.42,21.78):box('Grounded bronze manifold saddle',(x,16.34,5.11),(.20,.42,.42),metal,.014)
# ===================== Existing walls: coherent fitted relief =====================
def west_box(name,y,z,W,H,depth,mat,rect=None,bev=.015):
 return box(name,(15-depth/2-.015,y,z),(depth,W,H),mat,bev,rect)
def east_box(name,y,z,W,H,depth,mat,rect=None,bev=.015):
 return box(name,(26+depth/2+.015,y,z),(depth,W,H),mat,bev,rect)
def front_box(name,x,z,W,H,depth,mat,rect=None,bev=.015):
 return box(name,(x,11-depth/2-.015,z),(W,depth,H),mat,bev,rect)
def plane_side(name,x,y0,y1,z0,z1,mat,west):
 vs=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)];faces=[(0,3,2,1)] if west else [(0,1,2,3)];uv=[(1,0),(0,0),(0,1),(1,1)] if west else [(0,0),(1,0),(1,1),(0,1)];return mesh(name,vs,faces,mat,uv=uv)
group='wall_west'
plane_side('West unique sandstone cladding field',14.97,11.06,17.94,.07,4.76,stone,True)
for y in (11.35,14.04,17.64):
 # tapered relief ribs join pedestal/cornice, not freestanding columns
 pts=[(14.98,y-.28,.12),(14.98,y+.28,.12),(14.98,y+.18,1.08),(14.98,y+.14,4.28),(14.98,y+.25,4.69),(14.98,y-.25,4.69),(14.98,y-.14,4.28),(14.98,y-.18,1.08)]
 vs=[(x-d,yy,z) for d in (.0,.19) for x,yy,z in pts];n=len(pts);faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];mesh('West tapered masonry rib',vs,faces,pale,bev=.022)
 west_box('Bronze rib shoe',y,.43,.58,.13,.23,metal)
 west_box('Bronze rib capital',y,4.48,.57,.17,.23,metal)
west_box('West continuous stone base',14.5,.20,6.86,.34,.19,stone)
west_box('West upper ocher cornice',14.5,4.65,6.86,.23,.21,pale)
west_box('West roof copper line',14.5,4.81,6.86,.068,.23,metal)
# Low-relief connected pressure control panel, pinned to outer existing wall.
west_box('West dark service vent body',15.84,2.42,2.76,1.68,.11,util,dark,.022)
for y in (14.53,17.16):west_box('West vent frame',y,2.42,.09,1.68,.22,metal)
for z in (1.63,3.21):west_box('West vent frame',15.84,z,2.72,.09,.22,metal)
for i in range(6):west_box('West low profile vent louver '+str(i),15.84,1.76+i*.257,2.50,.085,.23,metal,dark,.009)
west_box('West original collector service label',12.46,2.46,1.12,1.28,.13,util,label,.025)
for y in (11.90,13.02):west_box('Label bronze edging',y,2.46,.06,1.29,.21,metal)
for z in (1.83,3.09):west_box('Label bronze edging',12.46,z,1.13,.06,.21,metal)
pipe('West outer supply pipe',[ (14.84,11.38,3.78),(14.84,13.2,3.78),(14.84,15.85,3.78),(14.84,17.25,3.78),(14.84,17.43,3.68),(14.84,17.43,2.80)],.065)
for y in (11.38,13.3,15.85,17.43):west_box('West pipe anchor',y,3.78,.14,.20,.25,metal)
# Complete far east wall and front entry, preserve central original sign and opening.
group='wall_east_entry'
plane_side('East unique lighter mineral cladding',26.03,11.06,17.94,.07,4.76,pale,False)
east_box('East anchored base line',14.5,.22,6.86,.37,.19,stone)
east_box('East attached cornice',14.5,4.66,6.86,.25,.21,pale)
east_box('East bronze roof ribbon',14.5,4.82,6.86,.068,.22,metal)
for y in (11.35,14.1,17.64):
 east_box('East masonry structural relief',y,2.39,.35,4.34,.19,stone,None,.025)
 east_box('East bronze rib shoe',y,.44,.49,.13,.23,metal)
 east_box('East bronze rib capital',y,4.48,.49,.17,.23,metal)
east_box('East utility service casing',15.62,2.53,2.53,1.42,.13,util,green,.026)
for y in (14.47,16.77):east_box('East casing bronze frame',y,2.53,.08,1.42,.23,metal)
for z in (1.87,3.19):east_box('East casing bronze frame',15.62,z,2.37,.08,.23,metal)
for k in range(4):east_box('East ceramic case vertical band',14.83+k*.52,2.53,.09,1.20,.20,util,cream,.008)
# Front endcaps existing width1m. Relief projects only .23m beyond
# actual wall at y=11, and central original AR_SIGN_STATION untouched.
for x in (15.5,25.5):
 pts=[(-.45,.09),(.45,.09),(.39,.75),(.28,1.12),(.23,4.12),(.43,4.70),(-.43,4.70),(-.23,4.12),(-.28,1.12),(-.39,.75)]
 vs=[(x+u,11-d,z) for d in (.025,.20) for u,z in pts];n=len(pts);faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];mesh('Front tapered entry column',vs,faces,stone,bev=.018)
 front_box('Front entry bronze base',x,.44,.90,.13,.23,metal)
 front_box('Front entry bronze crown',x,4.48,.90,.17,.23,metal)
 front_box('Front entry ceramic inset',x,2.38,.48,.90,.19,util,green)
 for dx in (-.31,.31):front_box('Front column copper seam',x+dx,2.43,.045,2.98,.21,metal,None,.007)
for a,b in [(15.04,17.30),(23.70,25.96)]:
 x=(a+b)/2;front_box('Front fascia sandstone shoulder',x,4.64,b-a,.24,.17,pale)
 front_box('Front fascia bronze trim',x,4.82,b-a,.068,.21,metal)
# Export exact evaluated Blender triangle loop vertex positions / normals / UV.
for key,obs in groups.items():
 positions=[];normals=[];uvs=[];mats=[];objectRecords=[]
 for ob in obs:
  me=ob.data;me.calc_loop_triangles();mat=int(ob['native_material']);layer=me.uv_layers[-1];begin=len(positions);world=ob.matrix_world;normalMatrix=world.to_3x3().inverted_safe().transposed()
  for t in me.loop_triangles:
   pos=[];nn=[];uu=[]
   for vi,li in zip(t.vertices,t.loops):
    p=world@me.vertices[vi].co;n=normalMatrix@me.corner_normals[li].vector;n.normalize();pos.append(tuple(p));nn.append(tuple(n));uu.append(tuple(layer.data[li].uv))
   if np.linalg.norm(np.cross(np.array(pos[1])-pos[0],np.array(pos[2])-pos[0]))<1e-10:continue
   positions.append(pos);normals.append(nn);uvs.append(uu);mats.append(mat)
  objectRecords.append(dict(name=ob.name,material=mat,triangles=len(positions)-begin,clipCore=bool(ob['native_roof_clip_core'])))
 np.savez_compressed(out/(key+'.npz'),positions=np.array(positions,dtype='float64'),normals=np.array(normals,dtype='float64'),uv=np.array(uvs,dtype='float64'),materials=np.array(mats,dtype='int32'))
 (out/(key+'_objects.json')).write_text(json.dumps(objectRecords,indent=2));print(key,'objects',len(obs),'triangles',len(positions))
(out/'roof_clip_blender_vertices.json').write_text(json.dumps(clips,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'arrakis_r11_condensation_compound.blend'))
