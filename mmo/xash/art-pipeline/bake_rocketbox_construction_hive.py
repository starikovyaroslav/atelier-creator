"""Role-specific industrial surface treatment for original MIT Construction_Male_04.
Material graph uses original atlas as its detail field; preserve skin, seams,
fabric folds, buckle shapes and tool geometry. The output is a native-compatible
albedo bake, not external copyrighted game textures.
"""
import bpy,sys,pathlib,json,hashlib
P,O=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:]);O.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1;sc.render.bake.margin=0
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
palettes={
 'm103_body':[(0,(.009,.008,.007)),(.08,(.047,.042,.033)),(.24,(.15,.13,.099)),(.50,(.29,.265,.205)),(1,(.54,.50,.40))],
 'm103_helmet':[(0,(.009,.009,.009)),(.08,(.034,.029,.024)),(.28,(.10,.075,.039)),(.55,(.22,.16,.075)),(1,(.43,.34,.19))],
 'm103_tools':[(0,(.006,.007,.008)),(.095,(.040,.038,.033)),(.28,(.12,.088,.055)),(.57,(.24,.19,.12)),(1,(.45,.38,.25))]
}
rows=[]
for name,pal in palettes.items():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 src=P/(name+'.png');img=bpy.data.images.load(str(src.resolve()),check_existing=False)
 w,h=img.size;dest=bpy.data.images.new(name+'_hive_baked',width=w,height=h,alpha=False);dest.colorspace_settings.name='sRGB'
 bpy.ops.mesh.primitive_plane_add(size=2);ob=bpy.context.object
 mat=bpy.data.materials.new(name+'_hive_labourer');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
 def node(t):return N.new(t)
 def setin(socket,value):
  if hasattr(value,'is_output'):L.new(value,socket)
  else:socket.default_value=value
 def calc(op,a,b=0):
  n=node('ShaderNodeMath');n.operation=op;setin(n.inputs[0],a);setin(n.inputs[1],b);return n.outputs[0]
 def mix(f,a,b):
  n=node('ShaderNodeMixRGB');setin(n.inputs[0],f);setin(n.inputs[1],a);setin(n.inputs[2],b);return n.outputs[0]
 def ramp(value,palette):
  n=node('ShaderNodeValToRGB');L.new(value,n.inputs['Fac']);r=n.color_ramp
  for i,(pos,col) in enumerate(palette):
   e=r.elements[i] if i<2 else r.elements.new(pos);e.position=pos;e.color=(*col,1)
  r.interpolation='LINEAR';return n.outputs[0]
 uv=node('ShaderNodeTexCoord').outputs['UV'];tex=node('ShaderNodeTexImage');tex.image=img;L.new(uv,tex.inputs['Vector']);raw=tex.outputs['Color']
 lum=node('ShaderNodeRGBToBW');L.new(raw,lum.inputs['Color']);l=lum.outputs[0]
 color=ramp(l,pal)
 if name=='m103_body':
  # Original blue overalls become oxblood-dyed canvas, shirts remain aged
  # flax; exposed forearm/hand UV islands retain their original texture.
  rgb=node('ShaderNodeSeparateColor');L.new(raw,rgb.inputs[0]);r,g,b=rgb.outputs[0],rgb.outputs[1],rgb.outputs[2]
  blue=calc('MULTIPLY',calc('GREATER_THAN',calc('SUBTRACT',b,r),.025),calc('GREATER_THAN',calc('SUBTRACT',b,g),.012))
  overalls=ramp(l,[(0,(.008,.005,.006)),(.035,(.036,.013,.012)),(.09,(.10,.033,.024)),(.20,(.21,.076,.048)),(.5,(.39,.17,.10)),(1,(.52,.27,.15))])
  color=mix(blue,color,overalls)
  xy=node('ShaderNodeSeparateXYZ');L.new(uv,xy.inputs[0]);u,v=xy.outputs[0],xy.outputs[1]
  sides=calc('MAXIMUM',calc('LESS_THAN',u,.264),calc('GREATER_THAN',u,.736))
  skinUV=calc('MULTIPLY',sides,calc('LESS_THAN',v,.405))
  color=mix(skinUV,color,raw)
  # Small brass shift tab centered above the actual front bib pocket.
  # Geometry and tools remain from the authorized workwear model.
  dx=calc('ABSOLUTE',calc('SUBTRACT',u,.50));dy=calc('ABSOLUTE',calc('SUBTRACT',v,1-322/512))
  plate=calc('MULTIPLY',calc('LESS_THAN',dx,.035),calc('LESS_THAN',dy,.017))
  inner=calc('MULTIPLY',calc('LESS_THAN',dx,.029),calc('LESS_THAN',dy,.012))
  color=mix(plate,color,(.33,.23,.09,1));color=mix(inner,color,(.09,.033,.024,1))
  stripe=calc('MULTIPLY',calc('LESS_THAN',dx,.004),calc('LESS_THAN',dy,.010))
  color=mix(stripe,color,(.56,.40,.12,1))
 out=node('ShaderNodeOutputMaterial');em=node('ShaderNodeEmission');L.new(color,em.inputs['Color']);L.new(em.outputs[0],out.inputs['Surface'])
 target=node('ShaderNodeTexImage');target.image=dest;N.active=target;ob.data.materials.append(mat)
 bpy.ops.object.bake(type='EMIT');target_path=O/(name+'.png');dest.filepath_raw=str(target_path.resolve());dest.file_format='PNG';dest.save()
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 rows.append(dict(material=name,source=src.name,sourceSHA=sha(src),derivedSHA=sha(target_path),size=[w,h],method='Original UV-detail material graph baked to native albedo'))
(O/'material-variant.json').write_text(json.dumps(dict(status='baked-albedo-material-pass',style='Ivo: muted oxblood workwear, flax shirt, aged bronze helmet, leather tools and original brass shift plaque',license='MIT source; original new shader and plaque',unchanged=['m103_head'],materials=rows),indent=2)+'\n')
print(json.dumps(rows,indent=2))
