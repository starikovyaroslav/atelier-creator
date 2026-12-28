"""Independent native quantized model placement, low material support and high-only volume gates."""
from world import World
from pathlib import Path
import struct,json,numpy as np,math,hashlib
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parents[1];V=World('verdict');M=json.load(open(D/'native/manifest.json'));assert M['bspSha256']==V.sha

def read(path):
 b=path.read_bytes();I=lambda x:struct.unpack_from('<i',b,x)[0];assert b[:4]==b'IDST' and I(4)==10 and I(72)==len(b) and I(140)==1 and I(164)==1
 vs=[];T=[];parts=[];tex=I(180)
 for k in range(I(204)):
  m=I(I(208)+76*k+72);nv=I(m+80);assert 0<nv<=1750;v=np.frombuffer(b,'<f4',nv*3,I(m+88)).reshape(-1,3).astype(float)/36;parts.append(nv)
  for j in range(I(m+72)):
   h=I(m+76)+20*j;nt,o=I(h),I(h+4);a=np.frombuffer(b,'<i2',nt*13,o).reshape(-1,13);assert np.all(a[:,0]==3);ids=a[:,1::4].astype(int)[:,::-1];assert ids.min()>=0 and ids.max()<nv;T.extend((ids+len(vs)).tolist())
  vs.extend(v)
 return np.array(vs),np.array(T),parts,tex

def world(a):return np.asarray(a)[...,[0,2,1]]*[1,1,-1]
models={e['id']:e for e in M['models']};native={};checks=[]
for model in M['models']:
 name=model['id'];p=D/'native'/model['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==model['sha256'] and p.stat().st_size==model['bytes']<2097152
 v,f,parts,tex=read(p);arr=np.load(D/'kit'/f'{name[4:]}.npz');orig=arr['positions'].reshape(-1,3).astype(float)-np.array(model['anchorLocalNative']);assert len(f)==len(arr['positions'])==model['triangles'] and len(v)==model['uniqueNativeVertices']<=16384 and len(parts)==model['parts'] and tex==model['textures']
 err=max(cKDTree(v).query(orig)[0].max(),cKDTree(orig).query(v)[0].max());assert err<.00001
 native[name]=v[f];checks.append({'model':name,'vertices':len(v),'triangles':len(f),'parts':len(parts),'textures':tex,'errorMeters':float(err),'sha256':model['sha256']})
results=[];bad=[];angles=[]
for e in M['placements']:
 t=native[e['id']]+np.array(e['anchorNative'])/36;norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None];assert np.isfinite(norm).all()
 # Native lighting origin uses exact original downward light sampling, not Blender lighting.
 origin=V.origin(world(np.array(e['anchorNative'])/36).tolist());assert origin['originContents']==origin['sourceContents']==-1 and origin['hit']['verifiedAllocation'] and min(origin['hit']['rgb'])>=110
 low=t[:,:,2].min(1)<=5.4;low_pts=0;bad_count=0;maxdepth=0
 for j in np.flatnonzero(low):
  tri=t[j];nn=norm[j];count=max(1,int(math.ceil(np.linalg.norm(tri-np.roll(tri,1,axis=0),axis=-1).max()/.06)));a,b=np.triu_indices(count+1);w=np.stack([count-b,b-a,a],axis=1)/count;s=w@tri
  # Move microscopic distances toward triangle center only to avoid exact BSP
  # coplanar edge classification; thickness tolerance is explicitly 15mm.
  s=s*.999998+tri.mean(0)*.000002;mask=s[:,2]<=5.4;s=s[mask];low_pts+=len(s)
  support=V.query(world(s-.01499*nn));visible=V.query(world(s));ok=(support==-2)&(visible==-1)
  if not ok.all():
   bad_count+=int((~ok).sum());
   if len(bad)<10:bad.append({'id':e['id'],'slot':e['slot'],'point':s[~ok][0].tolist(),'normal':nn.tolist(),'support':int(support[~ok][0]),'visible':int(visible[~ok][0])})
 high=t[~low];results.append({'slot':e['slot'],'id':e['id'],'lowTriangles':int(low.sum()),'lowSamples':low_pts,'badLowSamples':bad_count,'highTriangles':int((~low).sum()),'highMinMetres':float(high[:,:,2].min()) if len(high) else None,'origin':origin})
 # Entire native room dimensions remain respected; declared exterior on top of frame < ceiling16m.
 q=t.reshape(-1,3);assert q[:,0].min()>-20.02 and q[:,0].max()<20.02 and q[:,1].min()>-24.02 and q[:,1].max()<24.02 and q[:,2].min()>-0.01 and q[:,2].max()<16
for mode in ['pending','order','compromise','residents']:
 selected=[e for e in M['placements'] if e['outcome'] is None or e['outcome']==mode];assert len(selected)==11 and [e['slot'] for e in selected]==list(range(16,27));assert max(e['slot'] for e in selected)<47
report={'status':'exact native quantized supported geometry gate','modelChecks':checks,'placements':results,'lowestUpperReliefMetres':min(r['highMinMetres'] for r in results if r['highMinMetres'] is not None),'allLowSamples':sum(r['lowSamples'] for r in results),'badLowSamples':sum(r['badLowSamples'] for r in results),'firstFailures':bad,'maxHypotheticalReachableHeadMetres':5.01,'scope':'Every sampled low triangle is air at rendered point and native solid within 14.99mm inward; high-only projection starts >5.4m. Conservative normal jump 1.5m + standing head2m + highest existing reachable foundation1.51m; no existing intermediate ledge/step except higher native arches. Actual ordinary physical boundary jump and visual gate still required.'};(D/'proof/fit.json').write_text(json.dumps(report,indent=2)+'\n');print({k:v for k,v in report.items() if k not in ['modelChecks','placements']});assert not bad and report['lowestUpperReliefMetres']>5.4
