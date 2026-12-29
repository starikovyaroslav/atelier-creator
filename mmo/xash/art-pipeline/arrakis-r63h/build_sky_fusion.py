"""Original R63h frozen-source native sky layer fusion. No stage or source writes."""
if not __debug__:raise RuntimeError('Assertions must remain enabled')
import numpy as np,zipfile,io,json,hashlib,copy,sys,stat,os,zlib
from pathlib import Path
from PIL import Image
import PIL
N=512;SUN=np.array([.42380911697952056,-.7346691060847821,.5297613962244007])
HERE=Path(__file__).absolute().parent
H=lambda b:hashlib.sha256(b).hexdigest()
G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
HEADER=bytes.fromhex('000002000000000000000000000200021800');FOOTER=bytes.fromhex('000000000000000054525545564953494f4e2d5846494c452e00')
NAMES=tuple('arrakis'+f+'.tga' for f in ('bk','dn','ft','lf','rt','up'))
def need(x,msg):
 if not x:raise ValueError(msg)
def normal_directory(path):
 p=Path(path).absolute();need('..' not in p.parts,'unsafe traversal')
 for a in (*reversed(p.parents),p):need(stat.S_ISDIR(a.lstat().st_mode),'non-directory or symlink: '+str(a))
 return p
def regular_file(p):
 q=p.lstat();need(stat.S_ISREG(q.st_mode) and q.st_nlink==1,'nonregular or hard-linked file: '+str(p));return q
def read_safe(path):
 p=Path(path).absolute();normal_directory(p.parent);s=regular_file(p);b=p.read_bytes();t=regular_file(p);need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns) and len(b)==s.st_size,'source changed while reading');return b
def stat_key(p):
 s=regular_file(p);return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
