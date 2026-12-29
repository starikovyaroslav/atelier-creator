"""Exact isolated package idempotency and fail-closed safety fixtures, no browser/production."""
if not __debug__:raise RuntimeError('Assertions must remain enabled')
import argparse,hashlib,json,os,pathlib,shutil,stat,sys,tempfile
from pathlib import Path
HERE=Path(__file__).absolute().parent;sys.path.insert(0,str(HERE.parent.parent))
from arrakis_r63h_package import apply_arrakis_r63h_to_output,read_transport,need,H,AP,PP
from stage_arrakis_r63h_release import stage

def snapshot(root):
 r=Path(root);rows={}
 for f in [r,*r.rglob('*')]:
  s=f.lstat();v={'inode':s.st_ino,'mode':s.st_mode,'mtime':s.st_mtime_ns,'links':s.st_nlink,'size':s.st_size}
  if stat.S_ISREG(s.st_mode):v['sha']=H(f.read_bytes())
  if stat.S_ISLNK(s.st_mode):v['target']=os.readlink(f)
  rows[str(f.relative_to(r))]=v
 return rows

def run(base,donors,writer_path):
 base=Path(base).absolute();donors=Path(donors).absolute();writer_path=Path(writer_path).absolute();proof={};source_png=HERE/'original-imagegen-sky.png';_,_,original,_=read_transport(base)
 with tempfile.TemporaryDirectory(prefix='r63h-package-fixture-')as tmp:
  t=Path(tmp);src=t/'donor';shutil.copytree(donors,src);source_before=snapshot(src)
  def make(name='out'):
   x=t/name;(x/'xash').mkdir(parents=True);shutil.copytree(base/'xash/transport',x/'xash/transport');return x
  out=make();before=snapshot(out);r=apply_arrakis_r63h_to_output(out,src,writer_path);need(r['status']=='corrected','all old correction');after=snapshot(out);oldstats=before;need((out/AP).stat().st_ino!=oldstats[AP]['inode'] and (out/PP).stat().st_ino!=oldstats[PP]['inode'],'fresh inodes');r2=apply_arrakis_r63h_to_output(out,src,writer_path);need(r2['status']=='already-corrected-no-write' and snapshot(out)==after,'exact corrected no-write');_,_,corrected,_=read_transport(out);need({k for k in corrected if corrected[k]!=original[k]}=={AP,PP},'exact two changed payloads');proof['allOldAndIdempotent']='PASS';need(snapshot(src)==source_before,'source donor unchanged')
  tests={}
  def bad(name,mutate=None,extra=None):
   fixture=make('case-'+name);d=t/('donor-'+name);shutil.copytree(donors,d);sd=t/('source-'+name);sd.mkdir();png=sd/'source.png';shutil.copyfile(source_png,png);wd=t/('writer-'+name);wd.mkdir();w=wd/'production_manifest.py';shutil.copyfile(writer_path,w)
   if mutate:mutate(fixture,d,png,w)
   before=snapshot(fixture);ds=snapshot(d);ps=snapshot(png);ws=snapshot(w)
   try:
    if extra:extra(fixture,d,png,w)
    else:apply_arrakis_r63h_to_output(fixture,d,w,png)
   except (AssertionError,ValueError,FileNotFoundError,NotADirectoryError,IsADirectoryError)as e:
    expected={'mixed-new-sky-old-profile':'mixed, corrupted or unknown','mixed-new-profile-old-sky':'mixed, corrupted or unknown','bad-sky-byte':'mixed, corrupted or unknown','bad-profile-byte':'mixed, corrupted or unknown','extra-transport':'unexpected/missing transport','missing-transport':'unexpected/missing transport','other-pack-corrupt':'Material archive hash/size mismatch','output-symlink':'nonregular or hard-linked','output-hardlink':'nonregular or hard-linked','corrupt-original-sky':'source identity','missing-original-sky':'unexpected/missing tracked source','extra-original-sky':'unexpected/missing tracked source','corrupt-depth':'source identity','corrupt-source-code':'source identity','corrupt-image':'source identity','corrupt-writer':'authoritative transport writer identity','donor-symlink':'nonregular or hard-linked','donor-hardlink':'nonregular or hard-linked','unsafe-traversal':'unsafe traversal','donor-output-overlap':'source/output overlap','source-output-overlap':'source/output overlap'}[name];need(expected in str(e),'wrong rejection reason '+name+': '+str(e));reason=str(e)
   else:raise AssertionError('unsafe fixture accepted: '+name)
   need(snapshot(fixture)==before and snapshot(d)==ds and snapshot(png)==ps and snapshot(w)==ws,'failed fixture wrote bytes/inode/metadata: '+name);tests[name]={'status':'rejected-no-write','reason':reason}
  def mix(k):return lambda f,d,p,w:(f/k).write_bytes(corrected[k])
  bad('mixed-new-sky-old-profile',mix(AP));bad('mixed-new-profile-old-sky',mix(PP));bad('bad-sky-byte',lambda f,d,p,w:(f/AP).write_bytes(b'bad'));bad('bad-profile-byte',lambda f,d,p,w:(f/PP).write_bytes(b'bad'))
  bad('extra-transport',lambda f,d,p,w:(f/'xash/transport/extra.zip').write_bytes(b'extra'));bad('missing-transport',lambda f,d,p,w:(f/AP).unlink());bad('other-pack-corrupt',lambda f,d,p,w:(f/'xash/transport/lab-materials.zip').write_bytes(b'bad'))
  def link_out(f,d,p,w,hard=False):
   v=f/AP;source=base/AP
   if hard:source=f/'independent-sky.bin';shutil.copyfile(v,source)
   v.unlink();(os.link if hard else os.symlink)(source,v)
  bad('output-symlink',lambda f,d,p,w:link_out(f,d,p,w));bad('output-hardlink',lambda f,d,p,w:link_out(f,d,p,w,True))
  bad('corrupt-original-sky',lambda f,d,p,w:(d/'sky/arrakisft.tga').write_bytes(b'bad'));bad('missing-original-sky',lambda f,d,p,w:(d/'sky/arrakisft.tga').unlink());bad('extra-original-sky',lambda f,d,p,w:(d/'sky/fake.tga').write_bytes(b'bad'));bad('corrupt-depth',lambda f,d,p,w:(d/'sky-depth-audit.npz').write_bytes(b'bad'));bad('corrupt-source-code',lambda f,d,p,w:(d/'build_geological_horizon.py').write_bytes(b'bad'))
  bad('corrupt-image',lambda f,d,p,w:p.write_bytes(b'bad'));bad('corrupt-writer',lambda f,d,p,w:w.write_bytes(b'bad'))
  def link_donor(f,d,p,w,hard=False):v=d/'sky/arrakisft.tga';v.unlink();(os.link if hard else os.symlink)(donors/'sky/arrakisft.tga',v)
  # For hardlink fixture, link an independent temp source file, never original donor.
  bad('donor-symlink',lambda f,d,p,w:link_donor(f,d,p,w));
  def hard_donor(f,d,p,w):v=d/'sky/arrakisft.tga';tmp=d/'other.tga';shutil.copyfile(v,tmp);v.unlink();os.link(tmp,v)
  bad('donor-hardlink',hard_donor)
  bad('unsafe-traversal',extra=lambda f,d,p,w:apply_arrakis_r63h_to_output(f/'..'/f.name,d,w,p));bad('donor-output-overlap',extra=lambda f,d,p,w:apply_arrakis_r63h_to_output(f,f,w,p));bad('source-output-overlap',extra=lambda f,d,p,w:apply_arrakis_r63h_to_output(f,d,w,f/'xash/transport'/p.name))
  # Stage rejects overlap, existing destination, and invalid incomplete base before output creation.
  incomplete=t/'incomplete';incomplete.mkdir();target=t/'never-created';snap=snapshot(incomplete)
  try:stage(incomplete,target,src,writer_path)
  except (AssertionError,ValueError,KeyError,FileNotFoundError):pass
  else:raise AssertionError('invalid stage base accepted')
  need(not target.exists() and snapshot(incomplete)==snap,'stage invalid base no write');tests['stage-invalid-base']='rejected-no-write'
  try:stage(base,out,src,writer_path)
  except (AssertionError,ValueError):pass
  else:raise AssertionError('existing stage destination accepted')
  need(snapshot(out)==after,'existing stage destination unchanged');tests['stage-existing-output']='rejected-no-write'
  proof['negativeTests']=tests;proof['sourceImmutable']=snapshot(src)==source_before
 return proof
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',required=True,type=Path);p.add_argument('--donors',type=Path,default=HERE.parent/'arrakis-r12');p.add_argument('--manifest-writer',type=Path,default=HERE.parent/'material-transport/production_manifest.py');a=p.parse_args();print(json.dumps(run(a.base,a.donors,a.manifest_writer),indent=2))
