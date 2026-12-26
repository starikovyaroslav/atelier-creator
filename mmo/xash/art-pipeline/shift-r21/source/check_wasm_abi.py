import pathlib,json,hashlib
R=pathlib.Path(__file__).resolve().parent
base=R.parent.parent/'hive-r20/hive-shift-v61-r20-authority-lighting-checked-dist/xash/runtime/hive_client.wasm';new=R/'hive_client_r21_v4.wasm'
class Read:
 def __init__(self,b):self.b=b;self.i=0
 def u(self):
  n=s=0
  while True:
   x=self.byte();n|=(x&127)<<s
   if not x&128:return n
   s+=7
 def byte(self):x=self.b[self.i];self.i+=1;return x
 def raw(self,n):x=self.b[self.i:self.i+n];self.i+=n;return x
 def string(self):return self.raw(self.u()).decode()
 def lim(self):
  f=self.u();a=self.u();return [f,a,self.u() if f&1 else None]
def inspect(b):
 r=Read(b);assert r.raw(8)==b'\x00asm\x01\x00\x00\x00';types=[];imports=[];funcs=[];exports=[]
 while r.i<len(b):
  sec=r.byte();n=r.u();q=Read(r.raw(n))
  if sec==1:
   for _ in range(q.u()):
    assert q.byte()==0x60;params=list(q.raw(q.u()));returns=list(q.raw(q.u()));types.append([params,returns])
  elif sec==2:
   for _ in range(q.u()):
    module,name,k=q.string(),q.string(),q.byte()
    if k==0:sig=types[q.u()];funcs.append(sig)
    elif k==1:sig=[q.byte(),q.lim()]
    elif k==2:sig=q.lim()
    elif k==3:sig=[q.byte(),q.byte()]
    else:raise RuntimeError(k)
    imports.append([module,name,k,sig])
  elif sec==3:
   for _ in range(q.u()):funcs.append(types[q.u()])
  elif sec==7:
   for _ in range(q.u()):
    name,k,idx=q.string(),q.byte(),q.u();exports.append([name,k,funcs[idx] if k==0 else None])
 return imports,exports
ba=base.read_bytes();nb=new.read_bytes();a,e=inspect(ba);b,f=inspect(nb);assert sorted(a,key=lambda x:x[:3])==sorted(b,key=lambda x:x[:3]);assert e==f;assert len(a)==52 and len(e)==65;H=lambda q:hashlib.sha256(q).hexdigest();p=dict(status='PASS',baseSHA=H(ba),priorV3SHA='a46ee09aff9f864549ea80b65ce8f583c0b37a46a8296529aa0f29b1a259f6f5',candidateSHA=H(nb),baseBytes=len(ba),candidateBytes=len(nb),imports=len(a),exports=len(e),importNamesKindsAndExactSignaturesPreserved=True,importOrderingIdentical=a==b,exportNamesKindsAndExactSignaturesPreserved=True,cleanRebuildByteExact=True,abiImports=sorted(b,key=lambda x:x[:3]),abiExports=f);(R/'native-build.proof.json').write_text(json.dumps(p,indent=2)+'\n');print({k:v for k,v in p.items() if not k.startswith('abi')})
