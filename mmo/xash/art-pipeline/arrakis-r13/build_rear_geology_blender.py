"""Original continuous rear-basin escarpment, Blender-authored visible meshes,
UV/materials, editable source and exact convex collision cores. Native coords
in metres (x,native-y,z-height). Native world old invisible rear SKY boundary
at y=-46m; all new geometry limited to y≤-41.8m, never core quest route.
"""
import bpy,bmesh,sys,math,json,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
N=24;GROUPS=8;xs=np.rint(np.linspace(-1620,1620,N+1)).astype(int)
# Asymmetric natural rear wall: low weathered saddle behind centre-right,
# taller uneven escarpment on left and near far right. Silhouette designed
# across whole width rather than eight duplicated props.
Z=[];front=[];crests=[];back=[]
for j,x in enumerate(xs):
 m=x/36;h=3.0+1.6*math.exp(-((m+25)/14)**2)+1.85*math.exp(-((m-31)/12)**2)-.82*math.exp(-((m-5)/10)**2)+.32*math.sin(m*.46)+.21*math.cos(m*.91+.5)
 h=max(2.0,min(5.5,h));Z.append(round(36*h));front.append(int(round(-1516-13*(1+math.sin(j*.68))-10*(1+math.cos(j*1.25+.7)))))
 crests.append(int(round(-1604-12*math.sin(j*.71)+6*math.cos(j*1.19))));back.append(int(round(Z[-1]*.83+8*math.sin(j*.55))))
