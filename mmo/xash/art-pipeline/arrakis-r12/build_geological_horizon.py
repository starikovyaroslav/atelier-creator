"""Original far Arrakis geological horizon; Blender 4.3.2 authored meshes,
UVs, materials and one editable .blend. Real Blender BVH rays bake six native
sky faces from the same three-dimensional distant landscape. NOT playable
land and never native collision. No external model/art/audio assets. Native
axis mapping checked against official Xash3D 2025 sky loader and GL projection.
"""
import bpy,sys,math,json,hashlib,time
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
N=720; R=28; origin=Vector((0,0,2)); sun=np.array([.424,-.735,.530]);sun/=np.linalg.norm(sun)
# Authored asymmetric ridge composition: broad flanking mesas, eroded multi-
# summit ranges, empty central sky over the worm observation azimuth +Y.
# Exactly periodic azimuth, no array discontinuity at 0/2pi.
A=np.arange(N)*math.tau/N
wrap=lambda x:(x+math.pi)%math.tau-math.pi
G=lambda a,c,w:np.exp(-.5*(wrap(a-c)/w)**2)
noise=lambda a,s: .52*np.sin(7*a+s)+.27*np.sin(13*a+s*1.7)+.13*np.sin(23*a+s*.7)+.08*np.sin(43*a+s*2)
# Height in metres as genuine far-world topography, with radii from 1.1–8 km.
# Terrain ring is intentionally discontinuous in relief: open basins between
# two dominant massifs. Central +Y skyline only 5–8 degrees for worm clarity.
configs=[
 dict(name='Near wind-cut escarpments',radius=1600,span=820,base=30,peak=112,phase=.7,color=(.62,.38,.20),haze=.17),
 dict(name='Mid layered tablelands',radius=3400,span=1650,base=100,peak=385,phase=2.1,color=(.49,.38,.28),haze=.36),
 dict(name='Far evaporite mountain chains',radius=6200,span=2800,base=160,peak=635,phase=3.8,color=(.40,.37,.31),haze=.58),
]
# Four directional high masses, off centre and non-repeated. Across +Y the
# central saddle is lower, but left and right slopes frame the real cutscene.
# Direction theta = native atan2(y,x), +Y is 90deg. 
def topology(a,k,phase):
 massifs=[
  [(.13,.25,1.7),(.91,.17,.48),(2.42,.25,1.8),(3.57,.33,1.14),(4.42,.48,.83),(5.70,.20,1.52)],
  [(.56,.23,1.5),(1.05,.14,.67),(2.18,.21,1.85),(3.09,.24,1.6),(4.94,.31,1.82),(6.03,.22,1.03)],
  [(.24,.24,1.14),(1.18,.16,.78),(2.78,.24,1.72),(3.82,.31,1.37),(4.23,.20,1.48),(5.32,.19,1.46)],
 ]
 env=.24+sum(v*G(a,q,w) for q,w,v in massifs[k])
 # A flat basalt tableland shoulder distinct from eroded sharp peaks.
 mesa=np.exp(-.5*(wrap(a-3.04)/(.18+.025*k))**6)
 if k==1:env+=.37*mesa
 env*=1-.69*G(a,math.pi/2,.30)
 # Directionally correlated, sharply eroded shoulders, small rounded crowns.
 env*=np.clip(1+.25*noise(a,phase)+.12*np.sin(3*a+phase),.60,1.36)
 return env
