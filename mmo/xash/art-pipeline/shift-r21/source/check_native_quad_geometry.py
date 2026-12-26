import sys,json,math,ctypes,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'hive-r20'));from build_authority_lighting import read_scene,BASE
L,v,e,s,ti,names,faces,planes,nodes,leaves,models=read_scene(BASE.read_bytes());root=models[0][9]
def contents(p):
 n=np.full(len(p),root,np.int32)
 for _ in range(200):
  a=np.where(n>=0)[0]
  if not len(a):return leaves[-n-1]
  nn=nodes[n[a]];pl=planes[nn[:,0]];d=np.sum(p[a]*pl[:,:3],axis=1)-pl[:,3];n[a]=np.where(d>=0,nn[:,1],nn[:,2])
 raise RuntimeError('cycle')
so=ctypes.CDLL(str(R.parent/'hive-r20/native_visibility.so'));DP=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS');IP=np.ctypeslib.ndpointer(np.int32,flags='C_CONTIGUOUS');BP=np.ctypeslib.ndpointer(np.uint8,flags='C_CONTIGUOUS');vis=so.visibility;vis.argtypes=[DP,IP,IP,ctypes.c_int,ctypes.c_int,DP,DP,ctypes.c_int,BP];vis.restype=None
x=json.load(open(R/'shaft-source-air.proof.json'));rows={a['id']:a for a in x['rows']};ids=['shift_spot_0','shift_spot_1','shift_spot_2','shift_spot_11','shift_spot_12'];proof=[]
for id in ids:
 a=rows[id];top=np.array(a['top'],np.float32);bot=np.array(a['bottom'],np.float32);u,v=np.array(a['basis'],np.float32);radius0=np.float32(a['topRadius']);radius1=np.float32(a['bottomRadius']);samples=[]
 for i in range(4):
  phi=np.float32(i)*np.float32(.7853981634);n=np.cos(phi)*u+np.sin(phi)*v;A=top-radius0*n;B=top+radius0*n;C=bot+radius1*n;D=bot-radius1*n
  for y in np.linspace(0,1,257,dtype=np.float32):
   left=A+(D-A)*y;right=B+(C-B)*y;samples.extend(left[None,:]+np.linspace(0,1,129,dtype=np.float32)[:,None]*(right-left)[None,:])
 q=np.ascontiguousarray(samples,np.float64);air=contents(q)==-1;out=np.zeros(len(q),np.uint8);vis(planes,nodes,leaves,len(nodes),root,np.ascontiguousarray(a['source'],np.float64),q,len(q),out);assert air.all() and out.all();proof.append(dict(id=id,quads=4,denseNativeFloat32Samples=len(q),allWorldAir=True,allSourceVisible=True,minZ=float(q[:,2].min()),maxZ=float(q[:,2].max())))
(R/'native-quad-geometry.proof.json').write_text(json.dumps(dict(status='PASS',totalSamples=sum(x['denseNativeFloat32Samples'] for x in proof),fixtures=proof),indent=2)+'\n');print(proof)