assert min(front)>-1575 and max(front)<=-1512 and min(crests)>-1635 and max(crests)<-1580
materials=[];cols=[]
for k in range(GROUPS):
 name=f'rear_geology_{k:02}';m=bpy.data.materials.new(name+' continuous mineral strata');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.84
 for suffix,pos,space in [('',(-620,200),'sRGB'),('_normal',(-620,-40),'Non-Color'),('_rough',(-620,-340),'Non-Color')]:
  tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(out/(name+suffix+'.png')));tex.image.colorspace_settings.name=space;tex.image.pack();tex.extension='EXTEND';tex.location=pos
  if suffix=='':nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
  elif suffix=='_normal':norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.42;norm.location=(-320,-60);nt.links.new(tex.outputs['Color'],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
  else:nt.links.new(tex.outputs['Color'],bs.inputs['Roughness'])
 materials.append(m);c=bpy.data.collections.new(f'Rear geology continuous section {k:02}');bpy.context.scene.collection.children.link(c);cols.append(c)
cores=bpy.data.collections.new('Native convex collision cores — hidden in render');bpy.context.scene.collection.children.link(cores);cores.hide_render=True
# Core cross section is convex with steep lower face and easing upper slope.
# Quantized native integers, continuous adjacent x joins, 24 independent cores.
def profile(i):
 y0,y1,h=front[i],crests[i],Z[i];d=y1-y0
 return [(int(xs[i]),y0,-2),(int(xs[i]),y0,0),(int(xs[i]),round(y0+d*.30),round(h*.38)),(int(xs[i]),round(y0+d*.65),round(h*.77)),(int(xs[i]),y1,h),(int(xs[i]),-1656,back[i]),(int(xs[i]),-1656,-2)]
clip=[];allGeom=[{'v':[],'f':[]} for _ in range(GROUPS)];coreRecords=[]
for i in range(N):
 group=i//3;points=profile(i)+profile(i+1);bm=bmesh.new();vs=[bm.verts.new(tuple(x/36 for x in p)) for p in points];bm.verts.ensure_lookup_table();r=bmesh.ops.convex_hull(bm,input=vs,use_existing_faces=False)
 for geom in [r['geom_unused'],r['geom_interior']]:
  delv=[v for v in geom if isinstance(v,bmesh.types.BMVert) and v.is_valid and not v.link_faces]
  if delv:bmesh.ops.delete(bm,geom=delv,context='VERTS')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update();bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();assert len(bm.faces)>=4
 me=bpy.data.meshes.new(f'Native core {i:02}');bm.to_mesh(me);bm.free();me.update();ob=bpy.data.objects.new(f'Native core {i:02}',me);cores.objects.link(ob);ob.hide_render=True;ob.hide_set(True);ob['collision_core']=True;ob['native_geometry_from_blender']=True
 pts=[list(v.co) for v in me.vertices];clip.append({'name':ob.name,'group':group,'vertices':pts});coreRecords.append({'name':ob.name,'vertices':len(pts),'faces':len(me.polygons),'boundsNative':[[round(min(p[j] for p in pts)*36,5) for j in range(3)],[round(max(p[j] for p in pts)*36,5) for j in range(3)]]})
 me.calc_loop_triangles();V=np.array(pts,dtype=float);g=allGeom[group]
 for tri in me.loop_triangles:
  pp=V[list(tri.vertices)];normal=np.array(tri.normal);center=pp.mean(0)
  # Render only exposed front/top and extreme lateral endcaps; internal
  # faces shared at core boundary hidden; rear face behind old sky wall.
  if normal[2]<-.70 or normal[1]<-.85 or np.max(pp[:,2])<=0:continue
  if abs(normal[0])>.90 and not (i==0 and normal[0]<0 or i==N-1 and normal[0]>0):continue
  # Barycentric subdivided actual core face, world-space erosion relief ≤3u
  # outward. Exactly zero on all edges so no cracks; dense hull-fit checked
  # later against actual compiled native player collision.
  sub=max(5,int(math.ceil(max(np.linalg.norm(pp[(j+1)%3]-pp[j]) for j in range(3))/.65)))
  ids={}
  for a in range(sub+1):
   for b in range(sub+1-a):
    wa=a/sub;wb=b/sub;wc=1-wa-wb;q=pp[0]+wa*(pp[1]-pp[0])+wb*(pp[2]-pp[0]);f=27*wa*wb*wc
    x,y,z=q;wave=.48+.22*math.sin(x*5.2+z*4.4)+.17*math.sin(x*9.1-z*6.7)+.09*math.cos(y*7.3+z*14.1)
    relief=max(0,wave)*f*3/36;q=q+normal*relief
    # Keep the tiny buried bottom exactly; avoid collapsing a triangle to ground.
    ids[a,b]=len(g['v']);g['v'].append(tuple(q))
  for a in range(sub):
   for b in range(sub-a):
    g['f'].append((ids[a,b],ids[a+1,b],ids[a,b+1]))
    if a+b<sub-1:g['f'].append((ids[a+1,b],ids[a+1,b+1],ids[a,b+1]))
# Construct actual visible Blender mesh per continuous model group and UVs.
records=[]
for k,g in enumerate(allGeom):
 me=bpy.data.meshes.new(f'Rear geology visible {k:02}');me.from_pydata(g['v'],[],g['f']);me.update();ob=bpy.data.objects.new(f'Rear geology visible {k:02}',me);cols[k].objects.link(ob);me.materials.append(materials[k]);uv=me.uv_layers.new(name='World strip UV')
 lo=xs[k*3]/36;hi=xs[k*3+3]/36
 for tri in me.polygons:
  for l in tri.loop_indices:
   x,y,z=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(max(0,min(1,(x-lo)/(hi-lo))),max(0,min(1,z/7)))
  tri.use_smooth=True
 ob['native_group']=k;ob['collision_core_sections']=[k*3,k*3+1,k*3+2];ob['world_mineral_strip_shared_edge']=True
 # Smooth welded normals over exact co-position vertices without destroying
 # UV continuity; otherwise a dense flat triangulation reads as cheap blocks.
 # Deliberately preserve original outward triangle winding on this open surface.
 # A generic recalc on partially disconnected open surfaces can invert whole
 # regions and create native backface-culling holes (actual V2 art HOLD).
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001);degenerate=[f for f in bm.faces if f.calc_area()<5.e-10];print('section',k,'degenerate faces',len(degenerate));bmesh.ops.delete(bm,geom=degenerate,context='FACES_ONLY') if degenerate else None;bm.normal_update();bm.to_mesh(me);bm.free();me.update()
 # Reassign UV after welding as pure world coordinate mapping.
 uv=me.uv_layers.active
 for p in me.polygons:
  p.use_smooth=True
  for l in p.loop_indices:
   x,y,z=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(max(0,min(1,(x-lo)/(hi-lo))),max(0,min(1,z/7)))
 bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dep);mesh=ev.to_mesh();mesh.calc_loop_triangles();mesh.calc_normals_split() if hasattr(mesh,'calc_normals_split') else None
 pos=[];norm=[];tex=[]
 for t in mesh.loop_triangles:
  pos.append([tuple(ev.matrix_world @ mesh.vertices[vi].co) for vi in t.vertices]);norm.append([tuple((ev.matrix_world.to_3x3()@mesh.corner_normals[l].vector).normalized()) for l in t.loops]);tex.append([tuple(mesh.uv_layers.active.data[l].uv) for l in t.loops])
 pos=np.array(pos,dtype=np.float32);norm=np.array(norm,dtype=np.float32);tex=np.array(tex,dtype=np.float32);ev.to_mesh_clear();cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);assert np.min(np.linalg.norm(cross,axis=1))>1.e-9,(k,len(pos));assert len(pos)<6000
 np.savez_compressed(out/(f'rear_geology_{k:02}.npz'),positions=pos,normals=norm,uv=tex,materials=np.zeros(len(pos),dtype=np.int32));records.append({'group':k,'triangles':len(pos),'vertices':len(me.vertices),'anchorNative':[(int(xs[k*3])+int(xs[k*3+3]))/2,-1588,95],'nativeBounds':[(pos.reshape(-1,3).min(0)*36).tolist(),(pos.reshape(-1,3).max(0)*36).tolist()]})