# Packed editability: terrain layers deliberately separate Blender meshes,
# procedural geological surface material is inspectable via nodes and UVs.
materials=[];verts=[];polys=[];refs=[];records=[]
for k,c in enumerate(configs):
 m=bpy.data.materials.new(c['name']+' mineral strata');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c['color'],1);bs.inputs['Roughness'].default_value=.9
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=9;tex.inputs['Detail'].default_value=5;tex.inputs['Roughness'].default_value=.65;tex.location=(-500,120);bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=7;bump.location=(-180,-100);nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal']);materials.append(m)
 v=[];faces=[];uv=[];env=topology(A,k,c['phase']); q0=np.linspace(0,1,R)
 for j,t in enumerate(q0):
  # Wind-cut leading shoulder then eroded crest then rear taper; actual
  # radial shape is not a silhouette/flat billboard.
  profile=(np.sin(math.pi*t)**(1.05+(.12*k)))*(1.12-.25*t)
  for i,a in enumerate(A):
   # Low-frequency radial meander, valley grooves and angular subdivisions.
   radial=c['radius']+(t-.5)*c['span'] + c['span']*(.045*np.sin(5*a+c['phase'])+.027*np.sin(11*a-2*t)+.014*np.cos(21*a+c['phase']*2))
   erosion=.060*np.sin(41*a+8*t+c['phase'])+.028*np.cos(79*a-12*t)+.014*np.sin(137*a+15*t)
   z=max(0.0,c['base']+c['peak']*env[i]*profile*(1+erosion) - (1-profile)*c['base']*.90)
   v.append((float(radial*math.cos(a)),float(radial*math.sin(a)),float(z)))
 for j in range(R-1):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;d=(j+1)*N+i;e=(j+1)*N+(i+1)%N
   faces.extend([(a,d,b),(b,d,e)] if (i+j)%2==0 else [(a,d,e),(a,e,b)])
 me=bpy.data.meshes.new(c['name']+' Mesh');me.from_pydata(v,[],faces);me.update();obj=bpy.data.objects.new(c['name'],me);bpy.context.collection.objects.link(obj);me.materials.append(m)
 uv=me.uv_layers.new(name='Geological azimuth and radial strata UV')
 for poly in me.polygons:
  poly.use_smooth=True
  for l in poly.loop_indices:
   idx=me.loops[l].vertex_index;j,i=divmod(idx,N);u=i/N
   if i==0 and any(me.loops[q].vertex_index%N==N-1 for q in poly.loop_indices):u=1
   uv.data[l].uv=(u,j/(R-1))
 obj['far_background_only']=True;obj['radial_meters']=c['radius'];obj['derived_only_from_original_terrain_parameters']=True
 # Use actual evaluated Blender triangles, not separate procedural mesh. Every
 # face in bake is read from the editable Blender object through depsgraph.
 dep=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update();ev=obj.evaluated_get(dep);mesh=ev.to_mesh();mesh.calc_loop_triangles();start=len(verts)
 V=[tuple(ev.matrix_world @ q.co) for q in mesh.vertices]; T=[tuple(start+i for i in q.vertices) for q in mesh.loop_triangles];verts.extend(V);polys.extend(T);refs.extend([k]*len(T));ev.to_mesh_clear()
 records.append(dict(name=obj.name,vertices=len(V),triangles=len(T),material=m.name,uvLayers=len(me.uv_layers),radialMeters=c['radius'],boundsMeters=[[float(min(p[i] for p in V)) for i in range(3)],[float(max(p[i] for p in V)) for i in range(3)]]))
# Native sun source follows existing map light_environment yaw120 pitch-32
# (incoming direction; light source is opposite horizontal). Separate sun/
# camera objects are editable inspection aids and not issued as game geometry.
light=bpy.data.lights.new('Native directional sun','SUN');light.energy=2.4;light.color=(1,.82,.63);obj=bpy.data.objects.new('Native directional sun',light);bpy.context.collection.objects.link(obj);obj.rotation_euler=Vector(-sun).to_track_quat('-Z','Y').to_euler()
camera_data=bpy.data.cameras.new('Sky cube center');camera=bpy.data.objects.new('Sky cube center',camera_data);bpy.context.collection.objects.link(camera);camera.location=origin;camera_data.lens=18;camera_data.clip_end=16000;bpy.context.scene.camera=camera
world=bpy.data.worlds.new('Atmospheric color source');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.51,.55,1);bpy.context.scene.world=world
bpy.context.scene['native_directional_sun']=list(sun);bpy.context.scene['sky_is_distant_not_playable']=True;bpy.context.scene['bake_recipe']='Native six-face rays from evaluated Blender terrain BVH, original distance haze and directional albedo; no collision.'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'arrakis_r12_far_geology.blend'),compress=True)
# Exact evaluated native-independent Blender source data for reproducibility.
V=np.array(verts,dtype=np.float32);T=np.array(polys,dtype=np.int32);K=np.array(refs,dtype=np.uint8)
np.savez_compressed(out/'evaluated-far-geometry.npz',vertices=V,triangles=T,materials=K)
print('Blender scene',len(V),len(T),flush=True);bvh=BVHTree.FromPolygons(verts,polys,all_triangles=True,epsilon=0.0)
# Camera direction mapping: classic Xash3D sky draw projection and suffix
# order. s increases right on face; t increases upward (TGA top row).
SIZE=512;Q=np.linspace(-1,1,SIZE);s,t=np.meshgrid(Q,Q[::-1]);ones=np.ones_like(s)
face_dirs={'rt':np.stack([ones,-s,t],axis=-1),'lf':np.stack([-ones,s,t],axis=-1),'bk':np.stack([s,ones,t],axis=-1),'ft':np.stack([-s,-ones,t],axis=-1),'up':np.stack([-t,-s,ones],axis=-1),'dn':np.stack([t,-s,-ones],axis=-1)}
# UV-independent direction-space sky gradient. Atmospheric depth from the same
# physical world, no screen overlay. Slight high-altitude dust streaks are
# direction continuous and much weaker than foreground contrast.
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def sky(d):
 elevation=np.arcsin(d[:,2]);az=np.arctan2(d[:,1],d[:,0]);f=smooth((elevation+.035)/.98)
 # Muted dry blue zenith, warm pale mineral horizon, slight lightward warmth.
 zen=np.array([99,139,153],float);horizon=np.array([212,180,139],float);base=horizon+(zen-horizon)*f[:,None]
 light=np.maximum(0,d@sun);base+=np.array([15,10,3])*light[:,None]**5
 dust=.10*np.exp(-((elevation-.12-.022*np.sin(3*az+.2))/.063)**2)+.08*np.exp(-((elevation-.39-.04*np.sin(2*az+1.6))/.035)**2)
 dust*=np.clip(.36+.24*np.sin(az*2+.6)+.40*light,0,1);base=base*(1-dust[:,None])+np.array([224,204,174])*dust[:,None]
 theta=np.arccos(np.clip(d@sun,-1,1));halo=.21*np.exp(-(theta/.21)**2);disc=.84*np.exp(-(theta/.015)**8);q=np.clip(halo+disc,0,1);base=base*(1-q[:,None])+np.array([251,235,191])*q[:,None]
 # Invisible below playable land; match native sandy world at the very low
 # directions, avoiding a cold band along low seam pixels.
 # V3 exact continuous atmosphere at terrain foot / native map boundary.
 # No abrupt color switch at 0 degrees; dusty ground haze interpolates with
 # the same sky field above the horizon. Far sand below horizon is visual
 # only, no artificial close detailed feature suggesting playable land.
 low=smooth((.072-elevation)/.205)
 depth=smooth((-elevation+.02)/.32)
 variation=.9*np.sin(3*az+.5)+.6*np.cos(7*az+.2)+.55*np.sin(9*az+4*elevation)
 sand=np.array([185,157,117])+np.array([-18,-22,-25])*depth[:,None]+variation[:,None]*np.array([1.3,1.1,.8])
 base=base*(1-low[:,None])+sand*low[:,None]
 return np.clip(base,0,255)
