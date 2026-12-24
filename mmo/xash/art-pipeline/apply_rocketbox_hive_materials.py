"""Bind previously shader-baked albedos to the original part GLBs.
Only append image bytes and change image bufferViews. Retain source skin,
every accessor, positions, normals, indices, UVs and animations bit-for-bit."""
import json,struct,pathlib,sys,hashlib
P,M=map(pathlib.Path,sys.argv[1:]);manifest=json.loads((M/'material-variant.json').read_text())
assert manifest['status']=='baked-albedo-material-pass'
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for mat in manifest['materials']:
 name=mat['material'];p=P/'parts'/(name+'.glb');tex=M/(name+'.png')
 raw=p.read_bytes();png=tex.read_bytes();assert sha(png)==mat['derivedSHA'] and png[:8]==b'\x89PNG\r\n\x1a\n'
 n=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+n]);length,kind=struct.unpack_from('<II',raw,20+n);assert kind==0x004e4942
 data=bytearray(raw[28+n:28+n+length]);origin=bytes(data)
 matID=next(i for i,m in enumerate(j['materials']) if m['name']==name)
 texture=j['materials'][matID]['pbrMetallicRoughness']['baseColorTexture']['index'];idx=j['textures'][texture]['source'];im=j['images'][idx]
 # This exact input is a single original material per independently
 # bounded Studio submodel. Never overwrite a geometry bufferView.
 assert len(j['materials'])==1 and len(j['images'])==1
 old=im['bufferView'];accessor_views={a.get('bufferView') for a in j['accessors']};assert old not in accessor_views
 while len(data)%4:data.append(0)
 j['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(png)));im['bufferView']=len(j['bufferViews'])-1;im['mimeType']='image/png';data.extend(png)
 while len(data)%4:data.append(0)
 j['buffers'][0]['byteLength']=len(data)
 assert bytes(data[:len(origin)])==origin
 enc=json.dumps(j,separators=(',',':')).encode();enc+=b' '*((-len(enc))%4)
 out=struct.pack('<4sIIII',b'glTF',2,28+len(enc)+len(data),len(enc),0x4e4f534a)+enc+struct.pack('<II',len(data),0x004e4942)+data
 p.write_bytes(out)
 rows.append(dict(material=name,oldGLBSha=sha(raw),newGLBSha=sha(out),unchangedOriginalBinarySha=sha(origin),derivedImageSha=sha(png),accessorCount=len(j['accessors'])))
(P/'hive-material-bind.json').write_text(json.dumps(dict(status='pass',rows=rows,scope='Only new albedo image buffer views; original geometry/skin byte-for-byte retained, animation source untouched'),indent=2)+'\n')
print(json.dumps(rows,indent=2))
