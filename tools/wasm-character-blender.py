"""Run in Blender's background Python; reduce the exported model to GoldSrc limits."""
import bpy,json,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]; src=root/'wasm-lab/source'
doc=json.loads((src/'character.json').read_text()); parts=doc['parts']
ymin=min(v[1] for v in parts[0]['vertices']); ymax=max(v[1] for v in parts[0]['vertices']); scale=72/(ymax-ymin)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
out=['version 1','nodes','0 "root" -1','end','skeleton','time 0','0 0 0 0 0 0 0','end','triangles']
for p,limit in zip(parts,[1450,400,120]):
    v=p['vertices']; faces=[p['indices'][i:i+3] for i in range(0,len(p['indices']),3)]
    mesh=bpy.data.meshes.new(p['texture']); mesh.from_pydata([(a[2]*scale,a[0]*scale,(a[1]-ymin)*scale) for a in v],[],faces);mesh.update()
    uvl=mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            vi=mesh.loops[loop].vertex_index; uvl.data[loop].uv=p['uv'][vi*2:vi*2+2]
    obj=bpy.data.objects.new(p['texture'],mesh);bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0001);bpy.ops.object.mode_set(mode='OBJECT')
    mod=obj.modifiers.new('GoldSrc polygon budget','DECIMATE');mod.ratio=min(1,limit/max(1,len(mesh.polygons)))
    bpy.ops.object.modifier_apply(modifier=mod.name); mesh=obj.data;mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        out.append(p['texture']+'.bmp')
        for li in tri.loops:
            vi=mesh.loops[li].vertex_index;co=mesh.vertices[vi].co; n=mesh.vertices[vi].normal;uv=mesh.uv_layers.active.data[li].uv
            out.append('0 '+' '.join(f'{float(x):.6f}' for x in (*co,*n,*uv)))
    print(p['texture'],len(mesh.vertices),len(mesh.loop_triangles));obj.select_set(False)
out.append('end')
(src/'atelier_statue.smd').write_text('\n'.join(out)+'\n')
(src/'idle.smd').write_text('version 1\nnodes\n0 "root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\ntime 1\n0 0 0 0 0 0 0\nend\n')
(src/'atelier_statue.qc').write_text('$modelname "atelier_statue.mdl"\n$cd "."\n$cdtexture "."\n$body "statue" "atelier_statue"\n$sequence "idle" "idle" loop fps 1\n')
