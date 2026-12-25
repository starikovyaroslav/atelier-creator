import sys,json,hashlib
from pathlib import Path
from struct import pack,unpack_from
from tithe_crane_landmark import detail,materials,miptex,spots,native
P=Path(__file__).resolve().parent
BASE=P.parent/'witness-facade-r2/candidate';MD=P.parent/'witness-facade-r2/hive-shift-v42-witness-facade-checked-dist/xash/atrium/materials';OUT=P/'candidate';OUT.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(BASE/'hive_tithe.map').read_bytes();s=raw.decode('ascii');mark='\n}\n{\n"classname" "info_player_start"';assert s.count(mark)==1
cut=s.index(mark);assert '"zhlt_noclip" "1"' in s[:cut] and s.count('"classname" "func_detail"')==1
append=[];detail(append);assert len(append)>100
out=s[:cut]+'\n'+'\n'.join(append)+s[cut:]
def entity(cls,**k):return '{\n"classname" "'+cls+'"\n'+'\n'.join(f'"{a}" "{b}"' for a,b in k.items())+'\n}'
# Light tuple convention is (x,z,y), unlike brush geometry (x,y,z).
def spot_native(q):return native((q[0],q[2],q[1]))
for i,(origin,target,color,power,cone,cone2) in enumerate(spots()):
 name='tithe_crane_spot_'+str(i);out+=entity('info_target',targetname=name,origin=' '.join(map(str,spot_native(target))))+'\n'
 out+=entity('light_spot',origin=' '.join(map(str,spot_native(origin))),target=name,_light=f'{color} {power}',_cone=cone,_cone2=cone2)+'\n'
(OUT/'hive_tithe.map').write_text(out,encoding='ascii');assert out[:cut]==s[:cut] and out[cut+1+len('\n'.join(append)):][:len(s)-cut]==s[cut:]
w=(BASE/'tithe.wad').read_bytes();magic,n,pos=unpack_from('<4sii',w,0);assert magic==b'WAD3' and len(w)==pos+n*32
body=w[12:pos];directory=w[pos:];added=[];previews=P/'materials-preview';previews.mkdir(exist_ok=True)
for name,im in materials(MD).items():
 b=miptex(name,im);im.save(previews/(name+'.png'));entry=pack('<iiiBBH16s',pos,len(b),len(b),67,0,0,name.encode());body+=b;directory+=entry;pos+=len(b);added.append(dict(name=name,size=list(im.size),sha256=sha(b),bytes=len(b)))
new=pack('<4sii',b'WAD3',n+len(added),pos)+body+directory;(OUT/'tithe.wad').write_bytes(new);assert new[12:unpack_from('<i',w,8)[0]]==w[12:unpack_from('<i',w,8)[0]] and new[pos:pos+n*32]==w[unpack_from('<i',w,8)[0]:]
import re
allpts=[]
for b in append:
 pts=[tuple(map(int,x)) for x in re.findall(r'\( (-?\d+) (-?\d+) (-?\d+) \)',b)];allpts.extend(pts)
 assert all(round(-5.2*36)<=x<=round(5.2*36) and round(-14*36)<=y<=round(13*36) and round(5.7*36)<=z<=round(14.01*36) for x,y,z in pts),pts
bounds=[(min(q[i] for q in allpts),max(q[i] for q in allpts)) for i in range(3)]
proof=dict(status='original-source-noclip-suspended-crane-only',baseMapSha256=sha(raw),mapSha256=sha(out.encode()),baseWadSha256=sha(w),wadSha256=sha(new),allOriginalSourceLinesExact=True,worldspawnExact=True,allExistingTexturePayloadDirectoryExact=True,addedDetailBrushes=len(append),addedLightEntities=4*2,addedTextures=added,nativeBounds=bounds,source='Original deterministic geometry/material from prior project-authored tiles. Original freight function, no new interactions or animated claims.',envelope=['central x−5.2..+5.2,z−13..+14,y≥5.7'])
(P/'source-patch.proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
