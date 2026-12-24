"""Physical unit adaptation for PrimeXT's existing glTF importer.
Upstream GrabStudio applies QC scale to positions but BuildSkinSkeleton
does not scale bind translations; animated translations take another path.
Convert all spatial terms consistently once, then use QC scale=1.
No changed animation timing, joint rotations, weights, normals or topology.
Only supports the exact Blender-exported binary GLTF layout.
"""
import json,struct,pathlib,io
from PIL import Image
def convert(src,dst,factor=36,force_png=False):
 raw=src.read_bytes();magic,version,length,n,kind=struct.unpack_from('<4sIIII',raw,0)
 assert magic==b'glTF' and version==2 and length==len(raw) and kind==0x4e4f534a
 d=json.loads(raw[20:20+n]);binlen,binkind=struct.unpack_from('<II',raw,20+n);assert binkind==0x004e4942
 data=bytearray(raw[28+n:28+n+binlen]);assert len(data)==binlen and len(d['buffers'])==1 and 'uri' not in d['buffers'][0]
 scaled=set()
 def scale_accessor(index,components,axes):
  a=d['accessors'][index];assert a['componentType']==5126 and 'sparse' not in a and a['type']=={3:'VEC3',16:'MAT4'}[components]
  if index in scaled:return
  scaled.add(index);v=d['bufferViews'][a['bufferView']];assert v['buffer']==0
  st=v.get('byteStride',components*4);p=v.get('byteOffset',0)+a.get('byteOffset',0)
  for j in range(a['count']):
   off=p+j*st
   for i in axes:
    f=struct.unpack_from('<f',data,off+4*i)[0];struct.pack_into('<f',data,off+4*i,f*factor)
  for tag in ['min','max']:
   if tag in a:
    for i in axes:a[tag][i]*=factor
 for m in d['meshes']:
  for p in m['primitives']:
   scale_accessor(p['attributes']['POSITION'],3,range(3))
   for t in p.get('targets',[]):
    if 'POSITION'in t:scale_accessor(t['POSITION'],3,range(3))
 for n in d['nodes']:
  if 'translation'in n:n['translation']=[x*factor for x in n['translation']]
  if 'matrix'in n:
   for i in [12,13,14]:n['matrix'][i]*=factor
 for s in d.get('skins',[]):
  if 'inverseBindMatrices'in s:scale_accessor(s['inverseBindMatrices'],16,[12,13,14])
 for anim in d.get('animations',[]):
  for c in anim['channels']:
   if c['target']['path']=='translation':scale_accessor(anim['samplers'][c['sampler']]['output'],3,range(3))
 if force_png:
  # Existing Pillow codecs, lossless PNG encoding of the already decoded
  # source JPEG. PrimeXT's texture importer cannot decode JPEG.
  for im in d.get('images',[]):
   if im.get('mimeType')!='image/jpeg':continue
   v=d['bufferViews'][im['bufferView']];start=v.get('byteOffset',0);blob=bytes(data[start:start+v['byteLength']])
   png=io.BytesIO();Image.open(io.BytesIO(blob)).convert('RGB').save(png,format='PNG')
   while len(data)%4:data.append(0)
   out=png.getvalue();im['bufferView']=len(d['bufferViews']);im['mimeType']='image/png'
   d['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(out)});data.extend(out)
  while len(data)%4:data.append(0)
  d['buffers'][0]['byteLength']=len(data)
 encoded=json.dumps(d,separators=(',',':')).encode();encoded+=b' '*((-len(encoded))%4)
 new=struct.pack('<4sIIII',b'glTF',2,28+len(encoded)+len(data),len(encoded),0x4e4f534a)+encoded+struct.pack('<II',len(data),0x004e4942)+data
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(new)
 return len(scaled)
