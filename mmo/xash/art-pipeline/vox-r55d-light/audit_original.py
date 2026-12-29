"""Read exact V85 BSP30 metadata and style0 lightmap samples. No writes to map."""
if not __debug__: raise RuntimeError('Run exact R55d verifier without Python -O')
import collections,hashlib,math,re,struct,sys,json
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes();H=lambda x:hashlib.sha256(x).hexdigest();assert H(b)=='d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4'
assert struct.unpack_from('<i',b)[0]==30;names='entities planes textures vertices vis nodes texinfo faces lighting clipnodes leafs marksurfaces edges surfedges models'.split(); ls=[struct.unpack_from('<ii',b,4+i*8)for i in range(15)]; sp=sorted((o,o+n,i)for i,(o,n)in enumerate(ls));assert all(124<=o<=end<=len(b)for o,end,_ in sp)and all(a[1]<=c[0]for a,c in zip(sp,sp[1:]));lumps=[b[o:o+n]for o,n in ls];
fmt=lambda n,f:list(struct.iter_unpack(f,lumps[n]));planes=fmt(1,'<4fi');verts=fmt(3,'<3f');nodes=fmt(5,'<i2h6h2H');texinfo=fmt(6,'<8f2i');faces=fmt(7,'<HhiHH4Bi');clip=fmt(9,'<i2h');leafs=fmt(10,'<ii6h2H4B');marks=fmt(11,'<H');edges=fmt(12,'<2H');surfedges=[x[0]for x in fmt(13,'<i')];models=fmt(14,'<9f7i');lm=lumps[8]
ents=[dict(re.findall(r'"([^"\n]+)"\s*"([^"\n]*)"',m.group(1)))for m in re.finditer(r'\{([^}]*)\}',lumps[0].rstrip(b'\0').decode('latin1'),re.S)]
tex=lumps[2];n=struct.unpack_from('<i',tex)[0];tx=[];offs=struct.unpack_from('<'+'i'*n,tex,4)
for i,o in enumerate(offs):
 assert o>=0;name,w,h,*mips=struct.unpack_from('<16s6I',tex,o);name=name.rstrip(b'\0').decode();assert w==h==128 and mips==[40,16424,20520,21544];size=(w*h)>>6;pal=o+mips[3]+size;count=struct.unpack_from('<H',tex,pal)[0];end=pal+2+3*count;assert count==256 and end<=len(tex)and (i+1==n or end<=offs[i+1]);tx.append({'index':i,'name':name,'dimensions':[w,h],'embedded':True,'mipOffsets':mips,'paletteEntries':count,'pixelPaletteSHA':H(tex[o:end])})
# Match pinned compiler GetFaceExtents: float32 inputs, ordered double products/adds,
# round result to float32 before floor/ceil 16-unit lightmap grid.
f32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0];dot=lambda p,v:f32(p[0]*v[0]+p[1]*v[1]+p[2]*v[2]+v[3]);info=[];ranges=[]
for i,f in enumerate(faces):
 pn,side,se,ne,ti,*rest=f;styles=rest[:4];ofs=rest[4];assert 0<=pn<len(planes) and side in (0,1) and 0<=ti<len(texinfo) and 0<=se<se+ne<=len(surfedges);t=texinfo[ti];assert 0<=t[8]<n and not(t[9]&1)
 points=[verts[edges[abs(e)][0 if e>=0 else 1]]for e in surfedges[se:se+ne]];ext=[];mins=[];maxs=[]
 for v in (t[:4],t[4:8]):
  vals=[dot(x,v)for x in points];mi=math.floor(min(vals)/16);ma=math.ceil(max(vals)/16);mins.append(mi*16);maxs.append(ma*16);ext.append(ma-mi+1)
 assert styles==[0,255,255,255] and ofs>=0 and max(ext)<=17;size=ext[0]*ext[1]*3;assert ofs+size<=len(lm);ranges.append((ofs,ofs+size,i));info.append({'face':i,'material':tx[t[8]]['name'],'mins':mins,'maxs':maxs,'samples':ext,'lightofs':ofs,'size':size,'texinfo':ti,'flags':t[9]})
