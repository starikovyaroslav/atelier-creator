"""R59-only exact committed Tithe R7 native normal partition correction.
No authored mesh/vertex/texture modification; fail closed on any non-pinned donor.
Uses FWGS Studio v10 cumulative normal count semantics (see sealed audit)."""
from pathlib import Path
import hashlib,struct,json,math,sys
if not __debug__:raise RuntimeError('Assertions must remain enabled')
PINS={
 'hive_tithe_r7_ledger_pending.mdl':(438848,'475ae666b6480ad3d92a8c87d8b1dc9d55f2c9c69046380c09062e51490cd74c','fa2814c32b89c346106bebd18977104abcdd035c'),
 'hive_tithe_r7_ledger_report.mdl':(457276,'a93e7821bc41771f820a77ffa962b902a51d68824e7e4b8afb9a670b37f92473','edc6d3143dcec0d7eb4978d372ac870264193d34'),
 'hive_tithe_r7_ledger_redistribute.mdl':(457276,'fc596ef8b48fdaab6df15e842c2dd4dc1ff869b7f6857eced490aa7c7e99b1f8','bbf16cf2e7b2d609a8c2e243c67c21afa24b0875'),
 'hive_tithe_r7_ledger_negotiated.mdl':(475776,'43d7d42f74185a2a9c5cd99fa63a7866e77a1410cb4923554a9b056078621a64','534f824db776e217237eb13fe357a8cd721aab4e'),
 'hive_tithe_r7_scale_report.mdl':(498080,'3cb5ec73d05c9d840221a1de069d2b48a50c35e2fe2b69c2fd49fb97305affa9','5f08111f465efff397f0d028a16cc8cd692a9f83'),
 'hive_tithe_r7_scale_redistribute.mdl':(497144,'9d60071de2abed9ba695b684c2c138463e473901de757c1040ae6ec2cdba047b','ee12fb1ea1f4cb1846a9ecf2c54ae5e4a655398e'),
 'hive_tithe_r7_scale_negotiated.mdl':(508012,'20b74338a8862b98a8f8bf07760373bf1143f248f0ba850425ec4dd7a1f4747a','8b6b9e2c293a884773a1bb77dfed06ca01255c4c'),
}
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def check(x,msg):
 if not x:raise ValueError(msg)
def read_pinned(name,b):
 check(name in PINS,'unknown donor');check((len(b),H(b),G(b))==PINS[name],'donor full length/hash mismatch')
def parse(b,old):
 def I(o):check(0<=o<=len(b)-4,'i32 range');return struct.unpack_from('<i',b,o)[0]
 def Hh(o):check(0<=o<=len(b)-2,'i16 range');return struct.unpack_from('<h',b,o)[0]
 def span(o,n,label):check(o>=244 and n>0 and o+n<=len(b),label+' span');return (o,o+n,label)
 check(b[:4]==b'IDST'and I(4)==10 and I(72)==len(b) and I(140)==1 and I(164)==1 and I(156)==1,'native header/rig')
 check(b[I(144):I(144)+5]==b'root\0' and I(I(144)+32)==-1 and b[I(168):I(168)+5]==b'idle\0' and I(I(168)+56)==2,'root/idle')
 nt=I(180);check(0<nt<=64 and I(192)==nt and I(196)==1,'textures/skin');tex=I(184);skin=I(200);regions=[span(I(144),112,'bone'),span(I(156+4),32,'hitbox'),span(I(168),176,'seq'),span(I(176),104,'seqgroup'),span(tex,nt*80,'texdesc'),span(skin,nt*2,'skin')]
 textures=[]
 for j in range(nt):
  x=tex+j*80;flag,w,h,o=[I(x+k)for k in (64,68,72,76)];check(flag in (0,4) and 0<w<=512 and 0<h<=512 and Hh(skin+2*j)==j,'texture flags/dims/skin');regions.append(span(o,w*h+768,'pixels'));textures.append((flag,w,h,o))
 nb=I(204);bp=I(208);check(1<=nb<=32,'body count');regions.append(span(bp,76*nb,'bodyparts'));parts=[]
 for i in range(nb):
  base=bp+i*76;check(I(base+64)==1 and I(base+68)==1,'body model count/base');m=I(base+72);regions.append(span(m,112,'model'))
  nm,mo=I(m+72),I(m+76);nv,vi,vp,n,ni,np=[I(m+k)for k in (80,84,88,92,96,100)];check(0<n<=1800 and n==nv and 0<nm<=nt,'model count');regions.extend([span(vi,nv,'vertex bone'),span(vp,nv*12,'position'),span(ni,n,'normal bone'),span(np,n*12,'normal vector'),span(mo,nm*20,'meshdesc')]);check(all(x==0 for x in b[vi:vi+nv]+b[ni:ni+n]),'one root weights')
  for off in range(np,np+n*12,12):
   v=struct.unpack_from('<3f',b,off);check(all(map(math.isfinite,v))and abs(math.sqrt(sum(x*x for x in v))-1)<.0001,'unit normal')
  groups=[];allrefs=[];cursor=0
  for j in range(nm):
   d=mo+j*20;t,cmd,mat,nc,nidx=[I(d+k)for k in (0,4,8,12,16)];check(t>0 and 0<=mat<nt and nidx==0 and nc>0,'mesh descriptor');flag,w,h,_=textures[mat];c=cmd;refs=set();commands=[]
   for _ in range(t):
    check(Hh(c)==3,'triangle command / marker');c+=2
    for k in range(3):
     check(c+8<=len(b),'command corner span');v,nn,s,tt=struct.unpack_from('<4h',b,c);check(0<=v<nv and 0<=nn<n and 0<=s<w and 0<=tt<h,'command corner bounds');check(not old or v==nn,'original vertex/normal identity');refs.add(nn);commands.append((c,v,nn,s,tt,mat));c+=8
   check(Hh(c)==0,'command terminator');c+=2;regions.append(span(cmd,c-cmd,'commands'));u=sorted(refs);check(u,'empty normals');check(nc==n if old else nc==len(u)and u==list(range(cursor,cursor+len(u))),'mesh normal count/partition')
   cursor+=len(u);allrefs.extend(u);groups.append({'descriptor':d,'mat':mat,'flags':flag,'count':nc,'refs':u,'commands':commands})
  check(sorted(allrefs)==list(range(n)) and cursor==n,'non-bijective material normal refs');parts.append({'part':i,'normalCount':n,'vi':vi,'vp':vp,'ni':ni,'np':np,'groups':groups,'order':allrefs})
 # Structural regions are independent and contained; original texture-data index follows descriptors/skin.
 regs=sorted(regions);check(all(x[1]<=y[0]for x,y in zip(regs,regs[1:])),'native regions overlap');check(I(188)<=min(x[0]for x in regs if x[2]=='pixels'),'texture data boundary')
 return parts
