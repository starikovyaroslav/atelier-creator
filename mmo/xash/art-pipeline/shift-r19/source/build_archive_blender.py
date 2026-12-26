"""Original Blender-authored public records sequence, native metres x,-z,h.
Owner-approved visual overlay only; every visible mesh physically backs onto
existing V58 source surfaces and both old movement hulls are checked separately."""
import bpy,sys,json,math
from pathlib import Path
import numpy as np
from mathutils import Vector
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();O=R/'kit';src={a['face']:a for a in json.load(open(R/'archive-source.json'))['faces']}
bpy.ops.wm.read_factory_settings(use_empty=True)
names=['records_approach','records_stair','records_rackwall'];slots=[36,18,17];cols=[]
for name in names:
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);cols.append(c)
mnames=['blackened','antiqued','burgundy','archiveGreen','recordsSign','stairsSign','archiveSeal'];materials=[]
for i,name in enumerate(mnames):
 m=bpy.data.materials.new('VII Records '+name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Metallic'].default_value=.70 if i<2 else .16;b.inputs['Roughness'].default_value=.68 if i<2 else .79
 im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(O/(name+'.png')));im.image.pack();nt.links.new(im.outputs['Color'],b.inputs['Base Color'])
 nn=nt.nodes.new('ShaderNodeTexImage');nn.image=bpy.data.images.load(str(O/(name+'_normal.png')));nn.image.colorspace_settings.name='Non-Color';nn.image.pack();nor=nt.nodes.new('ShaderNodeNormalMap');nor.inputs['Strength'].default_value=.45;nt.links.new(nn.outputs['Color'],nor.inputs['Color']);nt.links.new(nor.outputs['Normal'],b.inputs['Normal']);materials.append(m)
G=0;supports=[];objects=[];sourcefaces=set();visibleDesign=[]
def vec(v):return np.asarray(tuple(v),float)
def outward(v,n):
 v=np.array(v,float);n=vec(n);s=np.sum(np.cross(v,np.roll(v,-1,axis=0)),axis=0);assert abs(np.dot(s,n))>1e-9
 return v if np.dot(s,n)>0 else v[::-1]
def add_mesh(name,verts,faces,mat,faceMats=None,source_id=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(a) for a in verts],[],faces);mesh.update();ob=bpy.data.objects.new(name,mesh);cols[G].objects.link(ob)
 for m in materials:mesh.materials.append(m)
 for i,p in enumerate(mesh.polygons):p.material_index=faceMats[i] if faceMats else mat
 ob['group']=names[G];ob['sourceSafety']='bounded old physical backing only';ob['sourceFace']=source_id if source_id is not None else -1;objects.append(ob)
 layer=mesh.uv_layers.new(name='UVMap')
 for p in mesh.polygons:
  points=[Vector(mesh.vertices[mesh.loops[i].vertex_index].co) for i in p.loop_indices];n=p.normal
  axis=Vector((0,0,1)) if abs(n.z)<.9 else Vector((0,1,0));u=axis.cross(n).normalized();v=n.cross(u).normalized();q=np.array([[a.dot(u),a.dot(v)] for a in points]);lo=q.min(0);hi=q.max(0);q=(q-lo)/np.maximum(hi-lo,1e-4)
  for i,pair in zip(p.loop_indices,q):layer.data[i].uv=tuple(pair)
 return ob
def source_support(name,p,n,fid):
 sourcefaces.add(fid);supports.append(dict(name=name,pointNativeM=(vec(p)-vec(n)*.028).tolist(),sourceFace=fid))
