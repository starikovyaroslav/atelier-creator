"""Deterministic existing Studio v10 static-model encoder for original Blender R39 loops."""
from studio import *
D=Path(__file__).resolve().parents[1];m=json.load(open(D/'kit/scene.json'));models=[];placements=[]
for row in m['models']:
 name=row['name'];q=np.load(D/'kit'/f'{name}.npz');p=q['positions'];n=q['normals'];uv=q['uv'];mt=q['materials'];used=sorted(set(mt));images=[np.array(Image.open(D/'art'/(m['materials'][i]+'.png'))) for i in used];anchor=np.array(row['anchorLocalNative'])*36
 meshes=chunks(p,n,uv,np.searchsorted(used,mt),anchor);ident='r39_'+name;raw,stats=native(ident,meshes,images);(D/'native'/(ident+'.mdl')).write_bytes(raw)
 # Actual Studio output triangles are checked independently after this export.
 models.append({'id':ident,'file':ident+'.mdl','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'anchorLocalNative':row['anchorLocalNative'],'textures':len(images),'uniqueNativeVertices':sum(len(z[0]) for z in meshes),**stats});print(models[-1])
seq=16
def add(name,x,h,z,outcome=None):
 global seq
 placements.append(dict(slot=seq,id='r39_'+name,anchorNative=[x*36,-z*36,h*36],outcome=outcome));seq+=1
for z in [-17,-7,3,14]:add('nave',0,5.2,z)
for side,sign in [('west',-1),('east',1)]:
 for z in [-11.5,11.5]:add(side,sign*17.4,3.5,z)
add('rear',0,4.2,-21.2);seal_slot=seq
for key in ['pending','order','compromise','residents']:placements.append(dict(slot=seal_slot,id='r39_seal_'+key,anchorNative=[0,21.2*36,2.2*36],outcome=key))
seq+=1;add('inlay',0,.8,0);assert seq==27
lights=[[-17.7,4.1,1,121,174,205,225],[17.7,4.1,1,239,178,109,225],[-4.2,5.5,-20.7,215,178,108,205],[4.2,5.5,-20.7,143,184,199,205]]
manifest={'version':1,'zone':'verdict','bspSha256':'f0ec0c147ec634c6695890017254921007eb71d129897dfd21b175321740ab12','models':models,'placements':placements,'lights':lights};(D/'native'/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('bytes',sum(x['bytes'] for x in models),'triangles',sum(x['triangles'] for x in models),'placements',len(placements));assert sum(x['bytes'] for x in models)<8*1024**2