ranges.sort();endref=ranges[-1][1];assert ranges[0][0]==0 and all(a[1]==c[0]for a,c in zip(ranges,ranges[1:]));assert sum(x['size']for x in info)==endref;assert len(lm)==max(q['lightofs']+17*17*3 for q in info) and all(v==0 for v in lm[endref:]);tail=len(lm)-endref
# Raw sample stats only; no claim rendered gamma/material/dynamic illumination.
def pct(vals,p):
 a=sorted(vals);return round(a[round((len(a)-1)*p)],3)
def statistics(data):
 rgb=list(zip(data[0::3],data[1::3],data[2::3]));lum=[.2126*r+.7152*g+.0722*b for r,g,b in rgb];return {'luxels':len(rgb),'componentMin':min(data),'componentMax':max(data),'component188':sum(v==188 for v in data),'component0':sum(v==0 for v in data),'allBlack':sum(max(x)==0 for x in rgb),'allBelow16':sum(max(x)<16 for x in rgb),'any188':sum(max(x)==188 for x in rgb),'luminanceP05':pct(lum,.05),'luminanceP50':pct(lum,.5),'luminanceP95':pct(lum,.95),'rgbMean':[round(sum(x[k]for x in rgb)/len(rgb),3)for k in range(3)]}
by={}
for t in tx:
 fs=[x for x in info if x['material']==t['name']];d=b''.join(lm[x['lightofs']:x['lightofs']+x['size']]for x in fs);by[t['name']]={'faces':len(fs),**statistics(d)}
# Native BSP tree light-origin sample lookup. This is independent raw style0
# nearest-sample emulation, not engine gamma/dynamic light/FPS proof.
def pd(pt,pl):return pt[pl[4]]-pl[3]if pl[4]<3 else sum(pt[j]*pl[j]for j in range(3))-pl[3]
def contents(pt):
 i=models[0][9];seen=0
 while i>=0:
  assert i<len(nodes)and seen<len(nodes)+1;seen+=1;nd=nodes[i];i=nd[1 if pd(pt,planes[nd[0]])>=0 else 2]
 return leafs[-1-i][0]
def sample(i,start,end,depth=0):
 if i<0:return None
 assert depth<=len(nodes)+1;nd=nodes[i];p=planes[nd[0]];front=pd(start,p);back=pd(end,p);side=int(front<0)
 if int(back<0)==side:return sample(nd[1+side],start,end,depth+1)
 frac=front/(front-back);mid=[start[j]+frac*(end[j]-start[j])for j in range(3)]
 near=sample(nd[1+side],start,mid,depth+1)
 if near:return near
 for fi in range(nd[-2],nd[-2]+nd[-1]):
  q=info[fi];t=texinfo[q['texinfo']];s=dot(mid,t[:4]);u=dot(mid,t[4:8]);ds=s-q['mins'][0];dt=u-q['mins'][1]
  if ds<0 or dt<0 or s>q['maxs'][0] or u>q['maxs'][1]:continue
  ix=math.floor(ds/16+.5);iy=math.floor(dt/16+.5);w,h=q['samples'];assert 0<=ix<w and 0<=iy<h;ofs=q['lightofs']+(iy*w+ix)*3;return {'face':fi,'material':q['material'],'hitNative':[round(x,4)for x in mid],'sampleIndex':iy*w+ix,'lightByteOffset':ofs,'rgb':list(lm[ofs:ofs+3])}
 return sample(nd[2-side],mid,end,depth+1)
# Authoritative cf02d262 mmo/xash/view/vox-r33-machine-kit.mjs source manifest placements.
placements=[[16,'vox_r33_stack_l',[-4.35,1.2,12],0],[17,'vox_r33_stack_r',[4.35,1.2,12],0],[18,'vox_r33_arch',[0,0,12],0],[19,'vox_r33_stack_l',[-4.35,1.2,4],0],[20,'vox_r33_stack_r',[4.35,1.2,4],0],[21,'vox_r33_arch',[0,0,4],0],[22,'vox_r33_stack_l',[-4.35,1.2,-4],0],[23,'vox_r33_stack_r',[4.35,1.2,-4],0],[24,'vox_r33_arch',[0,0,-4],0],[25,'vox_r33_wall',[-20,0,14],0],[26,'vox_r33_wall',[20,0,14],180],[27,'vox_r33_wall',[-20,0,3],0],[28,'vox_r33_wall',[20,0,3],180],[29,'vox_r33_wall',[-20,0,-8],0],[30,'vox_r33_wall',[20,0,-8],180],[31,'vox_r33_relay',[0,4.2,-17.2],0],[32,'vox_r33_wall_upper',[-7,4.2,-20],-90],[33,'vox_r33_wall_upper',[7,4.2,-21],-90],[34,'vox_r33_rear',[0,4.2,-17.2],0]]
def probe(pos):
 x,y,z=pos;src=[x*36,-z*36,y*36+8];return {'sourceNative':src,'sourceContents':contents(src),'hit':sample(models[0][9],src,[src[0],src[1],src[2]-2048])}