def inset(name,points,n,depth=.06,scale=.97,front=0,trim=1,source_id=None,major=False):
 n=vec(n);n/=np.linalg.norm(n);v=outward(points,n);c=v.mean(0);v=c+(v-c)*scale;N=len(v)
 # Narrow outer bevel, raised edge cast metal, recessed colored face. For
 # smaller original ribs preserve profile rather than adding huge volume.
 rings=[v-n*.015,v+n*(depth*.38),c+(v-c)*.87+n*depth,c+(v-c)*.76+n*(depth*.79)]
 verts=np.concatenate(rings);faces=[tuple(reversed(range(N)))];mats=[0]
 for r in range(3):
  for i in range(N):
   j=(i+1)%N;faces.append((r*N+i,r*N+j,(r+1)*N+j,(r+1)*N+i));mats.append(trim if r==1 else 0)
 faces.append(tuple(range(3*N,4*N)));mats.append(front)
 ob=add_mesh(name,verts,faces,0,mats,source_id)
 if source_id is not None:source_support(name,c,n,source_id)
 if major:visibleDesign.append(dict(name=name,center=(c+n*depth).tolist(),normal=n.tolist(),sourceFace=source_id,sizeMeters=(v.max(0)-v.min(0)).tolist()))
 return c,n,v
def rectangle(c,u,v,w,h):
 c=vec(c);u=vec(u);v=vec(v)
 return np.array([c-u*w/2-v*h/2,c+u*w/2-v*h/2,c+u*w/2+v*h/2,c-u*w/2+v*h/2])
def bolt(name,c,n,r=.031,d=.021,mat=1,fid=None):
 n=Vector(n).normalized();c=Vector(c);ref=Vector((0,0,1)) if abs(n.z)<.93 else Vector((0,1,0));u=n.cross(ref).normalized();v=n.cross(u).normalized();verts=[];N=8
 for h in [-d/2,d/2]:
  for i in range(N):
   t=math.tau*i/N;verts.append(c+h*n+r*(u*math.cos(t)+v*math.sin(t)))
 faces=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return add_mesh(name,verts,faces,mat,source_id=fid)
def wall_plate(name,y,h,w,ht,front=0,trim=1,depth=.08,fid=15771,major=False):
 n=np.array([1.,0,0]);u=np.array([0.,1,0]);v=np.array([0.,0,1]);x=-18.;c=np.array([x,y,h]);p=rectangle(c,u,v,w,ht)
 c,n,z=inset(name,p,n,depth=depth,scale=.98,front=front,trim=trim,source_id=fid,major=major)
 for a in [-1,1]:
  for b in [-1,1]:
   bolt(name+' corner fastener',c+u*a*w*.445+v*b*ht*.445+n*(depth*.82+.01),n,.027,.023,1,fid)
 return c
def source_plate(fid,depth=.039,front=0,trim=1,major=False):
 a=src[fid];p=np.array(a['vertices'])/36;n=np.array(a['normal']);c,n,v=inset('BSP relief '+str(fid)+' '+a['texture'],p,n,depth=depth,scale=.95,front=front,trim=trim,source_id=fid,major=major)
 # Small bolt heads only on adequately broad face, not source labels.
 if a['areaM2']>.30:
  ds=np.linalg.norm(np.roll(v,-1,axis=0)-v,axis=1);i=int(np.argmax(ds));j=(i+1)%len(v)
  for q in [.22,.78]:
   pt=(v[i]*(1-q)+v[j]*q)*.83+c*.17+n*(depth+.006);bolt('Relief hardware '+str(fid),pt,n,min(.028,ds[i]*.05),.02,1,fid)