def pinned(b,pin):return (len(b),H(b),G(b))==(pin['bytes'],pin['sha256'],pin['gitBlob'])
PINS=json.loads(read_safe(HERE/'pins.json'));need(PINS['currentMain']=='afbb3269e799ac14c61d3a583080a315c9c62572','wrong source parent pin')
def normalize(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def directions(f):
 q=np.linspace(-1,1,N);s,t=np.meshgrid(q,q[::-1]);o=np.ones_like(s);return normalize(np.stack(dict(rt=[o,-s,t],lf=[-o,s,t],bk=[s,o,t],ft=[-s,-o,t],up=[-t,-s,o],dn=[t,-s,-o])[f],axis=-1))
def smooth(a,b,x):
 q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def env(d):
 el=np.degrees(np.arcsin(d[...,2]));th=np.degrees(np.arccos(np.clip(d@SUN,-1,1)));return smooth(18,26,el),el,th
def circle_measure(im):
 c=np.array([(im.shape[1]-1)/2,(im.shape[0]-1)/2]);r0=min(c);a=np.linspace(0,2*np.pi,720,endpoint=False);rr=np.linspace(r0-12,r0+7,77);unit=np.stack([np.cos(a),np.sin(a)],axis=-1);xy=c[None,None,:]+rr[None,:,None]*unit[:,None,:];ix=np.rint(xy).astype(int);valid=(ix[:,:,0]>=0)&(ix[:,:,0]<im.shape[1])&(ix[:,:,1]>=0)&(ix[:,:,1]<im.shape[0]);ix=np.clip(ix,0,im.shape[0]-1);v=im[ix[:,:,1],ix[:,:,0]];g=np.linalg.norm(np.diff(v,axis=1),axis=2);g[~(valid[:,1:]&valid[:,:-1])]=0;k=np.argmax(g,axis=1);sel=(g[np.arange(len(a)),k]>8)&(np.abs(np.cos(a))<.97)&(np.abs(np.sin(a))<.97);R=rr[k[sel]];P=c+R[:,None]*unit[sel];A=np.column_stack([2*P,np.ones(len(P))]);bb=(P**2).sum(axis=1);sol=np.linalg.lstsq(A,bb,rcond=None)[0];r=(sol[2]+(sol[:2]**2).sum())**.5;err=np.linalg.norm(P-sol[:2],axis=1)-r
 assert sel.sum()>400 and np.max(np.abs(sol[:2]-c))<5 and abs(r-r0)<6 and np.max(abs(err))<6
 return sol[:2],r,{'usableBoundaryRays':int(sel.sum()),'center':sol[:2].tolist(),'radius':float(r),'residualAbsP50P95Max':np.quantile(abs(err),[.5,.95,1]).tolist(),'observedRMinMax':[float(R.min()),float(R.max())]}
def tolinear(x):
 x=np.asarray(x)/255.;return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def tosrgb(x):return np.where(x<=.0031308,12.92*x,1.055*np.power(x,1/2.4)-.055)*255
# Original image is mapped in fixed azimuthal-equidistant direction, +y down in source
# image (fixed north mapping), not rotated to optimize art. Linear-light bilinear sample.
def sample(d,config):
 CENTER,RADIUS,LI=config
 x,y,z=np.moveaxis(d,-1,0);r=(np.pi/2-np.arcsin(z))/(np.pi/2);den=np.sqrt(x*x+y*y);a=np.divide(x,den,out=np.zeros_like(x),where=den>0);b=np.divide(y,den,out=np.zeros_like(y),where=den>0)
 # protected lower hemisphere is never applied. Clamp at r=.8 for unused samples only.
 r=np.minimum(r,.8);sx=CENTER[0]+RADIUS*r*a;sy=CENTER[1]+RADIUS*r*b;assert sx.min()>=0 and sy.min()>=0 and sx.max()<LI.shape[1]-1 and sy.max()<LI.shape[0]-1
 x0=np.floor(sx).astype(int);y0=np.floor(sy).astype(int);tx=sx-x0;ty=sy-y0
 v=(1-ty[...,None])*((1-tx[...,None])*LI[y0,x0]+tx[...,None]*LI[y0,x0+1])+ty[...,None]*((1-tx[...,None])*LI[y0+1,x0]+tx[...,None]*LI[y0+1,x0+1])
 return v,r

# Original authoritative R12 lines 102-121, source blob0c394957a7765deeefad34a85636b63805748427.
# Its source-coded RGB sun coefficient, NOT measured radiance; retain the exact q and sun color.
R12_SUN=np.array([.424,-.735,.530]);R12_SUN/=np.linalg.norm(R12_SUN)
SUN_COLOR=np.array([251,235,191])
def source_layers(d):
 flat=d.reshape(-1,3);elevation=np.arcsin(flat[:,2]);az=np.arctan2(flat[:,1],flat[:,0]);f=smooth(0,1,(elevation+.035)/.98)
 zen=np.array([99,139,153],float);horizon=np.array([212,180,139],float);base=horizon+(zen-horizon)*f[:,None]
 light=np.maximum(0,flat@R12_SUN);base+=np.array([15,10,3])*light[:,None]**5
 dust=.10*np.exp(-((elevation-.12-.022*np.sin(3*az+.2))/.063)**2)+.08*np.exp(-((elevation-.39-.04*np.sin(2*az+1.6))/.035)**2)
 dust*=np.clip(.36+.24*np.sin(az*2+.6)+.40*light,0,1);base=base*(1-dust[:,None])+np.array([224,204,174])*dust[:,None]
 theta=np.arccos(np.clip(flat@R12_SUN,-1,1));halo=.21*np.exp(-(theta/.21)**2);disc=.84*np.exp(-(theta/.015)**8);q=np.clip(halo+disc,0,1)
 old=base*(1-q[:,None])+SUN_COLOR*q[:,None]
 low=smooth(0,1,(.072-elevation)/.205);depth=smooth(0,1,(-elevation+.02)/.32);variation=.9*np.sin(3*az+.5)+.6*np.cos(7*az+.2)+.55*np.sin(9*az+4*elevation);sand=np.array([185,157,117])+np.array([-18,-22,-25])*depth[:,None]+variation[:,None]*np.array([1.3,1.1,.8]);old=old*(1-low[:,None])+sand*low[:,None]
 shape=d.shape[:-1];return base.reshape(d.shape),q.reshape(shape),np.clip(old,0,255).reshape(d.shape),halo.reshape(shape),disc.reshape(shape)
def fused(d,a,dep,config):
 e,el,theta=env(d);base,q,old,halo,disc=source_layers(d);high=(el>18)&(dep==0);assert np.array_equal(a[high],np.rint(old[high]).astype(np.uint8));protect=~high|(q==1);e[~high]=0
 source,radius=sample(d,config);alpha=(.85*e)[...,None];cloudbase=tosrgb((1-alpha)*tolinear(base)+alpha*source);v=cloudbase*(1-q[...,None])+SUN_COLOR*q[...,None]
 assert np.isfinite(v).all() and v.min()>=-1e-8 and v.max()<=255+1e-8
 im=np.rint(np.clip(v,0,255)).astype(np.uint8);im[protect]=a[protect];assert np.array_equal(a[protect],im[protect]);return im,source,e,radius,protect,high,q,theta,halo,disc

def decode(b):
 assert len(b)==786476 and b[:18]==HEADER and b[-26:]==FOOTER
 return np.array(Image.open(io.BytesIO(b)).convert('RGB'))
def encode(im,b):return b[:18]+np.ascontiguousarray(im[::-1,:,::-1]).tobytes()+b[-26:]

def pack(raw):
 need(set(raw)==set(NAMES),'exact sky file set');out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as zz:
  for name in NAMES:
   zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=0x81a40000;zi.compress_type=zipfile.ZIP_DEFLATED;zz.writestr(zi,raw[name],compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 return out.getvalue()
def load_inputs(donor_root,source_png=HERE/'original-imagegen-sky.png'):
 donor=normal_directory(donor_root);sky=normal_directory(donor/'sky');need({x.name for x in sky.iterdir()}==set(NAMES),'unexpected/missing tracked source sky file')
 prefix='mmo/xash/art-pipeline/arrakis-r12/';files={name:sky/name for name in NAMES};files['sky-depth-audit.npz']=donor/'sky-depth-audit.npz';files['build_geological_horizon.py']=donor/'build_geological_horizon.py';files['original-imagegen-sky.png']=Path(source_png).absolute()
 stats={name:stat_key(path)for name,path in files.items()};raw={}
 for name,path in files.items():
  b=read_safe(path);pin=PINS['frozenArtSource'] if name=='original-imagegen-sky.png' else PINS['trackedInputs'][prefix+('sky/'if name in NAMES else '')+name];need(pinned(b,pin),'source identity: '+name);raw[name]=b
 need(len(set((x[0],x[1])for x in stats.values()))==len(stats),'source inode alias')
 original={name:raw[name]for name in NAMES};archive=pack(original);need((len(archive),H(archive))==(PINS['baseArchive']['bytes'],PINS['baseArchive']['sha256']),'exact old native sky ZIP reproduction')
 return raw,files,stats,archive
def derive(donor_root,source_png=HERE/'original-imagegen-sky.png'):
 raw,files,stats,old_archive=load_inputs(donor_root,source_png);im=np.array(Image.open(io.BytesIO(raw['original-imagegen-sky.png'])).convert('RGB')).astype(np.float64);need(im.shape==(1254,1254,3),'source image shape');center,radius,circle=circle_measure(im);config=(center,radius,tolinear(im));depth=np.load(io.BytesIO(raw['sky-depth-audit.npz']),allow_pickle=False);need(set(depth.files)=={'bk','dn','ft','lf','rt','up'},'depth witness roles');candidate={};edges={};proof={}
 for name in NAMES:
  f=name[-6:-4];b=raw[name];a=decode(b);d=directions(f);dep=depth[f];need(dep.shape==(512,512) and np.isfinite(dep).all(),'exact depth witness shape');result,source,e,r,protected,high,q,theta,halo,disc=fused(d,a,dep,config);encoded=encode(result,b);need(H(encoded)==PINS['correctedFaces'][name] and np.array_equal(decode(encoded),result),'exact candidate source face '+name);candidate[name]=encoded
  dif=np.max(np.abs(result.astype(int)-a.astype(int)),axis=2);proof[f]={'highOriginalExact':int(high.sum()),'discCoreExact':int((q==1).sum()),'protectedExact':int(protected.sum()),'changed':int((dif>0).sum()),'changedOuterHalo':int((high&(theta<14.3)&(q<1)&(dif>0)).sum())};need(not (dif[protected]>0).any(),'protected pixel changed')
  for side in range(4):
   for k in range(512):
    y,x=[(0,k),(511,k),(k,0),(k,511)][side]
    if side>=2 and k in (0,511):continue
    key=tuple(np.rint(d[y,x]*1e10).astype(np.int64));edges.setdefault(key,[]).append((result[y,x].tolist(),source[y,x].tolist(),float(e[y,x])))
 from collections import Counter
 count=Counter(map(len,edges.values()));need(count=={2:6120,3:8} and all(all(x[0]==v[0][0]for x in v)for v in edges.values()),'native edge/corner exact');fe=max(np.max(np.abs(np.asarray(x[1])-v[0][1]))for v in edges.values()for x in v);ee=max(abs(x[2]-v[0][2])for v in edges.values()for x in v);need(fe<1e-10 and ee<1e-10,'continuous source direction field')
 need(sum(x['highOriginalExact']for x in proof.values())==591208 and sum(x['discCoreExact']for x in proof.values())==62 and sum(x['protectedExact']for x in proof.values())==981718 and candidate['arrakisdn.tga']==raw['arrakisdn.tga'],'exact source/horizon/core/down')
 archive=pack(candidate);need((len(archive),H(archive))==(PINS['correctedArchive']['bytes'],PINS['correctedArchive']['sha256']) and len(archive)<=1048576,'exact tested candidate ZIP and hard cap');need(all(stat_key(path)==stats[name]and read_safe(path)==raw[name]for name,path in files.items()),'source inputs changed');return {'oldArchive':old_archive,'archive':archive,'members':candidate,'originalMembers':{k:raw[k]for k in NAMES},'proof':{'faces':proof,'edges':6120,'corners':8,'sourceFieldError':float(fe),'envelopeError':float(ee),'sourceCircle':circle,'sourceImmutable':True,'decoded':4718856}}
def profile(old,archive,members):
 need(H(old)==PINS['oldProfile'],'exact old source transport profile');before=json.loads(old);need((json.dumps(before,indent=2)+'\n').encode()==old,'old profile canonical');new=copy.deepcopy(before);g=next(q for q in new['groups']if q['id']=='sky');need(set(x['name']for x in g['members'])==set(members),'sky logical roles');g['bytes']=len(archive);g['sha256']=H(archive)
 for row in g['members']:need(row['bytes']==len(members[row['name']]),'logical member size');row['sha256']=H(members[row['name']])
 need(g['decodedBytes']==sum(map(len,members.values()))==4718856 and all(q==p for q,p in zip(new['groups'],before['groups'])if q['id']!='sky'),'other five group rows exact');b=(json.dumps(new,indent=2)+'\n').encode();need(H(b)==PINS['newProfile'] and len(b)==len(old)==31865,'exact corrected profile');return b
def reverse_profile(new,original):
 need(H(new)==PINS['newProfile'],'exact new transport profile');p=json.loads(new);g=next(q for q in p['groups']if q['id']=='sky');g['bytes']=PINS['baseArchive']['bytes'];g['sha256']=PINS['baseArchive']['sha256'];need(set(x['name']for x in g['members'])==set(original),'exact original member roles')
 for row in g['members']:row['sha256']=H(original[row['name']])
 old=(json.dumps(p,indent=2)+'\n').encode();need(H(old)==PINS['oldProfile'],'exact reverse original profile');return old
