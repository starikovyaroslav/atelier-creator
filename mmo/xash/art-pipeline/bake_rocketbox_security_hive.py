"""Noncombat gate steward from original MIT Security_Male_01, using Blender
albedo material bake. Retain body/skin and original equipment geometry;
replace modern generic shoulder emblems with original Hive-style gate marks.
"""
import bpy,sys,pathlib,json,hashlib
P,O=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:]);O.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1;sc.render.bake.margin=0
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
rows=[]
for name in ['m171_body','m171_equipment']:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 src=P/(name+'.png');img=bpy.data.images.load(str(src.resolve()),check_existing=False)
 w,h=img.size;dest=bpy.data.images.new(name+'_hive_baked',width=w,height=h,alpha=False);dest.colorspace_settings.name='sRGB'
 bpy.ops.mesh.primitive_plane_add(size=2);ob=bpy.context.object
 mat=bpy.data.materials.new(name+'_hive_gate');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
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
 palettes={'m171_body':[(0,(.005,.007,.009)),(.035,(.025,.036,.043)),(.10,(.067,.095,.105)),(.23,(.14,.18,.18)),(.55,(.29,.34,.31)),(1,(.47,.52,.45))],
 'm171_equipment':[(0,(.005,.006,.007)),(.045,(.022,.028,.030)),(.13,(.065,.070,.062)),(.40,(.21,.17,.10)),(1,(.44,.36,.19))]}
 color=ramp(l,palettes[name])
 if name=='m171_body':
  rgb=node('ShaderNodeSeparateColor');L.new(raw,rgb.inputs[0]);r,g,b=rgb.outputs[0],rgb.outputs[1],rgb.outputs[2]
  skin=calc('MULTIPLY',calc('GREATER_THAN',calc('SUBTRACT',r,g),.035),calc('GREATER_THAN',calc('SUBTRACT',g,b),.016))
  color=mix(skin,color,raw)
  xy=node('ShaderNodeSeparateXYZ');L.new(uv,xy.inputs[0]);u,v=xy.outputs[0],xy.outputs[1]
  # Original circular security patches on actual shoulder UVs.
  for cx,cy in [(80/512,1-268/512),(438/512,1-268/512)]:
   dx=calc('SUBTRACT',u,cx);dy=calc('SUBTRACT',v,cy)
   rr=calc('SQRT',calc('ADD',calc('MULTIPLY',dx,dx),calc('MULTIPLY',dy,dy)))
   plate=calc('LESS_THAN',rr,.031);inner=calc('LESS_THAN',rr,.026)
   color=mix(plate,color,(.32,.22,.076,1));color=mix(inner,color,(.06,.025,.023,1))
   ax=calc('ABSOLUTE',dx);ay=calc('ABSOLUTE',dy)
   stem=calc('MULTIPLY',calc('LESS_THAN',ax,.0045),calc('LESS_THAN',ay,.017))
   cross=calc('MULTIPLY',calc('LESS_THAN',ax,.015),calc('LESS_THAN',calc('ABSOLUTE',calc('SUBTRACT',dy,.006)),.003))
   color=mix(calc('MAXIMUM',stem,cross),color,(.56,.40,.14,1))
  # Modern nameplate replaced by a simple original brass work marker.
  dx=calc('ABSOLUTE',calc('SUBTRACT',u,286/512));dy=calc('ABSOLUTE',calc('SUBTRACT',v,1-236/512))
  plate=calc('MULTIPLY',calc('LESS_THAN',dx,.025),calc('LESS_THAN',dy,.009))
  color=mix(plate,color,(.35,.25,.10,1))
 out=node('ShaderNodeOutputMaterial');em=node('ShaderNodeEmission');L.new(color,em.inputs['Color']);L.new(em.outputs[0],out.inputs['Surface'])
 target=node('ShaderNodeTexImage');target.image=dest;N.active=target;ob.data.materials.append(mat)
 bpy.ops.object.bake(type='EMIT');target_path=O/(name+'.png');dest.filepath_raw=str(target_path.resolve());dest.file_format='PNG';dest.save()
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 rows.append(dict(material=name,source=src.name,sourceSHA=sha(src),derivedSHA=sha(target_path),size=[w,h],method='Original UV-detail material graph; skin retained, shoulder badge original'))
(O/'material-variant.json').write_text(json.dumps(dict(status='baked-albedo-material-pass',style='Gate steward: slate-blue uniform, tarnished metal fittings, newly authored brass and oxblood gate badges',license='MIT source; original surface material',unchanged=['m171_head'],materials=rows),indent=2)+'\n')
print(json.dumps(rows,indent=2))