# Sculpted relief belongs to the actual structural BSP pillars. Three
# long recessed/raised flutes and cast collar hold one visual rhythm.
def pillar(fid):
 a=src[fid];n=vec(a['normal']);p=np.array(a['vertices'])/36;mn=p.min(0);mx=p.max(0);c=p.mean(0);assert n[0]>.98 and abs(mx[0]-mn[0])<1e-6
 c,n,v=inset('Actual cast archive pier '+str(fid),p,n,depth=.095,scale=.96,front=0,trim=1,source_id=fid,major=True)
 width=mx[1]-mn[1];height=mx[2]-mn[2]
 for j in [-1,0,1]:
  y=c[1]+j*width*.245;w=width*.155;h=height*.77;r=h*.075
  pts=np.array([[c[0],y-w*.45,c[2]-h/2],[c[0],y+w*.45,c[2]-h/2],
   [c[0],y+w/2,c[2]-h/2+r],[c[0],y+w/2,c[2]+h/2-r],[c[0],y+w*.34,c[2]+h/2],
   [c[0],y-w*.34,c[2]+h/2],[c[0],y-w/2,c[2]+h/2-r],[c[0],y-w/2,c[2]-h/2+r]])
  inset('Structural pier fluting '+str(fid)+' '+str(j),pts,n,depth=.145,scale=.98,front=3 if j==0 else 0,trim=1 if j==0 else 0,source_id=fid)
 for h in [mn[2]+height*.13,mx[2]-height*.13]:
  q=rectangle([c[0],c[1],h],[0,1,0],[0,0,1],width*.89,.13)
  inset('Cast pier collar '+str(fid),q,n,depth=.16,scale=.96,front=1,trim=0,source_id=fid)
  for j in [-1,1]:bolt('Pier collar fastening '+str(fid),[c[0]+.171,c[1]+j*width*.32,h],n,.038,.025,1,fid)
def monumental_sign(name,y,h,w,ht,front,fid):
 x=-18;n=np.array([1.,0,0]);c=np.array([x,y,h]);a=w/2;b=ht/2;cut=.18
 q=np.array([[x,y-a+cut,h-b],[x,y+a-cut,h-b],[x,y+a,h-b+cut],[x,y+a,h+b-cut],
 [x,y+a-cut,h+b],[x,y-a+cut,h+b],[x,y-a,h+b-cut],[x,y-a,h-b+cut]])
 inset(name+' relief backplane',q,n,depth=.068,scale=.99,front=0,trim=0,source_id=fid,major=True)
 wall_plate(name,y,h,w*.76,ht*.76,front,1,.125,fid,True)
# V6: replace all three ORIGINAL stock cabinet collision footprints with
# purposeful original records furniture. Body is deliberately bounded by
# both exact old rendered world bounds and the original native clip volume.
# Nothing is copied from the stock models, only the measured envelope.
cabinetOriginal={r['id']:r for r in json.load(open(R/'original-cabinet-footprints.proof.json'))['placements']}
cabinetProof=[]
def chamfer_box(name,x0,x1,y0,y1,z0,z1,mat=0,bev=.024):
 w=x1-x0;d=y1-y0;h=z1-z0;be=min(bev,w*.22,d*.22,h*.22)
 assert min(w,d,h)>0
 def ring(z,shrink):
  a=x0+shrink;b=x1-shrink;c=y0+shrink;e=y1-shrink;cut=min(be,w*.12,d*.12)
  return [(a+cut,c,z),(b-cut,c,z),(b,c+cut,z),(b,e-cut,z),(b-cut,e,z),(a+cut,e,z),(a,e-cut,z),(a,c+cut,z)]
 verts=ring(z0,be*.42)+ring(z0+be,0)+ring(z1-be,0)+ring(z1,be*.42)
 faces=[tuple(reversed(range(8)))]
 for j in range(3):
  for i in range(8):
   k=(i+1)%8;faces.append((j*8+i,j*8+k,(j+1)*8+k,(j+1)*8+i))
 faces.append(tuple(range(24,32)))
 return add_mesh(name,verts,faces,mat)
