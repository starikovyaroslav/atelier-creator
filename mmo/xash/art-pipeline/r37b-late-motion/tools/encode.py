"""Studio v10 late role variants. Build only new action streams, preserving other offsets and scales."""
from skin import *
def channel(Q):
 if not Q.any():return b''
 assert 1<len(Q)<255 and Q.min()>=-32768 and Q.max()<=32767
 a=Q[:1] if (Q==Q[0]).all() else Q
 return bytes((len(a),len(Q)))+a.astype('<i2').tobytes()
def stream(Q):
 n=Q.shape[1];out=bytearray(n*12);table={};big=0
 for i in range(n):
  for j in range(6):
   s=channel(Q[:,i,j])
   if not s:continue
   if s not in table:table[s]=len(out);out+=s
   off=table[s]-12*i;assert 0<off<=65535;big=max(big,off)
   struct.pack_into('<H',out,12*i+2*j,off)
 out+=bytes((-len(out))%4);return out,big
def encode(D,style):
 m=Model(D,style);src=np.load('kit/'+style+'.npz');js=json.load(open('kit/'+style+'.json'))
 buf=bytearray(m.b);offset=struct.unpack_from('<i',buf,168)[0]
 checks={}
 for tag in js:
  i=int(tag);e=js[tag];s=offset+176*i;v=src[tag];q=np.rint((v-m.rest)/m.scales)
  assert np.isfinite(v).all() and q.min()>=-32768 and q.max()<=32767
  chunk,largest=stream(q)
  buf[s:s+32]=e['name'].encode().ljust(32,b'\0')
  struct.pack_into('<fi',buf,s+32,e['fps'],int(i in (0,1)))
  struct.pack_into('<i',buf,s+56,e['frames'])
  struct.pack_into('<i',buf,s+124,len(buf))
  # Conservative standing bounds for all directions of the quarter turn.
  struct.pack_into('<6f',buf,s+96,-30,-30,-2,30,30,76)
  buf.extend(chunk)
  checks[tag]=dict(min=int(q.min()),max=int(q.max()),maxOffset=largest,streamBytes=len(chunk))
 struct.pack_into('<i',buf,72,len(buf))
 h=sha256(buf).hexdigest();file='a_'+h[:20]+'.mdl';Path('native',file).write_bytes(buf)
 r=dict(style=style+'-late37b',sourceStyle=style,sourceSHA=m.e['sha'],file=file,sha=h,bytes=len(buf),bones=m.n,sequences=17,stride=1.0,draw=[p['drawCommandVertices'] for p in m.e['parts']],clips={k:{a:b for a,b in v.items() if a in ['name','frames','fps']} for k,v in js.items()})
 n=Model(D,style,r);assert n.names==m.names and np.array_equal(n.scales,m.scales)
 mask=np.ones(len(m.b),bool);mask[72:76]=False
 for i in range(17):
  if str(i) in js:
   k=str(i);p=offset+i*176
   for a,b in [(0,40),(56,60),(96,120),(124,128)]:mask[p+a:p+b]=False
   assert abs(n.tracks[i]-src[k]).max()<.0021 and (abs(n.tracks[i]-src[k])<=.500001*m.scales).all()
   checks[k]['maxRotationErrorDeg']=float(np.rad2deg(abs(n.tracks[i][:,:,3:]-src[k][:,:,3:]).max()))
   checks[k]['maxTranslationErrorMM']=float(abs(n.tracks[i][:,:,:3]-src[k][:,:,:3]).max()/36*1000)
  else:assert np.array_equal(n.tracks[i],m.tracks[i])
 assert np.array_equal(np.frombuffer(m.b,'u1')[mask],np.frombuffer(buf,'u1',len(mask))[mask])
 assert (n.ids==m.ids).all() and (n.w==m.w).all()
 print(style,len(buf),h[:20])
 return r,dict(preserved=int(mask.sum()),sourceSize=len(mask),checks=checks)
if __name__=='__main__':
 entries=[];proof={}
 for style in roles[2:]:
  e,p=encode(sys.argv[1],style);entries.append(e);proof[style]=p
 Path('native/manifest.json').write_text(json.dumps(dict(version=1,id='r37b',models=entries),indent=2)+'\n')
 Path('proof/encoder.json').write_text(json.dumps(proof,indent=2)+'\n')