originRows=[{'slot':i,'model':n,'position':pos,'yaw':yaw,**probe(pos)}for i,n,pos,yaw in placements]
# Cross-check source-pinned prior R33 exact audit samples for identical origins,
# including fixed diagnostic wall points (not current placement positions).
prior=[([-4.35,1.2,12],756,[129,170,188]),([4.35,1.2,12],755,[128,170,188]),([-4.35,1.2,4],774,[129,171,188]),([4.35,1.2,4],773,[129,171,188]),([-4.35,1.2,-4],275,[128,171,188]),([4.35,1.2,-4],18,[128,171,188]),([0,4.2,-20.7],101,[52,71,71]),([0,4.2,-23.25],34,[36,36,32]),([-19.6,1.2,14],764,[66,81,84]),([19.6,1.2,14],496,[92,100,96]),([0,4.2,-17.2],105,[134,184,188]),([-7,4.2,-20],336,[134,181,188]),([7,4.2,-21],97,[134,181,188])]
priorRows=[]
for pos,fi,rgb in prior:
 q=probe(pos);assert q['hit']and q['hit']['face']==fi and q['hit']['rgb']==rgb,(pos,q,fi,rgb);priorRows.append({'position':pos,**q})
lights=[]
for i,e in enumerate(ents):
 if e.get('classname')=='light':orig=list(map(float,e['origin'].split()));lights.append({'entityIndex':i,'originNative':orig,'_light':list(map(int,e['_light'].split())),'contents':contents(orig),'style':e.get('style',0)})
route={'entry':[0,0,20],'control':[-10,0,10],'reserve':[10,0,10],'power':[-11,0,-3],'stairBase':[0,0,-4],'stairTop':[0,3,-13],'relay':[0,3,-18],'exit':[16,0,-20]};routeRows={k:probe([p[0],p[1]+1.1,p[2]])for k,p in route.items()}
print(json.dumps({'bspSHA':H(b),'bytes':len(b),'version':30,'lumps':[{'index':i,'name':n,'offset':ls[i][0],'bytes':ls[i][1],'sha256':H(lumps[i])}for i,n in enumerate(names)],'counts':{'planes':len(planes),'verts':len(verts),'nodes':len(nodes),'texinfo':len(texinfo),'faces':len(faces),'clipnodes':len(clip),'leaves':len(leafs),'marksurfaces':len(marks),'edges':len(edges),'surfedges':len(surfedges),'models':len(models),'entities':len(ents),'textures':n,'lightLuxelsIncludingTail':len(lm)//3,'referencedLuxels':endref//3,'zeroTailBytes':tail},'worldspawn':ents[0],'entityClasses':dict(collections.Counter(e.get('classname')for e in ents)),'modelEntityCount':sum('model'in e for e in ents),'lights':lights,'textures':tx,'faceStyles':'all 989 [0,255,255,255]','texinfoFlags':dict(collections.Counter(t[9]for t in texinfo)),'faceExtentsMaxSamples':[max(x['samples'][i]for x in info)for i in range(2)],'contiguousExactLightAllocation':True,'referencedBytes':endref,'zeroTailBytes':tail,'tailRule':'max face lightofs+17*17*3 per style matches SDHLT ExtendLightmapBuffer','lightStats':statistics(lm[:endref]),'byMaterial':by,'originSampleAlgorithm':'raw style0 downward+8u 2048u pinned engine-like BSP trace; no rendered gamma/dynamic light','priorR33ExactMatchedSamples':priorRows,'currentR33Origins':originRows,'routeFloorSamples':routeRows,'faces':info},indent=2))
