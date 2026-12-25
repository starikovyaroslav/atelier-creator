"""Original contextual water depot facade and front entry. Blender mesh source only; no rendering.
Native coordinates in meters: x, y=-world_z, z=height. All added surface relief
is attached to the existing native solid and constrained to its player hull envelope."""
import bpy,bmesh,sys,math,json
from pathlib import Path
import numpy as np
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
materials=[]
for j,n in enumerate(['stone_westhalf.png','stone_easthalf.png','copper_patina.png','ceramic_utility_atlas.png']):
 m=bpy.data.materials.new(['Sandstone cladding A','Sandstone cladding B','Aged bronze utility','Ceramic / utility atlas'][j]);m.use_nodes=True;nodes=m.node_tree.nodes;bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.9 if j<2 else .73;bs.inputs['Metallic'].default_value=.26 if j==2 else 0;tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(out/n));tex.image.pack();tex.extension='EXTEND';tex.location=(-340,120);m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);materials.append(m)
# Store actual geometry with its native material index and authored UVs.
groups={'east':[],'entry':[]};group='east';stoneA=0;stoneB=1;copper=2;ceramic=3;green=(.02,.52,.48,.98);dark=(.53,.03,.97,.47);label=(.52,.52,.98,.98);stoneCrop=(.08,.12,.87,.88)
def assign(ob,mat,rect=None,explicit_uv=None):
 ob.data.materials.clear();ob.data.materials.append(materials[mat]);ob['native_material']=mat;ob['facade_group']=group
 mesh=ob.data;mesh.update();layer=mesh.uv_layers.new(name='Native authored UV')
 if explicit_uv is not None:
  for l in mesh.loops:layer.data[l.index].uv=explicit_uv[l.vertex_index]
 else:
  # Stable dominant-plane UV per actual face, with cropped material atlas.
  # Beveled edge UVs retain same physical stone/metal grain, no texture repeats.
  xyz=np.array([list(ob.matrix_world@v.co) for v in mesh.vertices]);lo=xyz.min(0);span=np.maximum(xyz.max(0)-lo,.00001);r=rect or (0,0,1,1)
  for f in mesh.polygons:
   norm=np.abs(np.array(ob.matrix_world.to_3x3()@f.normal));axis=int(np.argmax(norm));aa,bb=({0:(1,2),1:(0,2),2:(0,1)})[axis]
   for li in f.loop_indices:
    q=xyz[mesh.loops[li].vertex_index];u=(q[aa]-lo[aa])/span[aa];v=(q[bb]-lo[bb])/span[bb];# east facade local width z is -Y
    # From the real east exterior (looking toward -X), native camera right is +Y.
    # The reserve ledger outward +X face must map U increasing +Y; previous
    # source elevation was mirrored relative to actual engine camera.
    eastLabelOuter=group=='east' and rect==label and axis==0 and f.normal.x>.9
    if axis==0 and not eastLabelOuter:u=1-u
    layer.data[li].uv=(r[0]+u*(r[2]-r[0]),r[1]+v*(r[3]-r[1]))
 groups[group].append(ob)
 return ob

def box(name,center,dims,mat,bev=.018,rect=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);ob=bpy.context.object;ob.name=name;ob.scale=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bev>0:
  mo=ob.modifiers.new('Physical-looking chamfer','BEVEL');mo.width=min(bev,min(dims)*.30);mo.segments=1;mo.affect='EDGES';bpy.ops.object.modifier_apply(modifier=mo.name)
 return assign(ob,mat,rect)

def mesh(name,verts,faces,mat,rect=None,uv=None,bevel=.0,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 # Recompute outward normals for solids; open cladding quads retain winding.
 if len(faces)>1:
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 if bevel:
  mo=ob.modifiers.new('Weathered chamfer','BEVEL');mo.width=bevel;mo.segments=1;bpy.ops.object.modifier_apply(modifier=mo.name)
 for f in ob.data.polygons:f.use_smooth=smooth
 return assign(ob,mat,rect,uv)

def plane_east(z0,z1,h0,h1,mat):
 x=-5.972;v=[(x,-z0,h0),(x,-z1,h0),(x,-z1,h1),(x,-z0,h1)];return mesh('Unique masonry field '+str(mat),v,[(0,3,2,1)],mat,uv=[(0,0),(1,0),(1,1),(0,1)])
def east_box(name,z,h,w,H,d0,d1,mat,bev=.018,rect=None):return box(name,(-6+(d0+d1)/2,-z,h),(d1-d0,w,H),mat,bev,rect)
def front_box(name,x,h,W,H,d0,d1,mat,bev=.018,rect=None):return box(name,(x,-31-(d0+d1)/2,h),(W,d1-d0,H),mat,bev,rect)

def east_profile(name,z,hpts,d0,d1,mat,bev=.018,rect=None):
 vs=[(-6+d,-(z+u),h) for d in (d0,d1) for u,h in hpts];n=len(hpts);faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];return mesh(name,vs,faces,mat,rect,bevel=bev)

