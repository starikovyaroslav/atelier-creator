"""Native MDL palette/mesh-only Blender comparison, not game. Same exact camera/source poses."""
from pathlib import Path
import bpy, numpy as np, struct,json,math,sys
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];W=R.parent;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.samples=3;S.cycles.use_denoising=False;S.cycles.max_bounces=1;S.cycles.use_adaptive_sampling=False;S.render.resolution_x=1080;S.render.resolution_y=720;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.view_settings.view_transform='AgX';S.view_settings.exposure=.15
S.world=bpy.data.worlds.new('Clerestory');S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.48,.61,.68,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.7
ld=bpy.data.lights.new('Lab key','SUN');ld.energy=3.1;ld.color=(1,.89,.74);ld.angle=.15;ls=bpy.data.objects.new('Lab key',ld);S.collection.objects.link(ls);ls.rotation_euler=(math.radians(28),math.radians(-28),math.radians(-33))
# Native palette decoded into image, not retextured or PBR-exaggerated.
def native(path,label):
 b=path.read_bytes();I=lambda x:struct.unpack_from('<i',b,x)[0];tex=[]
 for j in range(I(180)):
  t=I(184)+80*j;fl,w,h,o=struct.unpack_from('<4i',b,t+64);p=np.frombuffer(b,'u1',768,o+w*h).reshape(256,3);a=p[np.frombuffer(b,'u1',w*h,o).reshape(h,w)][::-1]/255.;rgba=np.concatenate([a,np.ones((h,w,1))],2).astype(np.float32);im=bpy.data.images.new(label+' texture '+str(j),width=w,height=h);im.colorspace_settings.name='sRGB';im.pixels.foreach_set(rgba.reshape(-1));im.update();m=bpy.data.materials.new(label+' material '+str(j));m.use_nodes=True;nt=m.node_tree;nd=nt.nodes.new('ShaderNodeTexImage');nd.image=im;nd.interpolation='Linear';bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.83;nt.links.new(nd.outputs['Color'],bs.inputs['Base Color']);tex.append((w,h,m))
 p=[];n=[];uv=[];mi=[]
 for k in range(I(204)):
  m=I(I(208)+76*k+72);nv=I(m+80);v=np.frombuffer(b,'<f4',nv*3,I(m+88)).reshape(-1,3)/36;no=np.frombuffer(b,'<f4',nv*3,I(m+100)).reshape(-1,3)
  for j in range(I(m+72)):
   h=I(m+76)+20*j;nt,o,ti=I(h),I(h+4),I(h+8);w,hh,_=tex[ti];tabs=[]
   while True:
    ct=struct.unpack_from('<h',b,o)[0];o+=2
    if not ct:break
    arr=np.frombuffer(b,'<i2',abs(ct)*4,o).reshape(-1,4);o+=abs(ct)*8
    for l in range(2,len(arr)):
     tabs.append(arr[[0,l-1,l] if ct<0 else [l-2,l-1,l] if not l%2 else [l-1,l-2,l]])
   assert len(tabs)==nt
   a=np.array(tabs)[:,::-1];p.extend(v[a[:,:,0]].reshape(-1,3));n.extend(no[a[:,:,1]].reshape(-1,3));uv.extend([[float(x)/w,1-float(y)/hh] for x,y in a[:,:,2:4].reshape(-1,2)]);mi.extend([ti]*nt)
 d=bpy.data.meshes.new(label);d.from_pydata(p,[],np.arange(len(p)).reshape(-1,3).tolist());d.update();d.materials.clear();[d.materials.append(m) for _,_,m in tex];layer=d.uv_layers.new();layer.data.foreach_set('uv',np.array(uv).reshape(-1));
 for j,f in enumerate(d.polygons):f.material_index=mi[j];f.use_smooth=True
 d.normals_split_custom_set(np.array(n).tolist());return d
D=Path(sys.argv[sys.argv.index('--')+1]);B=D/'xash/worlds/hive/epilogue'
# Use real palette and UVs. Avoid indirect occlusion artefacts from unmodelled sky.
def place(mesh,xyz):
 o=bpy.data.objects.new(mesh.name,mesh);S.collection.objects.link(o);o.location=xyz;return o
