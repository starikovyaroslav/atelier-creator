"""Original MIT Medical_Female_01 becomes a ration sanitation worker using a role-specific
Blender material graph. Preserve face, hair, eyes, hands, body UV, skin and mesh.
Only the body fabric and footwear receive authored colors and small brass permit; face and opacity hair remain exact.
"""
import bpy,sys,pathlib,json,hashlib
P,O=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:]);O.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1;sc.render.bake.margin=0
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
rows=[]
for name in ['f152_body']:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 src=P/(name+'.png');img=bpy.data.images.load(str(src.resolve()),check_existing=False)
 w,h=img.size;dest=bpy.data.images.new(name+'_hive_baked',width=w,height=h,alpha=False);dest.colorspace_settings.name='sRGB'
 bpy.ops.mesh.primitive_plane_add(size=2);ob=bpy.context.object
 mat=bpy.data.materials.new(name+'_hive_ration');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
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
 xy=node('ShaderNodeSeparateXYZ');L.new(uv,xy.inputs[0]);u,v=xy.outputs[0],xy.outputs[1]
 linen=ramp(l,[(0,(.006,.007,.008)),(.055,(.032,.030,.026)),(.22,(.12,.105,.08)),(.55,(.29,.256,.195)),(1,(.53,.47,.36))])
 moss=ramp(l,[(0,(.006,.008,.007)),(.08,(.025,.035,.024)),(.28,(.07,.10,.060)),(.55,(.15,.20,.12)),(1,(.30,.35,.23))])
 # The original atlas has a central scrub tunic, side lower trouser
 # islands, separate shoe islands and exposed arm/hand skin. Preserve
 # exact original fold/luminance detail and skin hues.
 charcoal=ramp(l,[(0,(.004,.005,.004)),(.20,(.020,.024,.020)),(.60,(.064,.075,.061)),(1,(.13,.14,.12))])
 leather=ramp(l,[(0,(.003,.003,.003)),(.20,(.014,.011,.009)),(.60,(.042,.035,.026)),(1,(.09,.075,.055))])
 trousers=calc('MULTIPLY',calc('MAXIMUM',calc('LESS_THAN',u,.33),calc('GREATER_THAN',u,.67)),calc('LESS_THAN',v,.40))
 shoes=calc('MULTIPLY',calc('GREATER_THAN',v,.74),calc('MAXIMUM',calc('MULTIPLY',calc('GREATER_THAN',u,.20),calc('LESS_THAN',u,.34)),calc('MULTIPLY',calc('GREATER_THAN',u,.66),calc('LESS_THAN',u,.80))))
 color=mix(trousers,moss,charcoal);color=mix(shoes,color,leather)
 rgb=node('ShaderNodeSeparateColor');L.new(raw,rgb.inputs[0]);r,g,b=rgb.outputs[0],rgb.outputs[1],rgb.outputs[2]
 # UV-aware skin selection: original exposed arms/hands occupy side
 # islands and neck occupies a tiny central island. Color-only masking
 # falsely retained white folds in the initial bake; reject that.
 outer=calc('MAXIMUM',calc('LESS_THAN',u,.30),calc('GREATER_THAN',u,.70))
 arms=calc('MULTIPLY',outer,calc('GREATER_THAN',v,.47))
 neck=calc('MULTIPLY',calc('MULTIPLY',calc('GREATER_THAN',u,.46),calc('LESS_THAN',u,.54)),calc('MULTIPLY',calc('GREATER_THAN',v,.50),calc('LESS_THAN',v,.56)))
 skinArea=calc('MAXIMUM',arms,neck)
 skin=calc('MULTIPLY',skinArea,calc('MULTIPLY',calc('GREATER_THAN',calc('SUBTRACT',r,g),.075),calc('GREATER_THAN',calc('SUBTRACT',g,b),.035)))
 inner=calc('MULTIPLY',calc('GREATER_THAN',calc('SUBTRACT',b,r),.025),calc('GREATER_THAN',u,.46));inner=calc('MULTIPLY',inner,calc('LESS_THAN',u,.54))
 color=mix(inner,color,linen);color=mix(skin,color,raw)
 # Actual front tunic chest pocket, small stamped brass ration tag.
 dx=calc('ABSOLUTE',calc('SUBTRACT',u,.618));dy=calc('ABSOLUTE',calc('SUBTRACT',v,.49))
 plate=calc('MULTIPLY',calc('LESS_THAN',dx,.025),calc('LESS_THAN',dy,.017))
 inset=calc('MULTIPLY',calc('LESS_THAN',dx,.020),calc('LESS_THAN',dy,.012))
 color=mix(plate,color,(.28,.19,.075,1));color=mix(inset,color,(.065,.082,.043,1))
 stripe=calc('MULTIPLY',calc('LESS_THAN',dx,.004),calc('LESS_THAN',dy,.010))
 color=mix(stripe,color,(.54,.40,.16,1))
 out=node('ShaderNodeOutputMaterial');em=node('ShaderNodeEmission');L.new(color,em.inputs['Color']);L.new(em.outputs[0],out.inputs['Surface'])
 target=node('ShaderNodeTexImage');target.image=dest;N.active=target;ob.data.materials.append(mat)
 bpy.ops.object.bake(type='EMIT');target_path=O/(name+'.png');dest.filepath_raw=str(target_path.resolve());dest.file_format='PNG';dest.save()
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 rows.append(dict(material=name,source=src.name,sourceSHA=sha(src),derivedSHA=sha(target_path),size=[w,h],method='Original UV-detail material graph; skin and facial island preservation'))
(O/'material-variant.json').write_text(json.dumps(dict(status='baked-albedo-material-pass',style='Ration sanitation keeper: fitted mottled moss work tunic, linen shirt, charcoal trousers, dark service shoes and brass tally tab',unchanged=['f152_head','f152_opacity'],license='MIT source; original new surface material',materials=rows),indent=2)+'\n')
print(json.dumps(rows,indent=2))