def front_profile(name,x,hpts,d0,d1,mat,bev=.018,rect=None):
 vs=[(x+u,-31-d,h) for d in (d0,d1) for u,h in hpts];n=len(hpts);faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];return mesh(name,vs,faces,mat,rect,bevel=bev)

def cylinder(name,center,axis,r1,r2,length,mat,rect=None,sides=16):
 # General low-relief elliptical cylinder, useful for ceramic pressure vessel
 # and copper gasket. Local axis is X (gauge) or Z (vertical filter).
 c=np.array(center);A=np.array(axis,dtype=float);A/=np.linalg.norm(A);u=np.array([1.,0,0]) if abs(A[0])<.9 else np.array([0.,1.,0]);u-=A*np.dot(u,A);u/=np.linalg.norm(u);v=np.cross(A,u);pts=[]
 for z in (-length/2,length/2):
  for i in range(sides):ang=2*np.pi*i/sides;pts.append(tuple(c+A*z+u*r1*np.cos(ang)+v*r2*np.sin(ang)))
 f=[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]+[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
 return mesh(name,pts,f,mat,rect,bevel=.008,smooth=True)

def pipe(name,path,r,mat=copper,sides=10):
 p=np.array(path,dtype=float);pts=[];uv=[];dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 for i,q in enumerate(p):
  tang=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]);tang/=np.linalg.norm(tang);u=np.array([1.,0,0]);u-=tang*np.dot(u,tang);u/=np.linalg.norm(u);v=np.cross(tang,u)
  for k in range(sides+1):ang=2*np.pi*k/sides;pts.append(tuple(q+u*r*np.cos(ang)+v*r*np.sin(ang)));uv.append((k/sides,dist[i]/max(dist[-1],1e-8)))
 f=[]
 for i in range(len(p)-1):
  for k in range(sides):a=i*(sides+1)+k;b=a+sides+1;f.append((a,a+1,b+1,b))
 # Rings are physically anchored into wall-facing brackets/couplers; no floating ends.
 return mesh(name,pts,f,mat,uv=uv,smooth=True)

# East native wall elevation. Full continuous cladding field, intentionally
# framed by actual low relief pilasters, horizontal plinth and cornice.
plane_east(22.08,26.50,.06,4.92,stoneA);plane_east(26.50,30.92,.06,4.92,stoneB)
for i,(za,zb) in enumerate([(22.08,25.02),(25.02,28.03),(28.03,30.92)]):
 z=(za+zb)/2;east_box('Battered stone plinth '+str(i),z,.23,zb-za-.006,.37,.025,.225,i%2,.035,stoneCrop);east_box('Bronze plinth cap '+str(i),z,.445,zb-za-.006,.065,.06,.20,copper,.012)
for j,z in enumerate((22.35,25.20,29.12,30.62)):
 w=[.31,.27,.25,.35][j];pts=[(-w,.48),(w,.48),(w*.66,1.05),(w*.50,3.72),(w*.85,4.38),(-w*.85,4.38),(-w*.50,3.72),(-w*.66,1.05)];east_profile('Tapered weathered stone rib '+str(j),z,pts,.025,.225,j%2,.027,stoneCrop);east_box('Rib copper shoe '+str(j),z,.70,w*2.08,.13,.14,.245,copper,.013);east_box('Rib copper capital '+str(j),z,4.29,w*1.95,.16,.12,.245,copper,.017)
for j,(za,zb) in enumerate([(22.08,26.5),(26.5,30.92)]):
 z=(za+zb)/2;east_box('Upper carved stone cornice '+str(j),z,4.68,zb-za-.007,.34,.03,.225,j,.028,stoneCrop);east_box('Upper bronze ribbon '+str(j),z,4.82,zb-za-.007,.08,.13,.255,copper,.012)
