import bpy,sys,json,numpy as np
from pathlib import Path
R=Path(sys.argv[sys.argv.index('--')+1]).resolve()
def record(path):
 bpy.ops.wm.open_mainfile(filepath=str(path));out={}
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  m=o.data
  verts=[tuple(round(float(x),7) for x in v.co) for v in m.vertices]
  faces=[(tuple(sorted(verts[i] for i in f.vertices)),f.material_index,tuple(round(float(x),6) for x in f.normal)) for f in m.polygons]
  out[o.name]={'vertices':sorted(verts),'faces':sorted(faces),'surfaceMaterial':sorted((p,m) for p,m,_ in faces)}
 return out
A=record(R/'kit-v1-winding-hold/authority-axis.blend');B=record(R/'kit/authority-axis.blend');assert set(A)==set(B);geometry=[k for k in A if A[k]['vertices']!=B[k]['vertices']];face_material=[k for k in A if A[k]['surfaceMaterial']!=B[k]['surfaceMaterial']];normals=[k for k in A if A[k]['faces']!=B[k]['faces']]
assert not geometry and not face_material and set(normals)=={'Cast voussoir 14146','Cast voussoir 14225'},(geometry,face_material,normals)
proof=dict(status='PASS',objects=len(A),geometryPointSetsExact=True,facePhysicalMaterialExact=True,changedNormals=normals,allOtherObjectFacesExact=True);(R/'kit/authority-winding-delta.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
