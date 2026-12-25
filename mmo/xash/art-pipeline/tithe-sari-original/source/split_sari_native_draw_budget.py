"""Xash3D exact pinned renderer accumulates strip command vertices per
submodel, not unique vertex count. Split the exact already audited glTF
triangle stream into simultaneous bodyparts. No geometry, weight, UV,
material pixels or animation edits. Exact native draw budgets validated
after existing pinned compiler.
"""
import json,struct,copy,sys,numpy as np
from pathlib import Path
P=Path(sys.argv[1]);D=P/'parts';D.mkdir(exist_ok=True)
b=(P/'worker-reference.glb').read_bytes();n=struct.unpack_from('<I',b,12)[0];J=json.loads(b[20:20+n]);B=bytearray(b[28+n:])
assert len(J['meshes'])==1 and len(J['meshes'][0]['primitives'])==10
def read(j,b,i):
 a=j['accessors'][i];q=j['bufferViews'][a['bufferView']];ct={'SCALAR':1,'VEC3':3}[a['type']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]);return np.frombuffer(b,dt,count=a['count']*ct,offset=q.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,ct)
def append_indices(j,b,x):
 x=np.asarray(x.flatten(),dtype='<u4')
 while len(b)%4:b.append(0)
 v=len(j['bufferViews']);blob=x.tobytes();j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(blob),target=34963));b.extend(blob)
 a=len(j['accessors']);j['accessors'].append(dict(bufferView=v,componentType=5125,count=len(x),type='SCALAR',min=[int(x.min())],max=[int(x.max())]));return a
def export(j,b,out):
 while len(b)%4:b.append(0)
 j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*((-len(t))%4);out.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(t)+len(b),len(t),0x4e4f534a)+t+struct.pack('<II',len(b),0x004e4942)+b)
pr=J['meshes'][0]['primitives'];i=read(J,B,pr[0]['indices']).reshape(-1,3);v=read(J,B,pr[0]['attributes']['POSITION']);head=v[i].mean(1)[:,1]>=1.36
assert len(i)==12490 and 0<head.sum()<len(i)
groups=[('head-skin',[(0,head),(1,None),(2,None)]),('upper-body-skin',[(0,~head)]),('merchant-clothes',[(3,None),(4,None),(5,None)]),('felinid-tail-kit',[(6,None),(7,None),(8,None),(9,None)])]
rows=[]
for label,parts in groups:
 j=copy.deepcopy(J);b=bytearray(B);ps=[];ntri=0;vertices=0
 for pi,m in parts:
  p=copy.deepcopy(pr[pi]);ix=read(J,B,p['indices']).reshape(-1,3)
  if m is not None:ix=ix[m];p['indices']=append_indices(j,b,ix)
  vertices+=len(np.unique(ix));ntri+=len(ix);ps.append(p)
 j['meshes'][0]['primitives']=ps;out=D/(label+'.glb');export(j,b,out);rows.append(dict(file=out.relative_to(P).as_posix(),materials=[pi for pi,_ in parts],vertices=vertices,triangles=ntri));print(rows[-1])
total=sum(len(read(J,B,p['indices']))//3 for p in pr);assert sum(x['triangles'] for x in rows)==total==24926
(P/'parts-report.json').write_text(json.dumps(rows,indent=2))
