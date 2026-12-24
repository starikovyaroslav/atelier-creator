"""Export actual rig as independently bounded Studio body parts.
Blender's original mesh/weight decimation, existing retarget action GLBs unchanged.
The native engine has per-submodel vertex limits and a separate WASM memory envelope.
"""
import bpy,sys,pathlib,json,bmesh
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=pathlib.Path(sys.argv[-1]);quality='--quality' in sys.argv[sys.argv.index('--')+1:];O=P/'parts';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig.blend').resolve()))
t=bpy.data.objects['AtelierWorkerRig'];m=bpy.data.objects['AtelierWorkerWeighted']
for ob in list(bpy.context.scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
t.animation_data_clear()
metadata=json.loads((P/'source-materials.json').read_text()) if (P/'source-materials.json').exists() else None
roleinfo={x['name']:x for x in metadata['materials']} if metadata else {}
def belongs(name,mesh):return mesh in roleinfo.get(name,{}).get('meshes',[])
def is_garment(name):return any(n.startswith(('hive','maleCoat','casual','leatherShoes','boots')) for n in roleinfo.get(name,{}).get('meshes',[]))
for pb in t.pose.bones:pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
for img in bpy.data.images:
 # When a derived role is staged in a copied workdir, use its explicitly
 # staged source atlas rather than a stale absolute path in the .blend.
 atlas=P/pathlib.Path(img.filepath).name
 if atlas.is_file() and atlas.name.startswith('atelier_mat_') and atlas.suffix=='.png':
  if img.packed_file:img.unpack(method='REMOVE')
  img.filepath=str(atlas.resolve());img.reload()
 cap=512 if quality and (img.name.startswith('atelier_mat_00') or any(img.name.startswith(n) and any(m in ('hiveWorker','hiveOfficerMale','hiveOfficerFemale','hiveTrader','hiveRobe','robot-head','hiveGuard') for m in r['meshes']) for n,r in roleinfo.items()) or (not metadata and img.name.startswith('atelier_mat_03'))) else 256
 if img.size[0]>cap or img.size[1]>cap:
  w,h=img.size;factor=min(cap/w,cap/h);img.scale(round(w*factor),round(h*factor))
  img.pack()
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT')
# Optional higher-quality native skin: preserve garment topology at the
# seams, remove actual hidden skin from geometry using Blender's existing
# nearest-surface BVH, not body-region guesses or handpainted weights.
def material_name(o):
 used={p.material_index for p in o.data.polygons}
 assert len(used)==1
 return o.material_slots[used.pop()].material.name
def body_occluder(mesh):
 bm=bmesh.new();bm.from_mesh(mesh.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
 bm.normal_update();bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
 for i,v in enumerate(bm.verts):v.index=i
 vs=[v.co.copy() for v in bm.verts]
 fs=[[v.index for v in f.verts] for f in bm.faces]
 tree=BVHTree.FromPolygons(vs,fs,all_triangles=False)
 boundary=[v.co.copy() for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
 kd=KDTree(max(1,len(boundary)))
 for i,co in enumerate(boundary):kd.insert(co,i)
 if not boundary:kd.insert((100,100,100),0)
 kd.balance();bm.free()
 return tree,kd
def inside_body(v,trees):
 for tree,boundary in trees:
  near,norm,face,distance=tree.find_nearest(v,.095)
  if near is None:continue
  if (v-near).dot(norm)>.004:continue
  if boundary.find(near)[2]<.023:continue
  return True
 return False
parts=[];quality_details={}
if quality:
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
 body=next(o for o in meshes if material_name(o)=='atelier_mat_00')
 clothes=[o for o in meshes if (is_garment(material_name(o)) if metadata else material_name(o) in ('atelier_mat_03','atelier_mat_04'))]
 trees=[body_occluder(o) for o in clothes]
 bm=bmesh.new();bm.from_mesh(body.data)
 covered={v:inside_body(v.co,trees) for v in bm.verts}
 hide=[f for f in bm.faces if all(covered[v] for v in f.verts) or(sum(covered[v] for v in f.verts)>=2 and inside_body(f.calc_center_median(),trees))]
 quality_details['removedOccultedBodyFaces']=len(hide)
 bmesh.ops.delete(bm,geom=hide,context='FACES')
 unused=[v for v in bm.verts if not v.link_faces]
 if unused:bmesh.ops.delete(bm,geom=unused,context='VERTS')
 bm.to_mesh(body.data);bm.free();body.data.update()
 if '--trader-occlusion' in sys.argv and metadata and metadata['style'] in ('shift-witness','shift-ration'):
  # Source hiveTrader has an explicitly empty bodyMask. In the actual
  # exported poses its underlying skin crosses the coat. Use the actual
  # fitted garment envelope, including small outward protrusions, to build
  # an additional conservative body mask. Preserve collars/cuffs and seams.
  jacket=next(o for o in clothes if belongs(material_name(o),'hiveTrader'))
  tree,boundary=body_occluder(jacket);bm=bmesh.new();bm.from_mesh(body.data);bm.normal_update()
  def cover(v,n):
   near,norm,face,d=tree.find_nearest(v,.07)
   return (near is not None and (v-near).dot(norm)<.036 and n.dot(norm)>.25 and boundary.find(near)[2]>.026)
  covered={v:cover(v.co,v.normal) for v in bm.verts}
  hide=[f for f in bm.faces if all(covered[v] for v in f.verts) or (sum(covered[v] for v in f.verts)>=2 and cover(f.calc_center_median(),f.normal))]
  quality_details['traderEmptySourceMaskRepairFaces']=len(hide)
  if '--trader-occlusion-v2' in sys.argv:
   # The actual coat closes over torso and long sleeves (source mask
   # inadvertently empty). Construct a semantic hidden-body core from its
   # actual vertical extent and the body rig's shoulder/wrist/neck anchors.
   # Leave collar, cuff, hands and hem transition margins unmasked.
   lo=min(v.co.z for v in jacket.data.vertices);hi=max(v.co.z for v in jacket.data.vertices)
   neck=t.data.bones['neck01'].head_local.z
   upper=min(hi-.08,neck-.035)
   core=[]
   for f in bm.faces:
    c=f.calc_center_median();side='L' if c.x>0 else 'R';shoulder=t.data.bones['upperarm01.'+side];wrist=t.data.bones['wrist.'+side]
    trunk=lo+.06<c.z<upper and abs(c.x)<abs(shoulder.head_local.x)+.025
    sleeve=abs(c.x)>abs(shoulder.head_local.x)-.02 and (c-wrist.head_local).length>.095 and lo+.10<c.z<hi-.015
    # Actual nearest coat required even for anatomy core; preserve
    # exposed anatomy not in proximity to source jacket.
    near,norm,index,dist=tree.find_nearest(c,.13)
    # Preserve any face influenced by fingers, wrist, neck or head.
    # This prevents removal of actual hand skin beyond the cuff even when
    # the nearest garment shell is within the envelope radius.
    deform=bm.verts.layers.deform.active
    protected=any(any(w>.12 and body.vertex_groups[g].name.startswith(('finger','wrist','neck','head','toe','foot')) for g,w in v[deform].items()) for v in f.verts)
    # In addition to weights, a sleeve cannot extend past the measured
    # wrist along the forearm direction in bind pose.
    fore=t.data.bones['lowerarm01.'+side];along=(c-wrist.head_local).dot((wrist.head_local-fore.head_local).normalized())
    sleeve=sleeve and along<-.03
    if not protected and (trunk or sleeve) and near is not None and boundary.find(near)[2]>.009:core.append(f)
   quality_details['traderClosedCoatCoreFaces']=len(set(core)-set(hide));hide=list(set(hide)|set(core))
  bmesh.ops.delete(bm,geom=hide,context='FACES');unused=[v for v in bm.verts if not v.link_faces]
  if unused:bmesh.ops.delete(bm,geom=unused,context='VERTS')
  bm.to_mesh(body.data);bm.free();body.data.update()
 # Guard armor is a layered shell over a true undersuit. Remove only
 # underlying faces occluded by the original plate surfaces, preserve joints.
 if metadata and metadata['style']=='shift-guard':
  inner=next(o for o in clothes if belongs(material_name(o),'hiveGuardBase'))
  outer=next(o for o in clothes if belongs(material_name(o),'hiveGuard'))
  trees=[body_occluder(outer)]
  bm=bmesh.new();bm.from_mesh(inner.data)
  hide=[f for f in bm.faces if all(inside_body(v.co,trees) for v in f.verts)
        or(sum(inside_body(v.co,trees) for v in f.verts)>=2 and inside_body(f.calc_center_median(),trees))]
  quality_details['removedOccludedUndersuitFaces']=len(hide)
  bmesh.ops.delete(bm,geom=hide,context='FACES')
  unused=[v for v in bm.verts if not v.link_faces]
  if unused:bmesh.ops.delete(bm,geom=unused,context='VERTS')
  bm.to_mesh(inner.data);bm.free();inner.data.update()
  # Knee pieces are hinged with the actual shin joint, not the thigh.
  # Identify entire connected plate islands (including UV splits), only those
  # whose rest centroid and extent straddle the measured knee anchor.
  if '--guard-knee' in sys.argv:
   data=outer.data;keys=[tuple(round(x,4) for x in v.co) for v in data.vertices];adj={k:set() for k in keys}
   for f in data.polygons:
    ks=[keys[i] for i in f.vertices]
    for a,b in zip(ks,ks[1:]+ks[:1]):adj[a].add(b);adj[b].add(a)
   remain=set(adj);chosen=[];keybone={}
   while remain:
    k=remain.pop();group={k};stack=[k]
    while stack:
     for q in adj[stack.pop()]:
      if q in remain:remain.remove(q);group.add(q);stack.append(q)
    center=[sum(v[i] for v in group)/len(group) for i in range(3)];side='L' if center[0]>0 else 'R';bone='lowerleg01.'+side;knee=t.data.bones[bone].head_local.z
    lo=min(v[2] for v in group);hi=max(v[2] for v in group)
    if len(group)>35 and abs(center[2]-knee)<.09 and lo<knee<hi and hi-lo<.27:
     for q in group:keybone[q]=bone
     chosen.append({'bone':bone,'centerZ':round(center[2],4),'kneeZ':round(knee,4),'vertices':len(group)})
   assert len(chosen)>=2,chosen
   for v in data.vertices:
    dest=keybone.get(keys[v.index]);
    if dest:
     for g in list(v.groups):outer.vertex_groups[g.group].remove([v.index])
     outer.vertex_groups[dest].add([v.index],1,'REPLACE')
   quality_details['guardKneeBindings']=chosen
  if '--guard-joint-cloth' in sys.argv:
   # Undersuit volume at the articulated knee is not the hard armor
   # envelope. Reduce its radial section towards the measured joint axis
   # with a smooth falloff; preserve ankle/thigh and visible fabric UVs.
   counts={}
   for section in (inner,body):
    count=0
    for v in section.data.vertices:
     side='L' if v.co.x>0 else 'R';k=t.data.bones['lowerleg01.'+side];up=t.data.bones['upperleg01.'+side]
     delta=v.co.z-k.head_local.z;fall=max(0,1-abs(delta)/.20)
     if fall<=0:continue
     bone=up if delta>0 else k;a=bone.head_local;axis=bone.tail_local-a
     center=a+axis*max(0,min(1,(v.co-a).dot(axis)/max(1.e-9,axis.length_squared)))
     radial=v.co-center
     if radial.length>.14 or radial.length<.035:continue
     amount=min(radial.length*.28,(.027 if section==inner else .030)*fall*fall)
     v.co-=radial.normalized()*amount;count+=1
    section.data.update();counts[material_name(section)]=count
   quality_details['guardJointCloth']={'maxInwardMeters':.027,'falloffMeters':.20,'affectedVertices':counts}
  # Rigid outer plates have a small physical clearance over the undersuit.
  for v in outer.data.vertices:v.co+=v.normal*(.015 if '--guard-knee' in sys.argv and .42<v.co.z<.65 else .008)
  outer.data.update();quality_details['armorClearanceMeters']=.008
  if '--guard-knee' in sys.argv:quality_details['kneeClearanceMeters']=.015
 # Actual hiveWorker garment has a distinct inner shirt component and
 # outer overalls/bib and strap components. Preserve UV-tied geometry,
 # detect connected parts across welded UV seams, remove only physically
 # occluded inner shirt faces and restore clearance of the outer bib.
 for ob in clothes:
  if not (belongs(material_name(ob),'hiveWorker') if metadata else material_name(ob)=='atelier_mat_03'):continue
  data=ob.data
  keys=[tuple(round(x,5) for x in v.co) for v in data.vertices]
  vertex_faces={}
  for p in data.polygons:
   for v in p.vertices:vertex_faces.setdefault(keys[v],set()).add(p.index)
  rem=set(range(len(data.polygons)));components=[]
  while rem:
   n=rem.pop();group={n};stack=[n]
   while stack:
    f=stack.pop()
    for v in data.polygons[f].vertices:
     for face in vertex_faces[keys[v]]:
      if face in rem:rem.remove(face);group.add(face);stack.append(face)
   components.append(group)
  components.sort(key=len,reverse=True)
  assert len(components)>2 and len(components[1])>800
  outer,shirt=components[0],components[1]
  # Excluding unrelated button components from the occlusion shell.
  exterior=outer.union(*(c for c in components[2:] if len(c)>=35))
  b=bpy.data.meshes.new('QA garment occlusion surface')
  b.from_pydata([v.co.copy() for v in data.vertices],[],[tuple(data.polygons[i].vertices) for i in exterior]);b.update()
  temp=bpy.data.objects.new('QA garment occlusion surface',b)
  trees=[body_occluder(temp)];bpy.data.objects.remove(temp,do_unlink=True);bpy.data.meshes.remove(b)
  innerbad=[]
  for i in shirt:
   f=data.polygons[i]
   if all(inside_body(data.vertices[v].co,trees) for v in f.vertices) and inside_body(f.center,trees):innerbad.append(i)
  # Actual outer bib / straps get 12mm breathing space at upper torso
  # and 4mm elsewhere; inner shirt remains unchanged.
  ids={v for i in exterior for v in data.polygons[i].vertices}
  for i in ids:
   v=data.vertices[i];v.co+=v.normal*(.012 if v.co.z>1.06 else .004)
  data.update()
  bm=bmesh.new();bm.from_mesh(data);bm.faces.ensure_lookup_table()
  bmesh.ops.delete(bm,geom=[bm.faces[i] for i in innerbad],context='FACES')
  bm.to_mesh(data);bm.free();data.update()
  quality_details.update(garmentComponents=[len(c) for c in components],removedOccludedShirtFaces=len(innerbad),outerChestClearanceMeters=.012)
for j,mesh in enumerate(sorted([x for x in bpy.context.scene.objects if x.type=='MESH'],key=lambda x:x.name)):
 bpy.ops.object.select_all(action='DESELECT');mesh.select_set(True);bpy.context.view_layer.objects.active=mesh
 # Keep silhouette and UVs, avoid exceeding native per-part resource budget.
 limit=(4400 if material_name(mesh)=='atelier_mat_00' else 4200 if (is_garment(material_name(mesh)) or (not metadata and material_name(mesh)=='atelier_mat_03')) else 2500) if quality else 2500
 if len(mesh.data.polygons)>limit:
  dec=mesh.modifiers.new('Bounded Studio mesh','DECIMATE');dec.ratio=limit/len(mesh.data.polygons);bpy.ops.object.modifier_apply(modifier=dec.name)
 # The original mask must stay associated with each part.
 for slot in reversed(range(len(mesh.material_slots))):
  if not any(p.material_index==slot for p in mesh.data.polygons):
   mesh.active_material_index=slot;bpy.ops.object.material_slot_remove()
 for v in mesh.data.vertices:
  es=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-6],key=lambda x:x[1],reverse=True)[:4]
  assert es
  old=[g.group for g in v.groups]
  for k in old:mesh.vertex_groups[k].remove([v.index])
  total=sum(x[1] for x in es)
  for k,x in es:mesh.vertex_groups[k].add([v.index],x/total,'REPLACE')
 t.select_set(True);bpy.context.view_layer.objects.active=t
 f=O/f'body-{j}.glb'
 bpy.ops.export_scene.gltf(filepath=str(f.resolve()),export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_image_format='AUTO')
 parts.append({'file':str(f.relative_to(P)),'material':material_name(mesh),'vertices':len(mesh.data.vertices),'triangles':len(mesh.data.polygons)})
print('QA',quality_details,parts)
(P/'parts-quality.json').write_text(json.dumps({'quality':quality,'details':quality_details,'parts':parts},indent=2))
(P/'parts-report.json').write_text(json.dumps(parts,indent=2))
