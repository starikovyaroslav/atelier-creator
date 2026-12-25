import sys,json,hashlib
from pathlib import Path
from struct import pack,unpack_from
from tithe_witness_facade import detail,materials,miptex,ambient_lights,spots,point
P=Path(__file__).resolve().parent
BASE=P.parent/'stair-r1/candidate';MD=P.parent/'arrakis-waterkeeper/hive-shift-v40-waterkeeper-checked-dist/xash/atrium/materials';OUT=P/'candidate';OUT.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(BASE/'hive_tithe.map').read_bytes();s=raw.decode('ascii');mark='\n}\n{\n"classname" "info_player_start"';assert s.count(mark)==1
cut=s.index(mark);assert '"zhlt_noclip" "1"' in s[:cut] and s.count('"classname" "func_detail"')==1
append=[];detail(append);assert len(append)>150
# Append to same exact noclip detail entity, preserve every old line.
out=s[:cut]+'\n'+'\n'.join(append)+s[cut:]
def entity(cls,**k):return '{\n"classname" "'+cls+'"\n'+'\n'.join(f'"{a}" "{b}"' for a,b in k.items())+'\n}'
for x,z,y,c,p in ambient_lights():out+=entity('light',origin=' '.join(map(str,point(x,z,y))),_light=f'{c} {p}')+'\n'
for i,(origin,target,color,power) in enumerate(spots()):
 name='tithe_witness_spot_'+str(i);out+=entity('info_target',targetname=name,origin=' '.join(map(str,point(*target))))+'\n'
 out+=entity('light_spot',origin=' '.join(map(str,point(*origin))),target=name,_light=f'{color} {power}',_cone=28,_cone2=50)+'\n'
(OUT/'hive_tithe.map').write_text(out,encoding='ascii')
assert out[:cut]==s[:cut] and out[cut+1+len('\n'.join(append)):][:len(s)-cut]==s[cut:]
# Preserve all original texture payloads and directory entries byte-for-byte.
w=(BASE/'tithe.wad').read_bytes();magic,n,pos=unpack_from('<4sii',w,0);assert magic==b'WAD3' and len(w)==pos+n*32
body=w[12:pos];directory=w[pos:];added=[];previews=P/'materials-preview';previews.mkdir(exist_ok=True)
for name,im in materials(MD).items():
 b=miptex(name,im);im.save(previews/(name+'.png'));entry=pack('<iiiBBH16s',pos,len(b),len(b),67,0,0,name.encode());body+=b;directory+=entry;pos+=len(b);added.append(dict(name=name,size=list(im.size),sha256=sha(b),bytes=len(b)))
new=pack('<4sii',b'WAD3',n+len(added),pos)+body+directory;(OUT/'tithe.wad').write_bytes(new);assert new[12:unpack_from('<i',w,8)[0]]==w[12:unpack_from('<i',w,8)[0]] and new[pos:pos+n*32]==w[unpack_from('<i',w,8)[0]:]
# Every added native plane lies on exact approved wall depth envelope.
import re
for b in append:
 pts=[tuple(map(int,x)) for x in re.findall(r'\( (-?\d+) (-?\d+) (-?\d+) \)',b)]
 assert all((round(7.10*36)<=x<=round(17.82*36) and round(-24*36)<=y<=round(-23.45*36)) or (round(17.45*36)<=x<=round(18*36) and round(-23.45*36)<=y<=round(-7.60*36)) for x,y,z in pts),pts
proof=dict(status='original-source-noclip-wall-facade-only',baseMapSha256=sha(raw),mapSha256=sha(out.encode()),baseWadSha256=sha(w),wadSha256=sha(new),allOriginalSourceLinesExact=True,worldspawnExact=True,allExistingTexturePayloadDirectoryExact=True,addedDetailBrushes=len(append),addedLightEntities=2+5*2,addedTextures=added,source='Original deterministic textures/geometry derived only from prior authored project material. Developer-supplied art reference not copied.',envelope=['south x7.1..17.82,z23.45..24','east x17.45..18,z7.6..23.45'])
(P/'source-patch.proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
