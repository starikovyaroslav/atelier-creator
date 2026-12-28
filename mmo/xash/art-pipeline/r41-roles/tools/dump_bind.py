import bpy,numpy as np,sys,json
from pathlib import Path
R=Path(sys.argv[sys.argv.index('--')+1]);kind=sys.argv[-1];assert __import__('hashlib').sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=={'raven':'4378af1e590db78442b2d3fdf2f2ae7bbd244c2656966925e10f819b1e861d4f','sigma':'2780c41617b28e26f0b90dce484b4e8045cf015684622b073fb5a81bb041d979'}[kind];OUT=R/'work'/kind;OUT.mkdir(parents=True,exist_ok=True)
m=next(o for o in bpy.context.scene.objects if o.type=='MESH');arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');assert len(arm.data.bones)==80 and m.matrix_world.is_identity
me=m.data;me.calc_loop_triangles();V=np.array([v.co[:] for v in me.vertices]);T=np.array([t.vertices[:] for t in me.loop_triangles]);L=np.array([t.loops[:] for t in me.loop_triangles]);M=np.array([t.material_index for t in me.loop_triangles]);UV=np.array([x.uv[:] for x in me.uv_layers.active.data]);N=np.array([x.vector[:] for x in me.corner_normals]);W=np.zeros((len(V),len(m.vertex_groups)));names=[g.name for g in m.vertex_groups]
for v in me.vertices:
 for w in v.groups:W[v.index,w.group]=w.weight
np.savez(OUT/'bind.npz',V=V,T=T,L=L,M=M,UV=UV,N=N,W=W,groups=np.array(names),materials=np.array([x.name for x in me.materials]))
images={}
for mat in me.materials:
 node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');im=node.image;assert im.packed_file;f=OUT/(mat.name+'.png');f.write_bytes(bytes(im.packed_file.data));images[mat.name]=str(f.name)
print(json.dumps(dict(role=kind,vertices=len(V),triangles=len(T),materials=[x.name for x in me.materials],images=images,source=bpy.data.filepath,armature=arm.name,bones=len(arm.data.bones))))
