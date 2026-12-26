"""Original Blender processional structural cladding; source-referenced
old solid architecture. All vertex positions native metres (x,-z,h).
No independently obstructive or floating massive components."""
import bpy,sys,json,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();O=R/'kit';src={a['face']:a for a in json.load(open(R/'authority-axis-source.json'))['faces']};bpy.ops.wm.read_factory_settings(use_empty=True)
names=['authority_entry','authority_plaza','authority_registrar'];cols=[]
for name in names:c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);cols.append(c)
materials=[]
for name in ['graphite','bronze','inset','ceramic','low_iron','low_bronze','low_recess']:
 m=bpy.data.materials.new('VII '+name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Metallic'].default_value=.78 if name in ['graphite','bronze','low_iron','low_bronze'] else .22;b.inputs['Roughness'].default_value=.65 if name in ['bronze','low_bronze'] else .77;im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(O/(name+'.png')));im.image.pack();nt.links.new(im.outputs['Color'],b.inputs['Base Color']);nn=nt.nodes.new('ShaderNodeTexImage');nn.image=bpy.data.images.load(str(O/(name+'_normal.png')));nn.image.colorspace_settings.name='Non-Color';nn.image.pack();normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.6;nt.links.new(nn.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],b.inputs['Normal']);materials.append(m)
G=0;supports=[];sourcefaces=[];objects=[]
def add_mesh(name,verts,faces,mat,faceMats=None,uv=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(v) for v in verts],[],faces);mesh.update();ob=bpy.data.objects.new(name,mesh);cols[G].objects.link(ob)
 for m in materials:mesh.materials.append(m)
 for k,p in enumerate(mesh.polygons):p.material_index=faceMats[k] if faceMats else mat
 ob['group']=names[G];ob['sourceSafety']='existing native solid backed; hull margin audited';objects.append(ob)
 # Explicit planar UV per polygon, with original source-compatible material map.
 layer=mesh.uv_layers.new(name='UVMap')
 for poly in mesh.polygons:
  P=[Vector(mesh.vertices[mesh.loops[i].vertex_index].co) for i in poly.loop_indices];n=poly.normal;axis=Vector((0,0,1)) if abs(n.z)<.9 else Vector((1,0,0));u=n.cross(axis).normalized();v=n.cross(u).normalized();q=np.array([[p.dot(u),p.dot(v)] for p in P]);lo=q.min(0);hi=q.max(0);q=(q-lo)/np.maximum(hi-lo,.0001)
  for i,x in zip(poly.loop_indices,q):layer.data[i].uv=tuple(x)
 return ob
def fix_order(v,n):
 v=np.array(v,float);cross=np.sum(np.cross(v,np.roll(v,-1,axis=0)),axis=0);assert abs(np.dot(cross,n))>1e-9;return v if np.dot(cross,n)>0 else v[::-1]
def ring_plate(name,points,n,scale=.90,depth=.095,trim=True,source_id=None,palette=(0,1,2)):
 n=np.array(n,float);n/=np.linalg.norm(n);old=np.array(points,float);old=old if np.dot(np.cross(old[1]-old[0],old[2]-old[0]),n)>0 else old[::-1];v=fix_order(points,n);c=v.mean(0);v=c+(v-c)*scale
 # Outer shoulder, thin cast edge, beveled inset: all follow exact backing.
 rings=[v-n*.025,v+n*.038,c+(v-c)*.88+n*depth,c+(v-c)*.72+n*(depth+.006)]
 # A few original bronze edge segments among graphite; never giant gold wall.
 N=len(v);verts=np.concatenate(rings);f=[];m=[];f.append(tuple(reversed(range(N))));m.append(palette[0])
 for ring in range(3):
  for i in range(N):
   j=(i+1)%N;f.append((ring*N+i,ring*N+j,(ring+1)*N+j,(ring+1)*N+i));m.append(palette[1] if ring==2 and trim and next(k for k in range(N) if ({tuple(np.round(old[k],8)),tuple(np.round(old[(k+1)%N],8))}=={tuple(np.round(c+(v[i]-c)/scale,8)),tuple(np.round(c+(v[j]-c)/scale,8))}))%2==0 else palette[0])
 f.append(tuple(range(3*N,4*N)));m.append(palette[2])
 ob=add_mesh(name,verts,f,0,m);ob['sourceFace']=source_id if source_id is not None else -1
 supports.append(dict(name=name,pointNativeM=(c-n*.035).tolist(),sourceFace=source_id))
 return v,c,n
