"""Read-only authority fixture beam volume audit against exact native world BSP.
No mesh or gameplay entity is created. Rays are current source light targets.
"""
import sys,json,re,math,ctypes,numpy as np,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'hive-r20'));from build_authority_lighting import read_scene,BASE
b=BASE.read_bytes();L,v,e,s,ti,names,faces,planes,nodes,leaves,models=read_scene(b);root=models[0][9];H=lambda b:hashlib.sha256(b).hexdigest()
ents=[dict(re.findall(r'"([^"\n]+)"\s+"([^"\n]*)"',x)) for x in re.findall(r'\{([^}]*)\}',L[0].decode('latin1'))];targets={x.get('targetname'):x.get('origin') for x in ents if x.get('targetname')};spots={x['target']:x for x in ents if x.get('classname')=='light_spot'}
def contents(p):
 p=np.asarray(p);n=np.full(len(p),root,dtype=np.int32)
 for _ in range(200):
  a=np.where(n>=0)[0]
  if not len(a):return leaves[-n-1]
  nn=nodes[n[a]];plane=planes[nn[:,0]];d=np.sum(p[a]*plane[:,:3],axis=1)-plane[:,3];n[a]=np.where(d>=0,nn[:,1],nn[:,2])
 raise RuntimeError('BSP cycle')
so=ctypes.CDLL(str(R.parent/'hive-r20/native_visibility.so'));DP=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS');IP=np.ctypeslib.ndpointer(np.int32,flags='C_CONTIGUOUS');BP=np.ctypeslib.ndpointer(np.uint8,flags='C_CONTIGUOUS');vis=so.visibility;vis.argtypes=[DP,IP,IP,ctypes.c_int,ctypes.c_int,DP,DP,ctypes.c_int,BP];vis.restype=None

def clear(p,q):
 q=np.ascontiguousarray(q,float);out=np.zeros(len(q),np.uint8);vis(planes,nodes,leaves,len(nodes),root,np.ascontiguousarray(p,float),q,len(q),out);return out.astype(bool)
stations=json.load(open(R.parent/'hive-r18/actual-r18-candidate/stations.json'))[:3];rows=[]
# Primary central beams are replacements of existing reconstruction shafts; two actual upper window-directed source spots are candidates only.
for id in ['shift_spot_0','shift_spot_1','shift_spot_2','shift_spot_3','shift_spot_4','shift_spot_11','shift_spot_12','shift_spot_23']:
 x=spots[id];p=np.array(list(map(float,x['origin'].split())));target=np.array(list(map(float,targets[id].split())));d=target-p;length=np.linalg.norm(d);d/=length;u=np.cross(d,[0,0,1] if abs(d[2])<.95 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u);assert abs(u@w)<1e-8;phi=np.linspace(0,2*np.pi,32,endpoint=False);dirs=np.cos(phi)[:,None]*u+np.sin(phi)[:,None]*w
 # Keep beam above traversal floor and source window wall; find longest safe
 # contiguous cone whose entire sampled rings remain in empty world and source visible.
 rings=[];start=6.;maxlen=min(length-10,190.);conedeg=15 if id in ['shift_spot_0','shift_spot_1','shift_spot_2','shift_spot_23'] else 11
 for t in np.arange(start,maxlen+1e-6,2.):
  c=p+d*t;radius=min(48.,6+(t-start)*math.tan(math.radians(conedeg)));r=np.concatenate([c[None],c+dirs*radius,c+dirs*radius*.5]);air=contents(r)==-1;seen=clear(p,r)
  if not (air.all() and seen.all()):break
  rings.append((t,radius,c))
 if len(rings)<12:
  rows.append(dict(id=id,source=p.tolist(),target=target.tolist(),status='HOLD_NO_CONTIGUOUS_AIR_CONE',rings=len(rings)));continue
 top=rings[0];bot=rings[-1];# independently dense ring/plane/surface support test, actual two-axis/4-axis TriAPI footprint
 ts=np.linspace(top[0],bot[0],int((bot[0]-top[0])*4)+1);ph=np.linspace(0,2*np.pi,128,endpoint=False);ds=np.cos(ph)[:,None]*u+np.sin(ph)[:,None]*w;pts=[]
 for t in ts:
  c=p+d*t;rad=top[1]+(bot[1]-top[1])*(t-top[0])/(bot[0]-top[0]);pts.extend([c,*list(c+ds*rad),*list(c+ds*rad*.5)])
 pts=np.ascontiguousarray(pts);valid=contents(pts)==-1;visible=clear(p,pts)
 views=[]
 for st in stations:
  pose=st['pose'];eye=np.array([pose[0],pose[1],pose[2]+pose[5]]);yaw=math.radians(pose[4]);f=np.array([math.cos(yaw),math.sin(yaw),0]);delta=pts-eye;dist=np.linalg.norm(delta,axis=1);inside=(delta@f)/np.maximum(dist,1e-6)>.707;check=clear(eye,pts[inside]);views.append(dict(station=st['label'],inView=int(inside.sum()),nativeVisible=int(check.sum()),distance=float(np.linalg.norm((top[2]+bot[2])/2-eye))))
 rows.append(dict(id=id,source=p.tolist(),target=target.tolist(),normal=d.tolist(),basis=[u.tolist(),w.tolist()],sourceColor=list(map(float,x['_light'].split()[:3])),sourceCone=[float(x['_cone']),float(x['_cone2'])],top=top[2].tolist(),bottom=bot[2].tolist(),topRadius=top[1],bottomRadius=bot[1],length=float(bot[0]-top[0]),coreAngle=conedeg,rings=len(rings),denseSamples=len(pts),allAir=bool(valid.all()),allSourceVisible=bool(visible.all()),minHeight=float(pts[:,2].min()),maxHeight=float(pts[:,2].max()),camera=views,status='PASS' if valid.all() and visible.all() else 'HOLD'))
proof=dict(status='source-spotlight-native-air-occlusion-audit',baseSHA=H(b),rows=rows);(R/'shaft-source-air.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print([(r['id'],r['status'],r.get('length'),r.get('bottomRadius'),r.get('denseSamples'),[(v['station'],v['nativeVisible']) for v in r.get('camera',[])]) for r in rows])
