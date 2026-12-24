"""Isolated renderer comparator: read only verified authored BSP/Studio
models from the local QA candidate. No external game data or recordings."""
import argparse,hashlib,json,math,re,struct
from pathlib import Path
import numpy as np
from PIL import Image
C=np.array([[1,0,0],[0,0,1],[0,-1,0]],dtype=np.float64)
def vec(v):return (C@np.asarray(v,dtype=float)/36).round(5).tolist()
def normal(v):return (C@np.asarray(v,dtype=float)).round(5).tolist()
def rd(b,fmt,off):return struct.unpack_from('<'+fmt,b,off)
def text(b,off,n):return b[off:off+n].split(b'\0')[0].decode('ascii',errors='strict')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save_json(p,x):p.write_text(json.dumps(x,separators=(',',':'),ensure_ascii=False))
def export_bsp(path,out,materials):
 b=path.read_bytes();assert rd(b,'i',0)[0]==30
 lumps=[rd(b,'ii',4+i*8) for i in range(15)]
 for offset,length in lumps:assert 0<=offset<=len(b) and 0<=length<=len(b)-offset
 def table(index,fmt):off,size=lumps[index];width=struct.calcsize('<'+fmt);assert size%width==0;return [rd(b,fmt,off+i) for i in range(0,size,width)]
 planes=table(1,'ffffi');verts=table(3,'fff');texinfo=table(6,'8fii');faces=table(7,'Hhihh4Bi');edges=table(12,'HH');surf=table(13,'i')
 o,size=lumps[2];tex=[]
 for i in range(rd(b,'i',o)[0]):
  t=rd(b,'i',o+4+i*4)[0]
  tex.append((text(b,o+t,16),*rd(b,'II',o+t+16)) if t>=0 else ('NULL',1,1))
 groups={}
 for plane,side,first,count,ti,*_ in faces:
  if count<3:continue
  txt=texinfo[ti];name,w,h=tex[txt[8]]
  if not (materials/(name+'.tga')).is_file():continue
  g=groups.setdefault(name,{'position':[],'normal':[],'uv':[],'indices':[]});start=len(g['position'])//3
  n=np.asarray(planes[plane][:3])*(-1 if side else 1)
  for i in range(count):
   edge=surf[first+i][0];v=verts[edges[abs(edge)][0 if edge>=0 else 1]]
   g['position']+=vec(v);g['normal']+=normal(n);g['uv'] += [round((sum(v[k]*txt[k] for k in range(3))+txt[3])/w,6),round((sum(v[k]*txt[4+k] for k in range(3))+txt[7])/h,6)]
  for i in range(1,count-1):g['indices'] += [start,start+i,start+i+1]
 for name,g in groups.items():
  for suffix in ('','_normal','_luma'):
   p=materials/(name+suffix+'.tga')
   if p.is_file():Image.open(p).convert('RGB').save(out/(name+suffix+'.png'))
  g['normalMap']=(out/(name+'_normal.png')).exists();g['luma']=(out/(name+'_luma.png')).exists()
 entities=b[lumps[0][0]:sum(lumps[0])].decode('ascii',errors='replace');es=[dict(re.findall(r'"([^"]+)"\s+"([^"]+)"',x)) for x in re.findall(r'\{([^{}]*)\}',entities)];targets={e.get('targetname'):e for e in es if e.get('targetname')};lights=[]
 for e in es:
  if e.get('classname') not in ('light','light_spot') or 'origin' not in e:continue
  c=[float(x) for x in e.get('_light','255 255 255 200').split()];c=([255,255,255]+c) if len(c)==1 else c
  light={'type':e['classname'],'position':vec([float(x) for x in e['origin'].split()]),'rgb':c[:3],'power':c[3] if len(c)>3 else 200}
  t=targets.get(e.get('target'))
  if t and t.get('origin'):light['target']=vec([float(x) for x in t['origin'].split()])
  lights.append(light)
 assert len(groups)>8
 return {'groups':groups,'lights':lights,'sha256':sha(path),'faces':len(faces),'triangles':sum(len(g['indices'])//3 for g in groups.values())}
def matrix(t,a):
 x,y,z=a;cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
 r=np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
 m=np.eye(4);m[:3,:3]=r;m[:3,3]=t;return m
def export_mdl(path,out,name,expected):
 b=path.read_bytes();assert sha(path)==expected and b[:4]==b'IDST' and rd(b,'i',4)[0]==10 and rd(b,'i',72)[0]==len(b)
 nb,bo=rd(b,'2i',140);assert 1<=nb<=32
 bones=[]
 for i in range(nb):
  o=bo+i*112;parent=rd(b,'i',o+32)[0];assert -1<=parent<i;bones.append((parent,rd(b,'6f',o+64),rd(b,'6f',o+88)))
 nq,qo=rd(b,'2i',164);assert 1<=nq<=32
 frames={}
 for seq in range(nq):
  so=qo+seq*176;count=rd(b,'i',so+56)[0];ao=rd(b,'i',so+124)[0];assert 1<=count<=100
  if seq not in (0,1,2,4,5,11,12,13,14,15,16):continue
  result=[] 
  for f in range(count):
   world=[]
   for bi,(parent,values,scale) in enumerate(bones):
    vals=list(values);offsets=rd(b,'6H',ao+bi*12)
    for ch,rel in enumerate(offsets):
     if rel:
      pos=ao+bi*12+rel;valid,total=rd(b,'BB',pos)
      # Original writer encodes one bounded single run per channel.
      assert total>=count and valid>=count
      vals[ch]+=rd(b,'h',pos+2+2*f)[0]*scale[ch]
    m=matrix(vals[:3],vals[3:]);world.append(world[parent]@m if parent>=0 else m)
   # Convert transforms to reference metres + basis. Store rows for CPU skinning.
   result.append([np.column_stack((C@m[:3,:3]@C.T,C@m[:3,3]/36)).reshape(-1).round(6).tolist() for m in world])
  frames[str(seq)]={'fps':rd(b,'f',so+32)[0],'frames':result}
 nt,to=rd(b,'2i',180);assert 0<nt<=100;textures=[]
 for i in range(nt):
  o=to+i*80;flags,w,h,pos=rd(b,'4i',o+64);assert 0<w<=512 and 0<h<=512
  raw=np.frombuffer(b,dtype=np.uint8,count=w*h,offset=pos).reshape(h,w)
  pal=np.frombuffer(b,dtype=np.uint8,count=768,offset=pos+w*h).reshape(256,3)
  rgb=pal[raw];alpha=np.where(raw==255,0,255).astype(np.uint8) if flags&64 else np.full((h,w),255,np.uint8)
  file=name+'-tex-'+str(i)+'.png';Image.fromarray(np.dstack((rgb,alpha))).save(out/file);textures.append({'file':file,'w':w,'h':h,'masked':bool(flags&64),'fullbright':bool(flags&4)})
 nskin,nfam,skin=rd(b,'3i',192);assert nfam>=1
 nparts,bp=rd(b,'2i',204);assert 1<=nparts<=32;groups={}
 for i in range(nparts):
  base=bp+i*76;assert rd(b,'i',base+64)[0]==1
  m=rd(b,'i',base+72)[0];nm,mo,nv,vi,vp,nn,ni,np_=rd(b,'8i',m+72);assert nv<=1800 and nn<=1800 and nm<=100
  for j in range(nm):
   count,ptr,sref,_,_=rd(b,'5i',mo+j*20);assert count<=16000 and sref<nskin
   tex=rd(b,'h',skin+sref*2)[0];t=textures[tex]
   group=groups.setdefault(tex,{'position':[],'normal':[],'uv':[],'bone':[],'normalBone':[],'indices':[],'texture':tex});unique={}
   actual=0
   while True:
    n=rd(b,'h',ptr)[0];ptr+=2
    if n==0:break
    ids=[]
    for k in range(abs(n)):
     v,no,u,vv=rd(b,'4h',ptr);ptr+=8;assert 0<=v<nv and 0<=no<nn
     tok=(v,no,u,vv)
     if tok not in unique:
      unique[tok]=len(group['position'])//3;group['position']+=vec(rd(b,'3f',vp+v*12));group['normal']+=normal(rd(b,'3f',np_+no*12));group['bone'].append(b[vi+v]);group['normalBone'].append(b[ni+no]);group['uv']+=[round(u/t['w'],6),round(vv/t['h'],6)]
     ids.append(unique[tok])
    for k in range(2,len(ids)):
     tri=[ids[0],ids[k-1],ids[k]] if n<0 else ([ids[k-2],ids[k-1],ids[k]] if k%2==0 else [ids[k-1],ids[k-2],ids[k]])
     group['indices']+=tri;actual+=1
   assert actual==count
 model={'sha256':expected,'textures':textures,'groups':list(groups.values()),'frames':frames,'triangles':sum(len(g['indices'])//3 for g in groups.values())}
 save_json(out/(name+'.json'),model);return {'file':name+'.json','triangles':model['triangles'],'sha256':expected}
def main(candidate,out):
 candidate=candidate.resolve();out.mkdir(parents=True,exist_ok=True);d=candidate/'xash/shift';manifest=json.loads((candidate/'shift-lab-manifest.json').read_text());bsp=d/'hive_shift_vii_art.bsp';assert sha(bsp)==manifest['changedFiles']['xash/shift/hive_shift_vii_art.bsp']
 world=export_bsp(bsp,out,d/'materials');save_json(out/'world.json',world)
 actors=[];props=[]
 for a in json.loads((d/'cast/manifest.json').read_text()):
  if a['style']=='default':continue
  e=export_mdl(d/'cast'/a['file'],out,a['style'],a['sha']);actors.append({'style':a['style'],**e})
 for a in json.loads((d/'hero/manifest.json').read_text())['entries']:
  e=export_mdl(d/'hero'/a['file'],out,a['id'],a['sha256']);props.append({'id':a['id'],'anchor':a['anchor'],**e})
 s=candidate/'xash/atrium/fx/atrium_steam.spr';b=s.read_bytes();assert b[:4]==b'IDSP' and rd(b,'ii',4)==(2,2);size=rd(b,'i',20)[0];palette_count=rd(b,'H',40)[0];pos=42+palette_count*3+20;pix=np.frombuffer(b,dtype=np.uint8,count=size*size,offset=pos).reshape(size,size);im=np.zeros((size,size,4),np.uint8);im[:,:,:3]=[185,194,191];im[:,:,3]=pix;Image.fromarray(im).save(out/'steam.png')
 save_json(out/'reference.json',{'source':world['sha256'],'camera':[0,64.03/36,547.47/36],'yaw':90,'actors':actors,'props':props,'triangles':world['triangles']})
 print({'worldTriangles':world['triangles'],'actorTriangles':sum(a['triangles'] for a in actors),'props':len(props),'actors':len(actors)})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('candidate',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.candidate,a.out)