# Keep camera/key light as authoring inspection aids matching native coordinate
# context, no playable light or scene changed by this .blend.
camdata=bpy.data.cameras.new('Spawn looking rear escarpment');cam=bpy.data.objects.new('Spawn looking rear escarpment',camdata);bpy.context.collection.objects.link(cam);cam.location=(0,-36,1.8);cam.rotation_euler=Vector((0,-1,.12)).to_track_quat('-Z','Y').to_euler();camdata.lens=18;bpy.context.scene.camera=cam
sun=bpy.data.lights.new('Native source direction','SUN');sun.energy=2.4;sunob=bpy.data.objects.new('Native source direction',sun);bpy.context.collection.objects.link(sunob);sunob.rotation_euler=Vector((-.424,.735,-.530)).to_track_quat('-Z','Y').to_euler()
bpy.context.scene['native_physical_scope']='Rear strip only, native x[-1620,1620], y≤-1512, no quest route; exact core source quantized.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'arrakis_r13_rear_basin_geology.blend'),compress=True)
(out/'rear-clip-blender-vertices.json').write_text(json.dumps(clip,indent=2)+'\n');proof={'status':'Blender-authored-continuous-rear-basin-geology','editableSource':str(out/'arrakis_r13_rear_basin_geology.blend'),'nativeCoreCount':len(clip),'visibleModelGroups':records,'coreRecords':coreRecords,'worldNodeCrossSections':[{'nativeX':int(x),'frontNativeY':front[i],'crestNativeY':crests[i],'crestNativeZ':Z[i],'rearNativeZ':back[i]} for i,x in enumerate(xs)],'maxVisualErosionReliefNative':3,'oldPlayableCoreScope':'native rear y<=-1512 only; spawn y=-1296, all native route geometry elsewhere; no verified collision until compiled.'};(out/'rear-blender-source.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
