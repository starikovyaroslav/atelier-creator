"""Create a new role-specific industrial material using the original MIT UV
atlas as the shader's detail input. Native Studio requires a baked albedo
rather than a ShaderNode graph. The material shader is evaluated by Blender;
original UVs, original body triangles, authored skin and motion are untouched.
Noncombat suit, no licensed game textures or logos."""
import bpy,sys,pathlib,json,hashlib,math
P,O=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:]);O.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1;sc.render.bake.margin=0
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
palettes={
 'm135_body':[(0,(.009,.012,.011)),(.055,(.035,.047,.042)),(.14,(.071,.088,.073)),(.28,(.125,.145,.110)),(.48,(.205,.218,.157)),(.72,(.34,.32,.22)),(1,(.49,.46,.31))],
 'm135_helmet':[(0,(.006,.009,.008)),(.075,(.029,.037,.032)),(.24,(.082,.097,.084)),(.55,(.19,.205,.166)),(1,(.34,.32,.245))],
 'm135_flashlight':[(0,(.009,.009,.009)),(.09,(.032,.031,.026)),(.26,(.10,.067,.043)),(.58,(.24,.165,.075)),(1,(.38,.30,.17))]
}
rows=[]
for name,pal in palettes.items():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 src=P/(name+'.png');img=bpy.data.images.load(str(src.resolve()),check_existing=False)
 w,h=img.size;destination=bpy.data.images.new(name+'_hive_baked',width=w,height=h,alpha=False);destination.colorspace_settings.name='sRGB'
 # One exact UV plane, evaluated only as a material. No camera-dependent
 # recoloring or guessing which pixels belong to model geometry.
 bpy.ops.mesh.primitive_plane_add(size=2);ob=bpy.context.object
 mat=bpy.data.materials.new(name+'_hive_workwear');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
 def node(t):return N.new(t)
 def setin(socket,value):
  if hasattr(value,'is_output'):L.new(value,socket)
  else:socket.default_value=value
 def calc(op,a,b=0):
  n=node('ShaderNodeMath');n.operation=op;setin(n.inputs[0],a);setin(n.inputs[1],b);return n.outputs[0]
 def mix(f,a,b):
  n=node('ShaderNodeMixRGB');setin(n.inputs[0],f);setin(n.inputs[1],a);setin(n.inputs[2],b);return n.outputs[0]
 uv=node('ShaderNodeTexCoord').outputs['UV']
 tex=node('ShaderNodeTexImage');tex.image=img;L.new(uv,tex.inputs['Vector'])
 lum=node('ShaderNodeRGBToBW');L.new(tex.outputs['Color'],lum.inputs['Color']);l=lum.outputs[0]
 ramp=node('ShaderNodeValToRGB');L.new(l,ramp.inputs['Fac']);cr=ramp.color_ramp
 for i,(pos,col) in enumerate(pal):
  e=cr.elements[i] if i<2 else cr.elements.new(pos);e.position=pos;e.color=(*col,1)
 cr.interpolation='LINEAR';color=ramp.outputs[0]
 if name=='m135_body':
  # Keep original fluorescent bars as low-contrast tarnished ochre trim.
  rgb=node('ShaderNodeSeparateColor');L.new(tex.outputs['Color'],rgb.inputs[0])
  r,g,b=rgb.outputs[0],rgb.outputs[1],rgb.outputs[2]
  mask=calc('MULTIPLY',calc('GREATER_THAN',g,.21),calc('GREATER_THAN',calc('SUBTRACT',g,b),.17))
  mask=calc('MULTIPLY',mask,calc('GREATER_THAN',calc('SUBTRACT',g,r),.035))
  ochre=mix(l,(.12,.075,.022,1),(.44,.32,.11,1));color=mix(mask,color,ochre)
  # Original badges are replaced in their actual shoulder UV islands by
  # unique rectangular work-guild plaques, dark red field and a brass cog.
  xy=node('ShaderNodeSeparateXYZ');L.new(uv,xy.inputs[0]);u,v=xy.outputs[0],xy.outputs[1]
  for cx,cy in [(70/512,1-314/512),(438/512,1-314/512)]:
   dx=calc('SUBTRACT',u,cx);dy=calc('SUBTRACT',v,cy)
   ax=calc('ABSOLUTE',dx);ay=calc('ABSOLUTE',dy)
   plate=calc('MULTIPLY',calc('LESS_THAN',ax,.031),calc('LESS_THAN',ay,.035))
   inset=calc('MULTIPLY',calc('LESS_THAN',ax,.026),calc('LESS_THAN',ay,.030))
   color=mix(plate,color,(.26,.16,.048,1));color=mix(inset,color,(.075,.012,.015,1))
   rr=calc('SQRT',calc('ADD',calc('MULTIPLY',dx,dx),calc('MULTIPLY',dy,dy)))
   ring=calc('MULTIPLY',calc('LESS_THAN',rr,.018),calc('GREATER_THAN',rr,.011))
   theta=calc('ARCTAN2',dy,dx)
   tooth=calc('MULTIPLY',calc('GREATER_THAN',calc('COSINE',calc('MULTIPLY',theta,8)),.4),calc('MULTIPLY',calc('LESS_THAN',rr,.022),calc('GREATER_THAN',rr,.016)))
   sign=calc('MAXIMUM',ring,tooth);sign=calc('MAXIMUM',sign,calc('LESS_THAN',rr,.005))
   color=mix(sign,color,(.53,.36,.115,1))
 out=node('ShaderNodeOutputMaterial');em=node('ShaderNodeEmission');L.new(color,em.inputs['Color']);L.new(em.outputs[0],out.inputs['Surface'])
 target=node('ShaderNodeTexImage');target.image=destination;N.active=target;ob.data.materials.append(mat)
 bpy.ops.object.bake(type='EMIT')
 target_path=O/(name+'.png');destination.filepath_raw=str(target_path.resolve());destination.file_format='PNG';destination.save()
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 rows.append(dict(material=name,source=src.name,sourceSHA=sha(src),derivedSHA=sha(target_path),size=[w,h],method='Blender material emission bake using original UV detail'))
print(json.dumps(rows,indent=2));(O/'material-variant.json').write_text(json.dumps(dict(status='baked-albedo-material-pass',style='Hive industrial maintenance worker: slate olive workwear, restrained ochre trim, original guild plaques, worn metal helmet',license='Source MIT, original new shader/decals',unchanged=['m135_head','m135_mask','m135_opacity'],materials=rows),indent=2)+'\n')