for name,data in json.load(open('work/world.json')).items():
 p=[];u=[];f=[]
 for q,v in data:
  f.append(list(range(len(p),len(p)+len(q))));p+=q;u+=v
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(p,[],f);mesh.update();layer=mesh.uv_layers.new();layer.data.foreach_set('uv',np.array(u).ravel())
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str((R/'work'/(name+'.png')).resolve()));bs=nt.nodes.get('Principled BSDF');nt.links.new(tex.outputs['Color'],bs.inputs[0]);bs.inputs['Roughness'].default_value=.94
 mesh.materials.append(m);place(mesh,(0,0,0))
def station(e,folder):
 return place(native(folder/e["file"],e["id"]),Vector(e["anchorNative"])/36)
added=[];boards=[]
for e in json.load(open('native/manifest.json'))['models']:
 added.append((station(e,R/'native'),e['verdict']))
for e in json.load(open(B/'hero/manifest.json'))['entries']:
 x,z,y=e['anchor'];boards.append((place(native(B/'hero'/e['file'],e['id']),(x,-y,z)),e['condition']))
for name,sites in [('atrium_banner',[(-12,22.2,7.5,0),(12,22.2,7.5,0)]),('atrium_lantern',[(x,y,3.8,90 if x<0 else 270) for x in [-15,15] for y in [15,5,-5]])]:
 mesh=native(D/'xash/atrium/decor'/(name+'.mdl'),name)
 for x,y,z,a in sites:
  obj=place(mesh,(x,y,z));obj.rotation_euler.z=math.radians(a)
cam=bpy.data.cameras.new('After shift');o=place(cam,(0,-20,1.78));S.camera=o;cam.clip_end=100;cam.lens=18/math.tan(math.radians(44))
for m in bpy.data.materials:
 if not m.use_nodes:continue
 nt=m.node_tree;tex=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
 if tex is None:continue
 def vec(op,a,b):
  n=nt.nodes.new('ShaderNodeVectorMath');n.operation=op
  for i,v in enumerate((a,b)):
   if isinstance(v,(tuple,list)):n.inputs[i].default_value=v
   else:nt.links.new(v,n.inputs[i])
  return n.outputs[1 if op in ('DOT_PRODUCT','DISTANCE') else 0]
 geo=nt.nodes.new('ShaderNodeNewGeometry');dt=vec('DOT_PRODUCT',geo.outputs['Normal'],(-.35,-.28,.81))
 col=(4.8,4.1,2.15) if m.name=='AT_LIGHT' else (2.3,3.1,3.4) if m.name=='AT_COOL' else (.29,.3,.31) if m.name.startswith('AT_') else (.71,.72,.76)
 val=vec('ADD',col,vec('MULTIPLY',dt,(.19,.21,.25)))
 for x,y,z,r,g,b,rad in [(0,-11,5,199,182,141,300),(-14,-5,3,240,165,88,220),(14,5,3,238,172,100,220),(0,20,5,134,192,215,320)]:
  di=vec('DISTANCE',geo.outputs['Position'],(x,y,z))
  n=nt.nodes.new('ShaderNodeMapRange');n.clamp=True;nt.links.new(di,n.inputs[0]);n.inputs[2].default_value=rad/36;n.inputs[3].default_value=1;n.inputs[4].default_value=0
  val=vec('ADD',val,vec('MULTIPLY',n.outputs[0],(r/440,g/440,b/440)))
 em=nt.nodes.new('ShaderNodeEmission');nt.links.new(vec('MULTIPLY',tex.outputs[0],val),em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
shots={'entry':((0,-20,1.78),(0,20,1.78)),'intro':((0,-16,5),(0,22,5)),'ivo':((0,-18,3),(-12,0,1.4)),'vista':((0,17.2,1.78),(0,23.1,4.2)),'court':((0,0,1.78),(0,22,6)),'street':((-7,-10,1.78),(-15,-4,3.65)),'board':((0,-11.8,1.78),(0,19,3.8)),'seal':((-8,0,1.78),(-8,7,5.25))}
keys=sys.argv[sys.argv.index('--')+2:] or shots.keys()
for key in keys:
 eye,t=shots[key];o.location=eye;o.rotation_euler=(Vector(t)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 for v in (['before','order','compromise','residents'] if key in ('entry','court','seal') else ['before','compromise']):
  for ob,tag in added:ob.hide_render=v=='before' or (tag!=None and tag!=v)
  for ob,tag in boards:ob.hide_render=tag!=('compromise' if v=='before' else v)
  S.render.filepath=str(R/'proof'/(key+'-'+v+'.png'));bpy.ops.render.render(write_still=True)