# Integrated mechanical service housing and pressure circuit, NOT independent
# gameplay props: physically attached to existing wall, constrained relief.
# Split into two coherent banks rather than covering stone everywhere.
east_box('Service manifold recessed-look backing',27.05,2.52,3.65,2.20,.029,.125,ceramic,.035,dark)
for z in (25.25,28.85):east_box('Service housing vertical bronze frame',z,2.52,.095,2.18,.115,.205,copper,.012)
for h in (1.45,3.58):east_box('Service housing horizontal bronze frame',27.05,h,3.64,.09,.115,.205,copper,.012)
# Three embedded ceramic filters on left: matte enamel, bronze collars,
# visibly connected by upper and lower manifold. Elliptical cross-section
# conservatively fits the wall's native expanded player hull.
for j,z in enumerate((25.80,26.35,26.90)):
 center=(-5.82,-z,2.49);cylinder('Ceramic separation vessel '+str(j),center,(0,0,1),.065,.16,1.39,ceramic,green,14)
 for h in (1.84,3.14):cylinder('Bronze filter collar',(-5.82,-z,h),(0,0,1),.077,.18,.11,copper,None,14)
 for h in (1.78,3.22):cylinder('Filter connection ferrule',(-5.82,-z,h),(0,0,1),.043,.055,.14,copper,None,10)
# Right bank: actual original water-measure ceramic face and circular meter.
east_box('Ceramic reserve ledger',28.29,2.37,1.04,1.33,.125,.195,ceramic,.018,label)
for z in (27.76,28.82):east_box('Ledger bronze frame',z,2.37,.055,1.36,.18,.23,copper,.007)
for h in (1.68,3.06):east_box('Ledger bronze frame',28.29,h,1.08,.055,.18,.23,copper,.008)
cylinder('Pressure gauge bronze bezel',(-5.82,-27.40,3.14),(1,0,0),.32,.32,.13,copper,None,20)
cylinder('Pressure gauge ceramic dial',(-5.735,-27.40,3.14),(1,0,0),.25,.25,.035,ceramic,green,20)
# Gauge markings deliberate calibrated arc, not a copied franchise icon/dial.
for j in range(7):
 ang=np.deg2rad(40+j*45);z=27.40+.185*np.sin(ang);h=3.14+.185*np.cos(ang);east_box('Meter index mark '+str(j),z,h,.031,.047,.277,.292,ceramic,.002,dark)
# Meter needle (diagonal bronze blade) and central pin.
east_profile('Pressure indicator needle',27.40,[(-.024,3.10),(.024,3.10),(.112,3.31),(.080,3.34)],.273,.293,copper,.004)
cylinder('Meter hub',(-5.708,-27.40,3.14),(1,0,0),.051,.051,.035,copper,None,12)
# Visible pipe network: one upper route, curved elbow, return. Avoid floating
# exposed ends by visually connecting wall plates/couplers and filter necks.
pipe('Bronze supply conduit',[(-5.83,-22.76,3.95),(-5.83,-24.12,3.95),(-5.83,-26.85,3.95),(-5.83,-28.6,3.95),(-5.83,-29.45,3.95),(-5.83,-29.55,3.93),(-5.83,-29.62,3.85),(-5.83,-29.65,3.74),(-5.83,-29.65,2.90)],.075)
pipe('Bronze return manifold',[(-5.83,-25.72,1.57),(-5.83,-27.15,1.57),(-5.83,-28.94,1.57),(-5.83,-29.30,1.57),(-5.83,-29.45,1.61),(-5.83,-29.56,1.72),(-5.83,-29.61,1.88),(-5.83,-29.65,2.90)],.065)
for z in (25.8,26.35,26.9):
 pipe('Filter feed branch',[(-5.82,-z,3.22),(-5.82,-z,3.66),(-5.82,-z,3.95)],.045)
 pipe('Filter return branch',[(-5.82,-z,1.57),(-5.82,-z,1.78)],.042)
for z in (23.0,24.5,26.0,27.5,29.3):
 east_box('Supply pipe wall support',z,3.95,.18,.28,.018,.11,ceramic,.015,dark);east_box('Supply pipe bronze clamp',z,3.95,.08,.25,.12,.29,copper,.008)