# Bake actual Blender BVH world depth/normals into albedo/distance haze. Terrain
# switch at the real geometric hit, not a 2D silhouette mask. At far distance
# contrast decreases and warm rocks turn grey-brown, never entirely opaque.
colors=np.array([[157,102,57],[139,105,73],[119,116,106]],float)
ims={};depths={};counts={};edge_colors={};seams=[]
for face,raw in face_dirs.items():
 d=raw/np.linalg.norm(raw,axis=2,keepdims=True);flat=d.reshape(-1,3);rgb=sky(flat);dist=np.zeros(len(flat),dtype=np.float32);hitN=np.zeros((len(flat),3),dtype=np.float32);hitP=np.zeros_like(hitN);kind=np.full(len(flat),-1,dtype=np.int8)
 start=time.time()
 # Sky above highest possible relief has no terrain intersection, skip BVH.
 candidates=np.flatnonzero((flat[:,2]>-.03)&(flat[:,2]<.50))
 for i in candidates:
  pos,normal,idx,depth=bvh.ray_cast(origin,Vector(flat[i]),16000)
  if idx is not None:
   dist[i]=depth;hitN[i]=normal;hitP[i]=pos;kind[i]=K[idx]
 ix=np.flatnonzero(kind>=0);n=hitN[ix];p=hitP[ix];dep=dist[ix];k=kind[ix]
 # Continuous dry strata and fine geological erosion variation. Warm sunward
 # ridges, cool shaded cuts. Noise uses world coordinates, not face UVs.
 diffuse=np.clip(n@sun,0,1);slope=1-np.clip(n[:,2],0,1);warp=.7*np.sin(.005*p[:,0])+.45*np.cos(.006*p[:,1]);ridge=.50+.50*np.sin(.054*p[:,2]+.0021*p[:,0]+.0014*p[:,1]+warp);fine=.48*np.sin(.023*p[:,0]+.031*p[:,2])*np.cos(.021*p[:,1]-.017*p[:,2])+.23*np.sin(.082*p[:,0]+.057*p[:,1]);layer=np.clip(.80+.27*ridge+.13*fine-.13*slope,.60,1.24)
 shade=.50+.58*diffuse;rock=colors[k]*shade[:,None]*layer[:,None]+np.array([11,10,10]);rock+=np.array([15,11,5])*diffuse[:,None]
 fog=np.clip(.12+.62*(1-np.exp(-(dep-800)/3500)),.12,.78);fog=np.maximum(fog,np.array([.21,.38,.56])[k]);air=np.array([[211,181,143],[190,174,151],[168,170,165]])[k]+np.array([-14,-4,8])*smooth((flat[ix,2]-.02)/.25)[:,None]
 terrain=rock*(1-fog[:,None])+air*fog[:,None]
 # Physically atmospheric light scattering in the distant basin foot;
 # low grazing rays lose the contrast that produced the V2 hard cut.
 # At 0° terrain color equals the continuous directional sky/ground haze,
 # only gradual 0–5.7° contrast emergence, higher silhouette unchanged.
 foot=smooth((np.arcsin(flat[ix,2])+.001)/.100)
 rgb[ix]=rgb[ix]*(1-foot[:,None])+terrain*foot[:,None]
 im=np.rint(np.clip(rgb,0,255)).astype(np.uint8).reshape(SIZE,SIZE,3);dm=dist.reshape(SIZE,SIZE)
 # Exact seam sample equality by shared physical direction. Corners appear
 # three times, each uses the same canonical direction and RGB.
 edge=set([(0,j) for j in range(SIZE)]+[(SIZE-1,j) for j in range(SIZE)]+[(j,0) for j in range(SIZE)]+[(j,SIZE-1) for j in range(SIZE)])
 rawMax=0;paired=0
 for y,x in sorted(edge):
  key=tuple(np.rint(d[y,x]*1e10).astype(np.int64));v=im[y,x].copy()
  if key in edge_colors:
   old=edge_colors[key];rawMax=max(rawMax,int(np.max(np.abs(old.astype(int)-v.astype(int)))));im[y,x]=old;paired+=1
  else:edge_colors[key]=v
 seams.append(dict(face=face,pairedEdgeSamples=paired,preCanonicalMaxRgbDelta=rawMax));ims[face]=im;depths[face]=dm.astype(np.float16)
 counts[face]=dict(terrainPixels=int(len(ix)),byLayer=[int((k==i).sum()) for i in range(3)],terrainDistanceMeters=[round(float(dep.min()),2),round(float(dep.max()),2)] if len(ix) else None)
 print(face,counts[face],f'{time.time()-start:.1f}s',flush=True)
