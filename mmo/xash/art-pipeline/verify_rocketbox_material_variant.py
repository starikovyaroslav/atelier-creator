"""Validate that Studio variant changes ONLY intended albedo texture data."""
import struct,hashlib,json,pathlib,sys
A,B,O=map(pathlib.Path,sys.argv[1:]);a=A.read_bytes();b=B.read_bytes()
i=lambda x,o:struct.unpack_from('<i',x,o)[0];sha=lambda x:hashlib.sha256(x).hexdigest()
t=i(a,188);assert len(a)==len(b) and a[:t]==b[:t]
rows=[]
for j in range(i(a,180)):
 off=i(a,184)+80*j;name=a[off:off+64].split(b'\0')[0].decode()
 w,h,at=struct.unpack_from('<iii',a,off+68);sz=w*h+768
 rows.append(dict(name=name,old=sha(a[at:at+sz]),new=sha(b[at:at+sz]),changed=a[at:at+sz]!=b[at:at+sz]))
assert {r['name'] for r in rows if r['changed']}=={'m135_body.tga','m135_helmet.tga','m135_flashlight.tga'}
j=dict(status='pass',original=sha(a),variant=sha(b),byteIdenticalPrefix=t,prefixSHA=sha(a[:t]),textures=rows,scope='All Studio header, bone data, animation sequences, geometry and texture descriptors bit-identical; exactly three albedo data/palettes changed')
O.write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(j,indent=2))
