"""QA-only native map fixture, changing just the BSP entity spawn lump.
Never stage or deploy fixture output. All other lump bytes are verified.
"""
import argparse,pathlib,struct,re,hashlib,json
p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=pathlib.Path);p.add_argument('fixture',type=pathlib.Path);p.add_argument('--x',type=float,required=True);p.add_argument('--z',type=float,required=True);p.add_argument('--yaw',type=int,required=True);a=p.parse_args()
raw=a.source.read_bytes();assert struct.unpack_from('<i',raw)[0]==30
lumps=[struct.unpack_from('<II',raw,4+8*i) for i in range(15)];off,size=lumps[0];entity=raw[off:off+size]
assert -17<a.x<17 and -26<a.z<26 and 0<=a.yaw<360
origin=f'{round(a.x*36)} {round(-a.z*36)} 40'.encode()
def replacement(match):
 s=match.group();s=re.sub(rb'"origin" "[^"]+"',b'"origin" "'+origin+b'"',s);s=re.sub(rb'"angle" "[^"]+"',f'"angle" "{a.yaw}"'.encode(),s);return s
new,n=re.subn(rb'\{[^{}]*"classname" "info_player_start"[^{}]*\}',replacement,entity)
assert n==1
data=bytearray(raw);data.extend(b'\0'*((-len(data))%4));at=len(data);data.extend(new);struct.pack_into('<II',data,4,at,len(new))
assert all(bytes(data[x:x+y])==raw[x:x+y] for x,y in lumps[1:])
a.fixture.write_bytes(data)
print(json.dumps(dict(scope='QA only: unchanged geometry, changed entity spawn',source=hashlib.sha256(raw).hexdigest(),fixture=hashlib.sha256(data).hexdigest(),spawn=[a.x,a.z,a.yaw])))