for h in (2.05,2.85,3.5):east_box('Return pipe wall support',29.65,h,.25,.10,.018,.285,copper,.012)
east_box('Supply termination wall plate',22.76,3.95,.22,.28,.015,.25,copper,.015);east_box('Service relief terminal',29.65,2.90,.32,.38,.014,.29,ceramic,.02,dark)
# Lower service vents on the unused forward stone bay: physically integrated,
# not scattered scenery; recessed appearance, deliberately sparse.
east_box('Lower pressure ventilation backing',23.62,1.55,1.75,.72,.027,.105,ceramic,.018,dark)
for k in range(5):east_box('Vent bronze slat '+str(k),23.62,1.32+k*.11,1.55,.055,.10,.19,copper,.008)
for z in (22.81,24.43):east_box('Vent integral frame',z,1.55,.07,.70,.08,.20,copper,.009)
# South-facing native water entrance endcaps. Keep central existing water
# sign, opening and physical roof/role/fixture unchanged. Real relief only
# attached to the two solid wall end faces and upper roof fascia.
group='entry'
for j,x in enumerate((-19.5,-6.5)):
 pts=[(-.455,.08),(.455,.08),(.43,.58),(.30,1.05),(.25,3.65),(.38,4.43),(.44,4.68),(-.44,4.68),(-.38,4.43),(-.25,3.65),(-.30,1.05),(-.43,.58)]
 front_profile('Entry tapered stone endcap '+str(j),x,pts,.024,.20,j,.024,stoneCrop);front_box('Entry bronze shoe '+str(j),x,.42,.90,.12,.13,.25,copper,.014);front_box('Entry ceramic register '+str(j),x,2.24,.47,.70,.15,.23,ceramic,.018,label if j==0 else green);front_box('Entry bronze upper capital '+str(j),x,4.51,.91,.17,.13,.26,copper,.016)
 # Slender dark bronze edging gives a deliberate protected opening silhouette.
 for dx in (-.37,.37):front_box('Entry integral edge seam',x+dx,2.52,.055,2.94,.11,.21,copper,.008)
# Roof fascia restricted to existing roof thickness, sign middle untouched.
for j,(xa,xb) in enumerate(((-19.78,-16.0),(-10.0,-6.22))):
 x=(xa+xb)/2;front_box('Fascia stone shoulder '+str(j),x,5.08,xb-xa,.23,.018,.16,j,.023,stoneCrop);front_box('Fascia bronze upper band '+str(j),x,5.18,xb-xa,.075,.09,.22,copper,.009)
 for k in range(3):
  xx=xa+(k+1)*(xb-xa)/4;front_box('Fascia ceramic inset '+str(j)+'-'+str(k),xx,5.04,.22,.14,.145,.215,ceramic,.008,green)
# Real corner continuity: bronze utility trunk wraps east endcap at the top,
# stays within the roof/wall collision envelope, not in doorway.
front_box('East endcap water conduit terminal',-6.49,3.75,.28,.32,.155,.27,copper,.018)
front_box('East endcap inspection strip',-6.49,3.20,.19,.52,.12,.23,ceramic,.015,dark)

# Source meshes stay actual editable Blender geometry. Export exact evaluated
# triangle loop positions/normals/material/UVs for existing native Studio writer.
for key,obs in groups.items():
 positions=[];normals=[];uvs=[];mats=[];objectRecords=[]
 for ob in obs:
  me=ob.data;me.calc_loop_triangles();mat=int(ob['native_material']);layer=me.uv_layers[-1];begin=len(positions);world=ob.matrix_world;normalMatrix=world.to_3x3().inverted_safe().transposed();
  for t in me.loop_triangles:
   pos=[];nn=[];uu=[]
   for vi,li in zip(t.vertices,t.loops):
    p=world@me.vertices[vi].co;n=normalMatrix@me.corner_normals[li].vector;n.normalize();pos.append(tuple(p));nn.append(tuple(n));uu.append(tuple(layer.data[li].uv))
   if np.linalg.norm(np.cross(np.array(pos[1])-pos[0],np.array(pos[2])-pos[0]))<1e-10:continue
   positions.append(pos);normals.append(nn);uvs.append(uu);mats.append(mat)
  objectRecords.append(dict(name=ob.name,material=mat,triangles=len(positions)-begin))
 np.savez_compressed(out/(key+'_facade.npz'),positions=np.array(positions,dtype='float64'),normals=np.array(normals,dtype='float64'),uv=np.array(uvs,dtype='float64'),materials=np.array(mats,dtype='int32'))
 (out/(key+'_objects.json')).write_text(json.dumps(objectRecords,indent=2));print(key,'objects',len(obs),'triangles',len(positions))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'arrakis_r9_water_depot.blend'))
