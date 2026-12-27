from studio import *
d=json.load(open('kit/scene.json'));models=[]
for e in d['rows']:
 k=e['name'];data=np.load('kit/'+k+'.npz');p=data['positions'];n=data['normals'];m=data['materials'];uv=data['uv'];used=sorted(set(m));images=[np.array(Image.open('art/'+d['mats'][i]+'.png')) for i in used]
 x,y,z=e["anchor"];anchor=np.array([x,-z,y])*36;meshes=chunks(p,n,uv,np.searchsorted(used,m),anchor)
 name='r36_'+k
 raw,stats=native(name,meshes,images);Path('native/'+name+'.mdl').write_bytes(raw)
 models.append(dict(id=name,file=name+'.mdl',slot=e['slot'],verdict=k[:-1] if e['slot']>=30 else None,anchorNative=anchor.tolist(),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),**stats))
 print(name,len(raw),stats['triangles'],stats['parts'])
Path('native/manifest.json').write_text(json.dumps(dict(version=1,bspSha256=json.load(open('base/native-audit.json'))['mapPins']['epilogue'],models=models),indent=2)+'\n')