def sealed_cabinet(id,bounds,baseSource,folioMat,upper=False):
 x0,x1,y0,y1,z0,z1=bounds;ww=y1-y0;hh=z1-z0;yc=(y0+y1)/2;xc=(x0+x1)/2
 old=cabinetOriginal[id];assert slots[G]==old['slot'];lo=np.array([x0,y0,z0]);hi=np.array([x1,y1,z1])
 assert (lo>=np.array(old['oldBodyWorldMin'])-1e-8).all() and (hi<=np.array(old['oldBodyWorldMax'])+1e-8).all()
 begin=len(objects)
 # Grounded raised pads and heavy cast carcase, no decorative free-standing
 # structure outside the previous occupied physical platform.
 for x in [x0+.075,x1-.16]:
  for y in [y0+.10,y1-.10]:
   chamfer_box(id+' cast grounded foot',x-.045,x+.055,y-.065,y+.065,z0,z0+.11,0,.014)
   chamfer_box(id+' foot wear shoe',x-.049,x+.059,y-.071,y+.071,z0,z0+.030,1,.006)
 xb=x1-.072
 chamfer_box(id+' sealed metal carcase',x0+.015,xb,y0+.018,y1-.018,z0+.095,z1-.074,0,.040)
 chamfer_box(id+' folded top casing',x0+.008,x1-.025,y0+.005,y1-.005,z1-.11,z1-.016,0,.022)
 chamfer_box(id+' cast bottom plinth rail',x0+.012,x1-.03,y0+.009,y1-.009,z0+.085,z0+.155,0,.014)
 # Shallow inset side casings with original enamel and three ventilation
 # ribs. All frame/vents stay within previous native cabinet silhouette.
 for sign,yy in [(-1,y0+.021),(1,y1-.021)]:
  n=np.array([0.,sign,0]);q=rectangle([xc-.02,yy,(z0+z1)/2],[1,0,0],[0,0,1],(x1-x0)*.73,hh*.68)
  inset(id+' side enamel field',q,n,depth=.012,scale=.97,front=folioMat,trim=0)
  for j in [-1,0,1]:
   q=rectangle([xc-.02,yy,z0+hh*.30+j*.072],[1,0,0],[0,0,1],(x1-x0)*.54,.033)
   inset(id+' original side louvre',q,n,depth=.016,scale=.94,front=0,trim=0)
 n=np.array([1.,0,0]);u=np.array([0.,1,0]);v=np.array([0.,0,1])
 def drawer(z,w,h,mat,tag):
  q=rectangle([xb,yc,z],u,v,w,h);inset(id+' pressed dossier drawer '+tag,q,n,depth=.046,scale=.98,front=mat,trim=1)
  # The steel pull handle is assembled from two pinned posts and a
  # recessed transverse grip, with a small stamped split collar.
  for y in [yc-.12,yc+.12]:
   chamfer_box(id+' grip pin '+tag,xb+.020,x1-.016,y-.022,y+.022,z-.025,z+.025,1,.007)
  chamfer_box(id+' pull grip '+tag,xb+.041,x1-.008,yc-.143,yc+.143,z-.018,z+.018,0,.007)
  for y in [yc-.32*w,yc+.32*w]:
   bolt(id+' pressed drawer corner '+tag,[xb+.041,y,z+h*.32],n,.020,.014,1)
  # Small original flush dossier index tab; not a fake interactive target.
  q=rectangle([xb,yc+w*.30,z+h*.27],u,v,w*.17,h*.19)
  inset(id+' flush dossier index '+tag,q,n,depth=.052,scale=.96,front=1,trim=0)
 if upper:
  for i,frac in enumerate([.18,.31,.44]):drawer(z0+hh*frac,ww*.84,hh*.115,folioMat if i!=1 else 0,str(i+1))
  # Distinct upper two-leaf sealed doors, with split frame and embossed
  # index line. No exposed drawer volumes that can falsely be traversed.
  for si in [-1,1]:
   y=yc+si*ww*.218;z=z0+hh*.72;w=ww*.403;h=hh*.390
   q=rectangle([xb,y,z],u,v,w,h)
   inset(id+' tall sealed upper records door '+str(si),q,n,depth=.050,scale=.96,front=folioMat if si==1 else 0,trim=1)
   for zz in [z-h*.30,z+h*.30]:
    q=rectangle([xb,y+si*w*.34,zz],u,v,w*.16,.07);inset(id+' plate hinge',q,n,depth=.055,scale=.94,front=0,trim=1)
   bolt(id+' seal lock',[xb+.048,y-si*w*.28,z],n,.043,.022,1)
  # narrow folded central closure bar and brass rivet/index plate
  q=rectangle([xb,yc,z0+hh*.73],u,v,.075,hh*.36);inset(id+' central sealed locking bar',q,n,depth=.054,scale=.98,front=1,trim=0)
  q=rectangle([xb,yc,z0+hh*.948],u,v,.34,.07);inset(id+' brass registry header',q,n,depth=.050,scale=.96,front=1,trim=0)
 else:
  for i,frac in enumerate([.265,.505,.745]):drawer(z0+hh*frac,ww*.84,hh*.207,folioMat if i!=1 else 0,str(i+1))
  q=rectangle([xb,yc,z0+hh*.91],u,v,.34,.065);inset(id+' brass lower registry header',q,n,depth=.050,scale=.96,front=1,trim=0)
 # Native plinth/floor support proof at a known source face, no invented
 # freestanding support. Cabinet details belong to this exact old slot.
 hSource=.1388888889 if not upper else 3.0
 source_support(id+' supported base',[xc,yc,hSource],[0,0,1],baseSource)
 visibleDesign.append(dict(name=id,center=[x1-.01,yc,z0+hh*.65],normal=[1,0,0],sourceFace=baseSource,sizeMeters=[x1-x0,y1-y0,z1-z0]))
 created=objects[begin:];vv=[]
 for ob in created:
  ob['cabinetId']=id;ob['originalSlotFootprint']=old['slot'];vv.extend([tuple(v.co) for v in ob.data.vertices])
 vv=np.array(vv,float)
 assert (vv.min(0)>=np.array(old['oldBodyWorldMin'])-1e-5).all() and (vv.max(0)<=np.array(old['oldBodyWorldMax'])+1e-5).all(),(id,vv.min(0),vv.max(0),old['oldBodyWorldMin'],old['oldBodyWorldMax'])
 cabinetProof.append(dict(id=id,slot=slots[G],oldWorldMin=old['oldBodyWorldMin'],oldWorldMax=old['oldBodyWorldMax'],newWorldMin=vv.min(0).tolist(),newWorldMax=vv.max(0).tolist(),sourceBaseFace=baseSource,objects=len(created),originalBoundsContainAllVertices=True))
