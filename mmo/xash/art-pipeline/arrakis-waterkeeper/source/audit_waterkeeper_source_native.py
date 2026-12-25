import json,struct,numpy as np,sys,hashlib
from pathlib import Path
from scipy.spatial import cKDTree
from collections import Counter
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).parent.parent));from audit_native_skin import Mdl
D=Path('waterkeeper-native');f=D/'worker-reference.glb';b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);x=b[28+n:]
def read(i):
 a=j['accessors'][i];q=j['bufferViews'][a['bufferView']];ct={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]);return np.frombuffer(x,dt,count=a['count']*ct,offset=q.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,ct)
m=Mdl(D/'worker-weighted.mdl');base=Mdl(Path('baseline-waterkeeper/worker-weighted.mdl'));bb=m.skin(m.bind());bones=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];nb=[v['name'] for v in m.bones];assert set(bones)==set(nb)
for a,b0 in zip(m.parts,base.parts):
 for key in ['pos','w','idx','tri','uv']:assert np.array_equal(a[key],b0[key]),(a['name'],key)
rows=[];materials={}
for p in j['meshes'][0]['primitives']:
 name=j['materials'][p['material']]['name'];k=p['attributes'];pos=read(k['POSITION'])[:,[0,2,1]]*np.array([1,-1,1]);uv=read(k['TEXCOORD_0']);inds=read(p['indices']).reshape(-1,3);partno={'m106_opacity':0,'m106_body':1,'m106_head':2}[name];a=bb[partno]/36;part=m.parts[partno];d,idx=cKDTree(a).query(pos);used=np.unique(inds);assert d[used].max()<.0001
 native=Counter(tuple(sorted((int(i),int(u),int(v)) for i,(u,v) in zip(t,uv))) for t,uv in zip(part['tri'],part['uv']))
 quant=np.rint(uv*512).astype(int);src=Counter(tuple(sorted((int(idx[i]),int(quant[i,0]),int(quant[i,1])) for i in t)) for t in inds);assert src==native
 sw=read(k['WEIGHTS_0']);sj=read(k['JOINTS_0']).astype(int);assert abs(sw.sum(1)-1).max()<1e-5
 sd=np.zeros((len(pos),len(nb)));mapidx={i:nb.index(v) for i,v in enumerate(bones)}
 for i in range(len(pos)):
  for jj,ww in zip(sj[i],sw[i]):sd[i,mapidx[jj]]+=ww
 nd=np.zeros((len(a),len(nb)))
 for i in range(len(a)):
  for jj,ww in zip(part['idx'][i],part['w'][i]):
   if jj>=0:nd[i,jj]+=ww
 wd=np.max(abs(sd[used]-nd[idx[used]]),axis=1);assert wd.max()<.008,(name,wd.max())
 rows.append(dict(material=name,sourceTriangles=len(inds),nativeTriangles=len(part['tri']),sourceExportVertices=len(used),nativeVertices=len(a),nativeSourceVertexMaxErrorM=float(d[used].max()),exactQuantizedSourceTriangleUV=True,nativeSourceSkinWeightMaxError=float(wd.max())))
 materials[name]=(p,part)
# Pinned Xash command budget: entire submodel accumulates, each bodypart
# one model/base1 so all draw simultaneously. No invisible bodygroups.
raw=m.b;i=m.i;parts=[]
for j0 in range(i(204)):
 q0=i(208)+j0*76;assert i(q0+64)==1 and i(q0+68)==1
 q=i(q0+72);n=i(q+80);nn=i(q+92);ms=[]
 for k in range(i(q+72)):
  z=i(q+76)+20*k;pos=i(z+4);tc=vc=strips=0
  while True:
   count=struct.unpack_from('<h',raw,pos)[0];pos+=2
   if not count:break
   count=abs(count);vc+=count;tc+=count-2;strips+=1;pos+=count*8
  assert tc==i(z);ms.append(dict(triangles=tc,emitted=vc,strips=strips,skin=i(z+8)))
 emitted=sum(x['emitted'] for x in ms);tris=sum(x['triangles'] for x in ms);assert emitted<16384 and tris*3<16384*6 and n<16384 and nn<16384
 parts.append(dict(bodypart=j0,submodels=1,bodygroupBase=1,nativeVertices=n,nativeNormals=nn,triangleCount=tris,drawCommandVertices=emitted,safetyMargin=16384-emitted,meshes=ms))
assert sum(x['triangleCount'] for x in parts)==7470 and len(parts)==3
# Exact source 512 alpha threshold reproduced as indexed masked transparency
# in pinned compiler; retain original RGB + alpha source, no opaque hair card.
a=np.array(Image.open(D/'m106_opacity.png'))[:,:,3]<128;texture=[]
for k in range(i(180)):
 q=i(184)+80*k;name=m.name(q,64);w,h,o=i(q+68),i(q+72),i(q+76);p0=np.frombuffer(raw,'u1',count=w*h,offset=o).reshape(h,w);pal=np.frombuffer(raw,'u1',count=768,offset=o+w*h).reshape(256,3)
 if 'opacity' in name:assert i(q+64)&64 and np.array_equal(p0==255,a)
 else:assert not(i(q+64)&64)
 texture.append(dict(name=name,width=w,height=h,masked=bool(i(q+64)&64),transparentIndex255Pixels=int((p0==255).sum()),nativePaletteSha256=hashlib.sha256(raw[o:o+w*h+768]).hexdigest()))
 # Preserve final palette views for real source appearance inspection; no game screenshot.
 rgba=np.dstack([pal[p0],np.where((p0==255)&bool(i(q+64)&64),0,255).astype('u1')]);Image.fromarray(rgba).save(D/(name.replace('.tga','')+'-native-palette.png'))
proof=dict(status='pass-source-native-exact-geometry-uv-weights-and-draw-budget',sha256=hashlib.sha256(raw).hexdigest(),sourceReferenceSha256=hashlib.sha256(f.read_bytes()).hexdigest(),originalNativeBaselineExactGeometryWeightsUV=True,sourceCorrespondence=rows,nativeMaskedHairSourceThresholdExact=True,texture=texture,drawBudgetLimit=16384,parts=parts,scope='Source-derived original geometry and weights preserved within native quantization; palette alpha mask exact 512 threshold, three simultaneous material parts below pinned native Xash draw buffers.')
(D/'source-native-geometry-and-draw.proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