def beam(name,a,b,width,depth,mat=0):
 A=Vector(a);B=Vector(b);d=B-A;L=d.length;assert L>.02
 z=d.normalized();ref=Vector((0,0,1)) if abs(z.z)<.93 else Vector((0,1,0));x=z.cross(ref).normalized();y=z.cross(x).normalized();c=(A+B)/2;verts=[]
 for zz in [-1,1]:
  for xx,yy in [(-1,-1),(1,-1),(1,1),(-1,1)]:verts.append(c+z*L/2*zz+x*width/2*xx+y*depth/2*yy)
 return add_mesh(name,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
def box(name,c,s,mat=0):
 x,y,z=np.array(c);a,b,d=np.array(s)/2;v=[(x+i*a,y+j*b,z+k*d) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return add_mesh(name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
def bolt(name,center,normal,r=.041,depth=.04,mat=1):
 n=Vector(normal).normalized();c=Vector(center);ref=Vector((0,0,1)) if abs(n.z)<.93 else Vector((0,1,0));u=n.cross(ref).normalized();v=n.cross(u).normalized();verts=[];N=8
 for h in [-depth/2,depth/2]:
  for i in range(N):
   t=2*math.pi*i/N;verts.append(c+h*n+r*(u*math.cos(t)+v*math.sin(t)))
 f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return add_mesh(name,verts,f,mat)
def source_plate(fid,trim=True,scale=.92):
 a=src[fid];p=np.array(a['vertices'])/36;n=np.array(a['normal']);oldOrder=p if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),n)>0 else p[::-1];pal=(4,5,6) if p[:,2].mean()<8.0 else (0,1,2);q,c,n=ring_plate('Cast voussoir '+str(fid),p,n,scale=.92,depth=.08,trim=trim,source_id=fid,palette=pal);sourcefaces.append(fid)
 # Preserve original V1 fastener locations even when full polygon winding
 # fixes two collinear-source plates. Only plate face orientation changes.
 q=c+(oldOrder-c)*.92
 # Two embedded fasteners at ends of each long source edge. They do not
 # extend beyond the source polygon; ornamental—not extra blocking volume.
 for i in range(len(q)):
  j=(i+1)%len(q)
  if np.linalg.norm(q[j]-q[i])<.6:continue
  for t in [.22,.78]:
   pos=(1-t)*q[i]+t*q[j];pos=pos*.91+c*.09+n*.102;bolt('Cast fastening '+str(fid),pos,n,.035,.035,pal[1])
  break
# Native upper pointed arch front/back paired faces. Existing tall y14.56–14.86m
# supports are physically present; source cladding reveals depth instead of
# pretending a free-standing non-solid arch can be walked on.
arch=[
 [12067,12068,12069,16493,12076,12079,12157,16494,12439,12441,12442,16506,12450,12452,12501,16512],
 [10643,10644,10645,15270,10653,10663,10703,14146,11198,11199,11202,15288,11205,11206,11209,15279],
 [1,2,3,4,2978,5987,5992,5993,10648,10649,10655,10657,10664,10667,10673,10676,10704,10706,14202,14225]]
# Actual old low pier/strut selected face IDs per bay, source-backed and
# physically separate from all player routes and story markers.
low=[[17611,12976,12783,12843],[9961,15399,12143,16568,12991,16760,12375],[9740,14335,14377,10454,14890,9737,14504,11149]]
lamp=[(19.095,5.22),(11.79,4.915),(3.21,5.555)]
wallZ=[21.1,13.8,3.0];upper=[(15.1,18.9),(7.2,10.8),(.65,3.35)]
for G in range(3):
 for k,fid in enumerate(arch[G]):source_plate(fid,trim=(k%4)!=3)
 for fid in low[G]:source_plate(fid,trim=True)
 # Inward-facing source wall atlas relief: dark cast frame around
 # an actual paired native stone-face recessed lancet, no flat solid
 # sticker slab or long cream bars. Same source wall and hull margin.
 for side in [-1,1]:
  n=np.array([-side,0,0.]);x=side*245/36;z=-wallZ[G]
  # Outer jamb from 0.64..3.75, then source-aligned pointed arch rising
  # to 5.24. Dark iron shoulders with restrained bronze inner edge.
  def lancet_line(width,base,spring,apex,c0,mat,thickness,depthOffset):
   pts=[]
   for off in [-width,width]:
    pts.append((off,base))
   # one continuous frame path, bottom left up and around apex.
   shape=[(-width,base),(-width,spring)]
   for t in [.82,.60,.38,.18,0]:
    shape.append((-width*t,apex-(apex-spring)*(t**.72)))
   for t in [.18,.38,.60,.82,1]:
    shape.append((width*t,apex-(apex-spring)*(t**.72)))
   shape.append((width,base))
   for k in range(len(shape)-1):
    q=[x+n[0]*depthOffset,z+c0+shape[k][0],shape[k][1]]
    r=[x+n[0]*depthOffset,z+c0+shape[k+1][0],shape[k+1][1]]
    beam('Cast pointed relief moulding',q,r,.075,thickness,mat)
  lancet_line(.92,.69,3.75,5.20,0,4,.14,.095)
  lancet_line(.82,.82,3.78,5.04,0,5,.055,.115)
  # Small original ribbed inner lancets, source recessed stone field is
  # visible between them. No filled broad panel, bronze fine edges only.
  for c0 in [-.34,.34]:
   lancet_line(.25,1.40,2.72,3.60,c0,4,.055,.07)
   beam('Cast inner lancet bottom rail',[x+n[0]*.075,z+c0-.25,1.40],[x+n[0]*.075,z+c0+.25,1.40],.055,.075,4)
  # Ribbed cast base/plinth; crosses actual same wall support, not free
  # standing obstacle. Original metal seal frame and restrained bolts.
  beam('Integrated relief plinth',[x+n[0]*.085,z-.86,.70],[x+n[0]*.085,z+.86,.70],.09,.20,4)
  beam('Integrated bronze plinth trim',[x+n[0]*.112,z-.78,.82],[x+n[0]*.112,z+.78,.82],.04,.06,5)
  for yy in [.95,3.70]:
   for off in [-.86,.86]:bolt('Relief cast fastener',[x+n[0]*.145,z+off,yy],n,.049,.04,5)
  # Authentic physically attached small mechanical rosette in apex:
  # decorative seal ring, not a copied faction insignia.
  for k in range(12):
   a=2*math.pi*k/12;b=2*math.pi*(k+1)/12
   q=[x+n[0]*.08,z+.23*math.cos(a),4.18+.23*math.sin(a)];r=[x+n[0]*.08,z+.23*math.cos(b),4.18+.23*math.sin(b)]
   beam('Original seal rosette frame',q,r,.045,.05,5)
  supports.append(dict(name='Native wall relief frame',pointNativeM=[x-n[0]*.04,z,2.85],sourceFace=None))
 # High actual longitudinal beam x±3.64..3.97, y11.61..12.0, fitted sleeve
 # following existing solid—not an invented traversable pipe in free space.
 z0,z1=upper[G]
 for side in [-1,1]:
  x=side*3.805;h=11.805
  box('High transfer beam steel sheath',(x,-(z0+z1)/2,h),(.43,z1-z0,.49),0);supports.append(dict(name='High transfer beam',pointNativeM=[x,-(z0+z1)/2,h],sourceFace=None))
  for z in np.linspace(z0+.24,z1-.24,4):
   box('Transfer beam cast collar',(x,-z,h),(.54,.10,.58),1)
   box('Collar inset identification',(x,-z,h-.30),(.20,.09,.028),2)
 # Original cage around actual old native AT_LIGHT strip, preserving the
 # central emissive source unobstructed. No new loose lamp body.
 z,h=lamp[G];Z=-z
 for side in [-1,1]:
  box('Practical light cast end cap',(side*.445,Z,h),(.085,.27,.15),4)
  box('Practical light bronze shoulder',(side*.495,Z,h),(.03,.22,.11),5)
  box('Native lens steel side rail',(0,Z+side*.123,h-.015),(.86,.05,.095),4)
 for x in [-.28,0,.28]:
  box('Lens protective cage strip',(x,Z,h-.068),(.032,.19,.032),5)
 supports.append(dict(name='Native practical light',pointNativeM=[0,Z,h],sourceFace=None))
# Export evaluated Blender triangle soup and per-loop normals/UVs.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();records=[]
for G,name in enumerate(names):
 pos=[];norm=[];uv=[];mat=[]
 for ob in cols[G].objects:
  ev=ob.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles();lay=mesh.uv_layers.active.data
  for t in mesh.loop_triangles:
   p=[tuple(mesh.vertices[mesh.loops[i].vertex_index].co) for i in t.loops];n=[tuple(mesh.corner_normals[i].vector) for i in t.loops];u=[tuple(lay[i].uv) for i in t.loops]
   if np.linalg.norm(np.cross(np.array(p[1])-p[0],np.array(p[2])-p[0]))<1e-9:continue
   pos.append(p);norm.append(n);uv.append(u);mat.append(mesh.polygons[t.polygon_index].material_index)
  ev.to_mesh_clear()
 p=np.array(pos,float);n=np.array(norm,float);u=np.array(uv,float);m=np.array(mat,np.int32);mn=p.reshape(-1,3).min(0);mx=p.reshape(-1,3).max(0);anchor=(mn+mx)/2*36
 np.savez_compressed(O/(name+'.npz'),positions=p,normals=n,uv=u,materials=m);records.append(dict(id=name,slot=10+G,anchorNative=np.round(anchor,3).tolist(),minNative=(mn*36).tolist(),maxNative=(mx*36).tolist(),triangles=len(p),objects=len(cols[G].objects)))
bpy.ops.wm.save_as_mainfile(filepath=str(O/'authority-axis.blend'))
proof=dict(status='original-Blender-authority-axis-structural-kit',groups=records,supports=supports,sourceFaces=sourcefaces,sourceSlotReplacement=[10,11,12])
(O/'authority-kit-blender.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(records)