# 1. Lower public records approach. The records entrance is framed by
# exact old 6.39 m structural columns, not narrow free-floating props.
G=0
for fid in [16285,16286,18045,18046]:pillar(fid)
monumental_sign('Lower records sign',-13.05,1.96,2.30,2.28,4,16328)
wall_plate('Lower registry blank docket panel',-8.49,1.73,.73,1.14,2,1,.074,15771,True)
sealed_cabinet('lower_records_cabinet',[-17.182,-16.616,-12.790,-11.612,.151,1.350],18024,3,False)
# 2. Stair and upper side wall: actual source stair-side pillar plus
# legible route direction, not new walking stair geometry.
G=1
for fid in [16265,16266]:pillar(fid)
monumental_sign('Actual stair header',-6.78,2.68,1.92,1.92,5,15771)
# Repeated smaller wall bands at known source planes continue the
# visual language around the ascent, without touching any stair tread.
for y,h,fi in [(-7.82,1.30,15771),(-2.65,3.50,15768),(-.72,4.63,15769)]:
 wall_plate('Recessed stair docket detail',y,h,.42,1.40,0,1,.075,fi,True)
 # upper and lower clearly mounted cast bands
 for q in [-.58,.58]:wall_plate('Ascent docket collar',y,h+q,.48,.12,1,0,.093,fi)
# Upper west native cabinets: only front cast shelves/side ribs, retain
# original physical archival volumes and existing native usable hero desk.
for a in src.values():
 c=np.array(a['center'])/36;n=np.array(a['normal'])
 if a['texture'] in ('AT_ARCHIVE','AT_IRON','AT_RIB') and n[0]>.98 and -17.31<c[0]<-16.84 and .95<c[1]<6.6 and 3.0<c[2]<6.1 and a['areaM2']>.13:
  # Keep fewer intentional original framed features instead of filling folios.
  if a['texture']=='AT_ARCHIVE' and (a['areaM2']<.31 or a['mx'][2]-a['mn'][2]>28):continue
  source_plate(a['face'],.046,0 if a['texture']!='AT_ARCHIVE' else 3,1,True)
