"""Exact R63h sky-only isolated post-package overlay; no source or live edits."""
if not __debug__:raise RuntimeError('Assertions must remain enabled')
import hashlib,json,os,stat,tempfile,importlib.util,io,types,sys
from pathlib import Path
HERE=Path(__file__).absolute().parent
SOURCE=HERE/'art-pipeline/arrakis-r63h/build_sky_fusion.py'
sys.dont_write_bytecode=True
sp=importlib.util.spec_from_file_location('_hive_r63h_sky_source',SOURCE);fusion=importlib.util.module_from_spec(sp);sp.loader.exec_module(fusion)
H=fusion.H;G=fusion.G;need=fusion.need;normal_directory=fusion.normal_directory;regular_file=fusion.regular_file;read_safe=fusion.read_safe;stat_key=fusion.stat_key;PINS=fusion.PINS
AP='xash/transport/arrakis-sky.zip';PP='xash/transport/material-packs.json';BM='hive-build-manifest.json';SM='shift-lab-manifest.json'
PACKS=('shift-materials-01.zip','shift-materials-02.zip','arrakis-materials.zip','arrakis-sky.zip','atrium-materials.zip','lab-materials.zip')
NAMES=set(PACKS)|{'material-packs.json'}
fmt=lambda j:(json.dumps(j,ensure_ascii=False,indent=2)+'\n').encode()
def disjoint(a,b):need(a!=b and not a.is_relative_to(b) and not b.is_relative_to(a),'source/output overlap')
def load_writer(path):
 p=Path(path).absolute();raw=read_safe(p);need(fusion.pinned(raw,PINS['trackedInputs']['mmo/xash/art-pipeline/material-transport/production_manifest.py']),'authoritative transport writer identity');s=importlib.util.spec_from_file_location('_hive_r63h_transport_writer',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class MemFile(io.BytesIO):
 def stat(self):return types.SimpleNamespace(st_size=len(self.getvalue()))
 def read_text(self):return self.getvalue().decode()
class MemRoot:
 def __init__(self,t):self.t=t
 def __truediv__(self,p):return MemFile(self.t[str(p)])
def check_transport(writer,table):
 rec={p:{'path':p,'bytes':len(b),'sha256':H(b)}for p,b in table.items()};return writer.transport_records(MemRoot(table),rec)
def read_transport(output):
 out=normal_directory(output);dest=normal_directory(out/'xash/transport');need({x.name for x in dest.iterdir()}==NAMES,'unexpected/missing transport path');files={};stats={}
 for f in sorted(NAMES):
  p=dest/f;stats['xash/transport/'+f]=stat_key(p);files['xash/transport/'+f]=read_safe(p)
 need(len(set((x[0],x[1]) for x in stats.values()))==len(stats),'transport inode alias');return out,dest,files,stats
def derive_pair(current,result,writer):
 old_pair=(PINS['baseArchive']['sha256'],PINS['oldProfile']);new_pair=(PINS['correctedArchive']['sha256'],PINS['newProfile']);pair=(H(current[AP]),H(current[PP]));need(pair in (old_pair,new_pair),'mixed, corrupted or unknown sky/profile; no writes performed')
 if pair==old_pair:
  old=current[PP];need(current[AP]==result['oldArchive'],'original packed donor bytes')
 else:
  need(current[AP]==result['archive'],'corrected packed source bytes');old=fusion.reverse_profile(current[PP],result['originalMembers'])
 profile=fusion.profile(old,result['archive'],result['members']);oldtable={**current,AP:result['oldArchive'],PP:old};newtable={**current,AP:result['archive'],PP:profile};lo,so=check_transport(writer,oldtable);ln,sn=check_transport(writer,newtable)
 need(len(lo)==len(ln)==173 and sum(lo[k]!=ln[k]for k in lo)==5 and all(lo[k]['bytes']==ln[k]['bytes']for k in lo),'exact logical material closure');need(so['physicalArchiveBytes']==64727923 and sn['physicalArchiveBytes']==65419128 and so['logicalMaterialBytes']==sn['logicalMaterialBytes']==154420827,'exact physical/logical budget');need({k for k in oldtable if oldtable[k]!=newtable[k]}=={AP,PP},'exact two payload entries')
 return oldtable,newtable,so,sn,pair==new_pair
def apply_arrakis_r63h_to_output(output,donor_root,writer_path=HERE/'art-pipeline/material-transport/production_manifest.py',source_png=HERE/'art-pipeline/arrakis-r63h/original-imagegen-sky.png'):
 """Apply after transport pack is present. Exact corrected pair is no-write, invalid pair fails closed."""
 out,dest,current,stats=read_transport(output);donor=normal_directory(donor_root);disjoint(out,donor);disjoint(out,normal_directory(Path(source_png).absolute().parent));disjoint(out,normal_directory(Path(writer_path).absolute().parent));disjoint(out,normal_directory(HERE.parent.parent))
 # Fail invalid representation before creating even a temporary output file.
 pair=(H(current[AP]),H(current[PP]));need(pair in ((PINS['baseArchive']['sha256'],PINS['oldProfile']),(PINS['correctedArchive']['sha256'],PINS['newProfile'])),'mixed, corrupted or unknown sky/profile; no writes performed')
 writer=load_writer(writer_path);result=fusion.derive(donor,source_png);old,new,so,sn,already=derive_pair(current,result,writer)
 need(read_transport(out)[2:]==(current,stats),'output changed during source preparation')
 if already:
  need(current==new,'exact corrected bytes');return {'status':'already-corrected-no-write','changed':[],'skySHA':H(new[AP]),'profileSHA':H(new[PP]),'transport':sn,'sourceProof':result['proof']}
 need(current==old,'exact old bytes');temps={}
 try:
  for key in (AP,PP):
   fd,n=tempfile.mkstemp(prefix='.r63h-fresh-',dir=dest);t=Path(n);temps[key]=t
   with os.fdopen(fd,'wb')as f:
    os.fchmod(f.fileno(),stat.S_IMODE(regular_file(out/key).st_mode));f.write(new[key]);f.flush();os.fsync(f.fileno())
   need(regular_file(t).st_ino!=stats[key][1]and read_safe(t)==new[key],'fresh exact candidate inode')
  # The source of all prospective new bytes and the complete original input set
  # were validated before any file replacement. Isolated output only.
  for key in current:need(stat_key(out/key)==stats[key]and read_safe(out/key)==current[key],'output changed during staging')
  for key in (AP,PP):os.replace(temps[key],out/key);temps.pop(key)
  _,_,actual,after=read_transport(out);need(actual==new and all(after[k][0:2]!=stats[k][0:2]for k in (AP,PP))and all(after[k]==stats[k]for k in current if k not in (AP,PP)),'exact changed bytes and fresh inodes')
 finally:
  for t in temps.values():t.unlink(missing_ok=True)
 return {'status':'corrected','changed':[AP,PP],'skySHA':H(new[AP]),'profileSHA':H(new[PP]),'transport':sn,'sourceProof':result['proof']}