# Independent adjacency audit after canonicalization. Every edge direction must
# be exactly represented 2 times or (corner) 3 times and have identical RGB.
all_edges={}
for face,raw in face_dirs.items():
 d=raw/np.linalg.norm(raw,axis=2,keepdims=True);im=ims[face]
 for y,x in sorted(set([(0,j) for j in range(SIZE)]+[(SIZE-1,j) for j in range(SIZE)]+[(j,0) for j in range(SIZE)]+[(j,SIZE-1) for j in range(SIZE)])):
  key=tuple(np.rint(d[y,x]*1e10).astype(np.int64));all_edges.setdefault(key,[]).append(tuple(int(q) for q in im[y,x]))
assert all(len(a) in (2,3) and len(set(a))==1 for a in all_edges.values());assert sum(len(a)==3 for a in all_edges.values())==8 and sum(len(a)==2 for a in all_edges.values())==12*(SIZE-2)
# TGA via standard uncompressed RGB native format, bottom-up pixel storage.
# No Pillow availability assumed in Blender Python. Native standard 24bit.
import struct
for f,im in ims.items():
 hdr=struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,SIZE,SIZE,24,0);(out/('arrakis'+f+'.tga')).write_bytes(hdr+np.flipud(im)[:,:,::-1].tobytes()+b'\0'*8+b'TRUEVISION-XFILE.\0')
np.savez_compressed(out/'sky-depth-audit.npz',**depths)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=dict(status='original-blender-evaluated-native-direction-sky-bake',farBackgroundNotPlayable=True,engineMappingSource='Official FWGS/xash3d-fwgs f9d4ac2771dbf2405ba94331fc3c5229d71cb291: ref/gl/gl_warp.c and engine/client/ref_common.c classic native sky suffix/direction mapping',objects=records,blenderVersion=bpy.app.version_string,nativeDirectionalSun=sun.tolist(),evaluatedMeshSha256=sha(out/'evaluated-far-geometry.npz'),blendSha256=sha(out/'arrakis_r12_far_geology.blend'),size=SIZE,faceCounts=counts,canonicalSeams=seams,edgePairs=12*(SIZE-2),cornerTriples=8,edgeRgbMaxDifference=0,faces={f:{'sha256':sha(out/('arrakis'+f+'.tga')),'bytes':(out/('arrakis'+f+'.tga')).stat().st_size} for f in ims},noExternalAssets=True)
(out/'sky-bake.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
