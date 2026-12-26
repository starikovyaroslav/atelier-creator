import sys,json,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from audit_native_skin import Mdl
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out,fn=map(Path,sys.argv[sys.argv.index('--')+1:]);m=Mdl(fn)
plate=next(i for i,x in enumerate(m.parts) if 'registrar_brass' in x['name']);body=next(i for i,x in enumerate(m.parts) if 'm005_body' in x['name']);rows=[]
for k in [0,1,3,11,12,13]:
 seq=m.seqs[k];worst=0;at=0
 for t in np.arange(0,seq['frames']-1+.001,.5):
  v=m.skin(m.globals(m.values(seq,t)));tree=BVHTree.FromPolygons([Vector(q/36) for q in v[body]],m.parts[body]['tri'].tolist(),all_triangles=True);d=max(tree.find_nearest(Vector(q/36))[3] for q in v[plate])
  if d>worst:worst=d;at=float(t)
 rows.append({'sequence':k,'name':seq['name'],'maxDistanceToOriginalAnimatedBodyM':worst,'frame':at})
 print(rows[-1],flush=True)
out.write_text(json.dumps({'status':'pass' if max(x['maxDistanceToOriginalAnimatedBodyM'] for x in rows)<.025 else 'hold','rows':rows},indent=2)+'\n')
assert max(x['maxDistanceToOriginalAnimatedBodyM'] for x in rows)<.025