sealed_cabinet('upper_records_cabinet_A',[-17.32,-16.74,.99,2.40,3.02,5.32],15982,3,True)
# 3. Five-source-bay rack wall at actual upper archive. Original rack
# arch shoulders and stepped blackened shelf fronts retained, native
# illuminated slots and VII plaques remain uncovered.
G=2
for a in src.values():
 c=np.array(a['center'])/36;n=np.array(a['normal'])
 if -17.5<c[0]<-7.5 and 6.9<c[1]<7.10 and 3.05<c[2]<7.35 and n[1]<-.98:
  if a['texture']=='AT_STEEL' and a['areaM2']>.10 and a['mx'][2]-a['mn'][2]<8:
   source_plate(a['face'],.039,0,1,True)
  elif a['texture']=='AT_RIB' and a['areaM2']>.10 and a['mx'][2]/36<6.75:
   source_plate(a['face'],.054,0,1,True)
  # Original ornament arches retain their native geometry; source hull
  # check found the old render-only crest is not safely thickened.
  elif a['texture']=='AT_BRASS' and a['areaM2']>.08 and c[2]<6.85:
   source_plate(a['face'],.043,1,0,True)
# A central official seal at the lobby-side (north-facing) physical
# rail plane, below original rack labels and behind the public desk.
# 0.99m physical rail height, no added traversable width.
for fid,cx,mat in [(8964,-15.1,6),(8963,-9.45,6)]:
 a=src[fid];n=vec(a['normal']);c=np.array([cx,6.611111111,3.52]);q=rectangle(c,[1,0,0],[0,0,1],.75,.72)
 inset('Native archive rail seal '+str(fid),q,n,depth=.045,scale=.97,front=mat,trim=1,source_id=fid,major=True)
sealed_cabinet('upper_records_cabinet_B',[-17.33,-16.43,4.01,5.58,3.02,5.32],8875,2,True)
# Export evaluated Blender triangle data including true UVs, normals.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();records=[];allN=0
for G,name in enumerate(names):
 pos=[];norm=[];uv=[];mat=[];cabIDs=[]
 for ob in cols[G].objects:
  ev=ob.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles();lay=mesh.uv_layers.active.data
  for t in mesh.loop_triangles:
   p=[tuple(mesh.vertices[mesh.loops[i].vertex_index].co) for i in t.loops];n=[tuple(mesh.corner_normals[i].vector) for i in t.loops];u=[tuple(lay[i].uv) for i in t.loops]
   if np.linalg.norm(np.cross(np.array(p[1])-np.array(p[0]),np.array(p[2])-np.array(p[0])))<1e-9:continue
   pos.append(p);norm.append(n);uv.append(u);mat.append(mesh.polygons[t.polygon_index].material_index);cabIDs.append(ob.get('cabinetId',''))
  ev.to_mesh_clear()
 p=np.array(pos,float);n=np.array(norm,float);u=np.array(uv,float);m=np.array(mat,np.int32);mn=p.reshape(-1,3).min(0);mx=p.reshape(-1,3).max(0);anchor=np.round((mn+mx)/2*36,3)
 assert np.max(np.abs(np.r_[mn*36-anchor,mx*36-anchor]))<270
 np.savez_compressed(O/(name+'.npz'),positions=p,normals=n,uv=u,materials=m,cabinetIDs=np.array(cabIDs,dtype='U32'));records.append(dict(id=name,slot=slots[G],anchorNative=anchor.tolist(),minNative=(mn*36).tolist(),maxNative=(mx*36).tolist(),triangles=len(p),objects=len(cols[G].objects)));allN+=len(p)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'records-gallery.blend'))
proof=dict(status='original-Blender-records-gallery-kit',groups=records,materials=mnames,supports=supports,sourceFaces=sorted(sourcefaces),sourceSlotReplacement=slots,visibleDesign=visibleDesign,totalTriangles=allN,cabinetFootprints=cabinetProof)
(O/'archive-kit-blender.proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n');print(records)
