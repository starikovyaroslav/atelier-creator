"""Independent exact candidate interpretation, authoritative profile and ten negative checks."""
if not __debug__:raise RuntimeError('Assertions must remain enabled')
import argparse,copy,io,json,sys,zipfile,collections
from pathlib import Path
import numpy as np
import build_sky_fusion as fusion
HERE=Path(__file__).absolute().parent;sys.path.insert(0,str(HERE.parent.parent))
from arrakis_r63h_package import read_transport,load_writer,derive_pair,check_transport,AP,PP,need,H

def verify_candidate(archive,result,depth_raw,source_png):
 depth=np.load(io.BytesIO(depth_raw),allow_pickle=False);image=np.array(fusion.Image.open(io.BytesIO(source_png)).convert('RGB')).astype(np.float64);center,radius,_=fusion.circle_measure(image);config=(center,radius,fusion.tolinear(image));edges=collections.defaultdict(list);exact_source=[]
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  need(z.namelist()==list(fusion.NAMES) and z.testzip() is None,'exact member order/CRC')
  for n in z.namelist():
   info=z.getinfo(n);need(info.create_system==3 and info.external_attr==0x81a40000 and info.date_time==(1980,1,1,0,0,0) and info.compress_type==zipfile.ZIP_DEFLATED,'native ZIP member metadata')
   f=n[-6:-4];a=fusion.decode(result['originalMembers'][n]);b=fusion.decode(z.read(n));d=fusion.directions(f);_,el,theta=fusion.env(d);base,q,old,halo,disc=fusion.source_layers(d);mask=(el<=18)|(depth[f]>0)|(q==1);need(np.array_equal(a[mask],b[mask]),'protected source terrain/horizon/core changed');exact_source.append(np.array_equal(b,fusion.fused(d,a,depth[f],config)[0]))
   for side in range(4):
    for k in range(512):
     y,x=[(0,k),(511,k),(k,0),(k,511)][side]
     if side>=2 and k in (0,511):continue
     key=tuple(np.rint(d[y,x]*1e10).astype(np.int64));edges[key].append(tuple(int(v)for v in b[y,x]))
 need(collections.Counter(map(len,edges.values()))=={2:6120,3:8} and all(len(set(v))==1 for v in edges.values()),'native edge/corner exact');need(all(exact_source),'source fusion changed');need(H(archive)==fusion.PINS['correctedArchive']['sha256'],'exact accepted sky archive');return True

def run(base,donors,writer_path):
 _,_,current,_=read_transport(base);writer=load_writer(writer_path);result=fusion.derive(donors);old,new,so,sn,already=derive_pair(current,result,writer);need(not already,'exact original base for test');depth_raw=fusion.read_safe(Path(donors)/'sky-depth-audit.npz');source=fusion.read_safe(HERE/'original-imagegen-sky.png');verify_candidate(result['archive'],result,depth_raw,source)
 tests={}
 def neg(n,fn):
  try:fn()
  except (AssertionError,ValueError,KeyError,zipfile.BadZipFile):tests[n]='rejected'
  else:raise AssertionError(n)
 def alter_profile(mut):
  j=json.loads(new[PP]);g=next(q for q in j['groups']if q['id']=='sky');mut(g);return {**new,PP:(json.dumps(j,indent=2)+'\n').encode()}
 neg('wrong archive sha',lambda:check_transport(writer,alter_profile(lambda g:g.update(sha256='0'*64))))
 neg('wrong member sha',lambda:check_transport(writer,alter_profile(lambda g:g['members'][0].update(sha256='0'*64))))
 neg('wrong decoded size',lambda:check_transport(writer,alter_profile(lambda g:g.update(decodedBytes=g['decodedBytes']+1))))
 neg('missing member',lambda:check_transport(writer,alter_profile(lambda g:g['members'].pop())))
 neg('duplicate member',lambda:check_transport(writer,alter_profile(lambda g:g['members'].append(g['members'][0]))))
 def mutate(name,y,x,header=False):
  raw=dict(result['members']);n='arrakis'+name+'.tga';v=raw[n]
  if header:raw[n]=b'\x01'+v[1:]
  else:a=fusion.decode(v);a[y,x,0]^=1;raw[n]=fusion.encode(a,v)
  return fusion.pack(raw)
 neg('changed protected down pixel',lambda:verify_candidate(mutate('dn',256,256),result,depth_raw,source));d=fusion.directions('ft');q=fusion.source_layers(d)[1];cy,cx=np.argwhere(q==1)[0];neg('changed exact source disc core pixel',lambda:verify_candidate(mutate('ft',int(cy),int(cx)),result,depth_raw,source));_,el,th=fusion.env(d);cy,cx=np.argwhere((el>26)&(th>5)&(th<10))[0];neg('changed outer halo fusion pixel',lambda:verify_candidate(mutate('ft',int(cy),int(cx)),result,depth_raw,source));neg('broken edge pixel',lambda:verify_candidate(mutate('up',0,256),result,depth_raw,source));neg('wrong native TGA header',lambda:verify_candidate(mutate('bk',0,0,True),result,depth_raw,source));need(len(tests)==10,'ten required negatives')
 return {'status':'PASS','originalSourceExact':True,'exactCandidateIndependentInterpretation':True,'edges':6120,'corners':8,'oldTransport':so,'newTransport':sn,'negativeTests':tests,'sourceProof':result['proof']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',required=True,type=Path);p.add_argument('--donors',type=Path,default=HERE.parent/'arrakis-r12');p.add_argument('--manifest-writer',type=Path,default=HERE.parent/'material-transport/production_manifest.py');a=p.parse_args();print(json.dumps(run(a.base,a.donors,a.manifest_writer),indent=2))
