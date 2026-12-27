from studio import *
import sys,os
root=Path(__file__).resolve().parents[1];out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True);os.chdir(root)
d=json.load(open('kit/scene.json'));models=[]
for e in d['rows']:
 k=e['name'];data=np.load('kit/'+k+'.npz');p=data['positions'];n=data['normals'];m=data['materials'];uv=data['uv'];used=sorted(set(m));images=[np.array(Image.open('art/'+d['mats'][i]+'.png')) for i in used]
 anchor=np.array(e['anchor'])*36;meshes=chunks(p,n,uv,np.searchsorted(used,m),anchor)
 name='ar35_'+k
 raw,stats=native(name,meshes,images);(out/(name+'.mdl')).write_bytes(raw)
 models.append(dict(id=name,file=name+'.mdl',slot=e['slot'],anchorNative=anchor.tolist(),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),**stats))
 print(name,len(raw),stats['triangles'],stats['parts'])
(out/'manifest.json').write_text(json.dumps(dict(version=1,bspSha256='d9b7b769581ec0e0946cbd37a5c141f5fe61074606277d03d6b36d4625eda33a',models=models),indent=2)+'\n')