def semantic_digest(b,part):
 h=hashlib.sha256();vi,vp,ni,np=[part[k]for k in ('vi','vp','ni','np')]
 for g in part['groups']:
  for _,v,n,s,t,m in g['commands']:
   h.update(struct.pack('<4h',v,s,t,m)+b[vi+v:vi+v+1]+b[vp+v*12:vp+(v+1)*12]+b[ni+n:ni+n+1]+b[np+n*12:np+(n+1)*12])
 return h.hexdigest()
def normalize(name,raw):
 read_pinned(name,raw);p=parse(raw,True);buf=bytearray(raw);ranges=[];proof=[]
 for part in p:
  n=part['normalCount'];ni,np=part['ni'],part['np'];order=part['order'];inv=[0]*n
  for j,old in enumerate(order):inv[old]=j
  check([order[inv[k]]for k in range(n)]==list(range(n)) and [inv[order[k]]for k in range(n)]==list(range(n)),'bijection')
  buf[ni:ni+n]=bytes(raw[ni+k]for k in order);buf[np:np+12*n]=b''.join(raw[np+12*k:np+12*(k+1)]for k in order);ranges.extend([(ni,ni+n),(np,np+12*n)])
  countfields=[];remaps=0
  for g in part['groups']:
   d=g['descriptor']+12;struct.pack_into('<i',buf,d,len(g['refs']));ranges.append((d,d+4));countfields.append({'offset':d,'old':g['count'],'new':len(g['refs']),'mat':g['mat'],'flags':g['flags']})
   for c,v,k,s,t,m in g['commands']:
    struct.pack_into('<h',buf,c+2,inv[k]);ranges.append((c+2,c+4));remaps+=inv[k]!=k
  proof.append({'part':part['part'],'normalCount':n,'oldDeclaredSum':sum(g['count']for g in part['groups']),'correctedDeclaredSum':n,'oldScratchExcess':max(0,sum(g['count']for g in part['groups'])-16384),'permutationSlots':sum(x!=j for j,x in enumerate(order)),'commandRemaps':remaps,'fields':countfields,'oldCornerDigest':semantic_digest(raw,part)})
 out=bytes(buf);new=parse(out,False);check(len(out)==len(raw)and len(new)==len(p),'unchanged native length/body count');rev=bytearray(out)
 for o,a,q in zip(p,new,proof):
  q['newCornerDigest']=semantic_digest(out,a);check(q['oldCornerDigest']==q['newCornerDigest'],'corner semantic identity');n=o['normalCount'];ni,np=o['ni'],o['np'];order=o['order'];check(n==a['normalCount']and ni==a['ni']and np==a['np'],'same true spans')
  # Independent reverse using inverse permutation from corrected bytes and old descriptor counts.
  for k,orig in enumerate(order):rev[ni+orig]=out[ni+k];rev[np+12*orig:np+12*(orig+1)]=out[np+12*k:np+12*(k+1)]
  for og,ag in zip(o['groups'],a['groups']):
   check(og['mat']==ag['mat']and og['flags']==ag['flags']and len(og['commands'])==len(ag['commands']),'same texture material/order')
   struct.pack_into('<i',rev,ag['descriptor']+12,og['count'])
   for x,y in zip(og['commands'],ag['commands']):
    check(x[0]==y[0]and x[1]==y[1]and x[3:]==y[3:]and order[y[2]]==x[2],'corner mapping');struct.pack_into('<h',rev,y[0]+2,order[y[2]])
 check(bytes(rev)==raw,'exact reversible native body');allowed=bytearray(len(raw))
 for a,z in ranges:allowed[a:z]=b'\1'*(z-a)
 diff=[i for i,(x,y)in enumerate(zip(raw,out))if x!=y];check(diff and all(allowed[i]for i in diff),'byte diff escape')
 return out,{'name':name,'oldSHA':H(raw),'oldGitBlob':G(raw),'newSHA':H(out),'bytes':len(out),'changedByteCount':len(diff),'changedByteOffsetsSHA':H(b''.join(struct.pack('<I',i)for i in diff)),'allowedSpans':ranges,'parts':proof,'reverseExact':True,'exactPerCornerSemanticIdentity':True,'noOtherChanges':True}
