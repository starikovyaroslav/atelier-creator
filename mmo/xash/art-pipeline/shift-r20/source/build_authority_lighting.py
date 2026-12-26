"""R20 source-grounded static illumination only, original native BSP geometry untouched.
GoldSrc BSP30 face layout and exact VHLT double->float texture product.
Original fixture point/spot nodes, oriented cones, inverse-square soft falloff,
read-only native BSP segment visibility; existing baked shadows retained.
"""
import struct,numpy as np,json,hashlib,re,ctypes,collections,argparse
from pathlib import Path
R=Path(__file__).resolve().parent
BASE=R.parent/'hive-transport-shards/hive-v59-packed-shards-checked-dist/xash/shift/hive_shift_vii_art.bsp'
H=lambda b:hashlib.sha256(b).hexdigest()
def lumps(b):return [b[(x:=struct.unpack_from('<ii',b,4+8*i))[0]:x[0]+x[1]] for i in range(15)]
def read_scene(b):
 L=lumps(b);v=np.frombuffer(L[3],'<f4').reshape(-1,3).astype(float);e=np.frombuffer(L[12],'<u2').reshape(-1,2);s=np.frombuffer(L[13],'<i4');ti=list(struct.iter_unpack('<8f2i',L[6]));T=L[2];n=struct.unpack_from('<i',T)[0];offsets=struct.unpack_from('<'+'i'*n,T,4);names=[T[o:o+16].split(b'\0')[0].decode() if o>=0 else '' for o in offsets];faces=list(struct.iter_unpack('<Hhihh4Bi',L[7]));planes=np.ascontiguousarray([p[:4] for p in struct.iter_unpack('<4fi',L[1])],np.float64);nodes=np.ascontiguousarray([n[:3] for n in struct.iter_unpack('<i2h6h2H',L[5])],np.int32);leaves=np.ascontiguousarray([l[0] for l in struct.iter_unpack('<ii6h2H4B',L[10])],np.int32);models=list(struct.iter_unpack('<9f7i',L[14]));return L,v,e,s,ti,names,faces,planes,nodes,leaves,models

def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bounds(a,tex):
 uv=(((a[:,0,None]*tex[:,0]+a[:,1,None]*tex[:,1])+a[:,2,None]*tex[:,2])+tex[:,3]).astype(np.float32);return np.floor(uv.min(0)/16).astype(int),np.ceil(uv.max(0)/16).astype(int)

def fixture_list(ent):
 o=[dict(re.findall(r'"([^"\n]+)"\s+"([^"\n]*)"',x)) for x in re.findall(r'\{([^}]*)\}',ent.decode('latin1'))];targets={x.get('targetname'):x.get('origin') for x in o if x.get('targetname')};rows=[]
 for i,x in enumerate(o):
  if x.get('classname') not in ('light','light_spot') or 'origin' not in x or '_light' not in x:continue
  p=np.array(list(map(float,x['origin'].split())));rgb=np.array(list(map(float,x['_light'].split())));assert len(rgb)==4
  if not(abs(p[0])<=246 and -983<=p[1]<=277 and p[2]>=65):continue
  if x['classname']=='light_spot':
   t=np.array(list(map(float,targets[x['target']].split())));d=t-p;d/=np.linalg.norm(d);inner=float(x['_cone']);outer=float(x['_cone2']);rad=145;gain=np.clip(rgb[3]/2300,.22,1.35);label=x['target']
  else:
   d=None;inner=outer=None;rad=100;gain=np.clip(rgb[3]/460,.10,1.20);label=f'point_{i}'
  rows.append(dict(label=label,origin=p,direction=d,inner=inner,outer=outer,color=rgb[:3]/255,power=float(rgb[3]),radius=rad,gain=float(gain)))
 return rows

def build(base,out,proof):
 b=base.read_bytes();L,v,e,s,ti,names,faces,planes,nodes,leaves,models=read_scene(b);assert len(L[8])==825594 and models[0][-2:]==(0,18072)
 # Existing R19 western scope and all nonworld models, emitters/content signs retained.
 west=json.load(open(R.parent/'hive-r19-archive-v6/archive-visible-faces.json'));west_ids={x['face'] for g in west['groups'].values() for x in g};old=np.frombuffer(L[8],np.uint8).reshape(-1,3);new=old.copy();offsets=sorted(set(r[-1] for r in faces if r[5]==0 and r[-1]>=0));assert len(offsets)==sum(r[5]==0 for r in faces);nxt=dict(zip(offsets,offsets[1:]+[len(L[8])]));
 eligible={'R18_MASON','R18_VAULT','R18_GRATE','R18_FLOOR','R18_STEEL','R18_IRON','R18_RIB','R18_BRASS','R18_LANCET_A','R18_LANCET_B','R18_LANCET_C','AT_STONE','AT_STEEL','AT_PAINT','AT_BRASS','AT_FLOOR','AT_RAIL','AT_RIB','AT_GRATE','AT_IRON','AT_MARBLE','AT_MOSAIC','AT_MEDIEVAL'}
 P=[];N=[];A=[];face_rows=[];pos=0;excluded=collections.Counter();allocation=0
 for i,r in enumerate(faces[:models[0][-1]]):
  if r[5]!=0:excluded['no_style']=excluded.get('no_style',0)+1;continue
  pl,side,first,num,idx,*_=r;tex=np.array(ti[idx][:8]).reshape(2,4);a=v[[e[abs(j),0 if j>=0 else 1] for j in s[first:first+num]]];lo,hi=bounds(a,tex);sizes=hi-lo+1;count=int(np.prod(sizes));ofs=r[-1];assert ofs>=0 and ofs%3==0 and nxt[ofs]-ofs==3*count;allocation+=1
  mn=a.min(0);mx=a.max(0);name=names[ti[idx][8]]
  if i in west_ids:excluded['west_scope']+=1;continue
  if name not in eligible:excluded['scene_semantics_material']+=1;continue
  if mn[0]<-246.1 or mx[0]>246.1 or mn[1]<-983 or mx[1]>277:excluded['outside_primary_axis']+=1;continue
  # protected resident/bench surface region. Static floor under the route is retained at a high safety floor.
  if mn[0]<-65 and mx[0]>-252 and mn[1]<-162 and mx[1]>-389 and mx[2]<120:excluded['queue_low_presentation']+=1;continue
  n=planes[pl,:3]*(-1 if side else 1);d=planes[pl,3]*(-1 if side else 1)
  m=np.vstack([tex[:,:3],n]);assert abs(np.linalg.det(m))>1e-8
  ss,tt=np.meshgrid(np.arange(lo[0],hi[0]+1)*16,np.arange(lo[1],hi[1]+1)*16);rhs=np.column_stack([ss.ravel()-tex[0,3],tt.ravel()-tex[1,3],np.full(count,d)]);p=rhs@np.linalg.inv(m).T;assert np.max(np.abs(p@n-d))<1e-5
  # Lightmap padding is retained, ray endpoint nudges toward polygon interior then outward.
  c=a.mean(0);ray=p+(c-p)*.035+n*1.5
  P.append(p);N.append(np.broadcast_to(n,(count,3)));A.append(ray);face_rows.append(dict(face=i,texture=name,offset=ofs,count=count,span=[pos,pos+count],lo=lo.tolist(),size=sizes.tolist(),normal=n.tolist(),bbox=[mn.tolist(),mx.tolist()]));pos+=count
 P=np.ascontiguousarray(np.concatenate(P),np.float64);N=np.ascontiguousarray(np.concatenate(N),np.float64);A=np.ascontiguousarray(np.concatenate(A),np.float64);fixture=fixture_list(L[0]);print('world exact allocation',allocation,'selected',len(face_rows),'samples',len(P),'fixtures',len(fixture),flush=True)
 so=ctypes.CDLL(str(R/'native_visibility.so'));DP=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS');IP=np.ctypeslib.ndpointer(np.int32,flags='C_CONTIGUOUS');BP=np.ctypeslib.ndpointer(np.uint8,flags='C_CONTIGUOUS');vis=so.visibility;vis.argtypes=[DP,IP,IP,ctypes.c_int,ctypes.c_int,DP,DP,ctypes.c_int,BP];vis.restype=None
 intensity=np.zeros(len(P));weighted=np.zeros_like(P);keyWeight=np.zeros(len(P));keyColor=np.zeros_like(P);visible_rows=[]
 for f in fixture:
  origin=np.ascontiguousarray(f['origin']);delta=origin-P;dist=np.linalg.norm(delta,axis=1);d=delta/np.maximum(dist[:,None],1e-5);inc=np.maximum(0,np.sum(N*d,axis=1));fall=1/(1+(dist/f['radius'])**2);cone=np.ones(len(P)) if f['direction'] is None else smooth(np.cos(np.deg2rad(f['outer'])),np.cos(np.deg2rad(f['inner'])),(-d)@f['direction']);w=f['gain']*inc*fall*cone;sel=np.flatnonzero(w>.025);rays=np.ascontiguousarray(A[sel]);valid=np.zeros(len(sel),np.uint8);vis(planes,nodes,leaves,len(nodes),models[0][9],origin,rays,len(sel),valid);ids=sel[valid.astype(bool)];w0=w[ids];intensity[ids]+=w0;weighted[ids]+=w0[:,None]*f['color'];
  # Existing upper authority window/cast accents, side practicals and entry high lamps only.
  focal=f['label'] in {'shift_spot_3','shift_spot_4','shift_spot_5','shift_spot_6','shift_spot_10','shift_spot_11','shift_spot_12','shift_spot_17','shift_spot_20','shift_spot_19','shift_spot_22'} or (f['direction'] is None and (f['origin'][2]>225 or abs(f['origin'][0])>175 and f['power']>=150))
  if focal:
   better=w0>keyWeight[ids];best=ids[better];keyWeight[best]=w0[better];keyColor[best]=f['color']
  visible_rows.append(dict(label=f['label'],origin=origin.tolist(),targetDirection=f['direction'].tolist() if f['direction'] is not None else None,color=f['color'].tolist(),sourcePower=f['power'],focalAccent=bool(focal),visibleSamples=int(len(ids)),eligibleRays=len(sel),maxWeight=float(w0.max()) if len(ids) else 0))
 # Local contrast hierarchy: keep diffuse and preexisting shadow variation,
 # brighten only visible source-backed highlights; primary floor/desk retain lower bound.
 color=weighted/np.maximum(intensity[:,None],1e-6);focus=smooth(.07,.73,intensity);height=P[:,2];floor=N[:,2]>.75;upper=(height>230)&~floor;floorBlend=smooth(.2,.75,N[:,2]);heightBlend=smooth(160,340,height);low=(.64-.15*heightBlend)*(1-floorBlend)+.82*floorBlend;
 # Gradual entrance and registrar edge transition; no abrupt outer region cut.
 border=smooth(0,72,np.minimum(246-np.abs(P[:,0]),np.minimum(P[:,1]+983,277-P[:,1])));border=np.clip(border,0,1)
 # Central route floor/marking and lower queue are continuous spatial falloffs,
 # never a discrete dark rectangular texture/face class.
 floorMask=smooth(90,185,np.abs(P[:,0]));border*=1-floorBlend*(1-floorMask)
 q=np.maximum(np.maximum(np.array([-252,-389,0])-P,P-np.array([-65,-162,120])),0);queueDistance=np.linalg.norm(q,axis=1);border*=smooth(0,72,queueDistance)
 # Existing native grey light maps already saturate at188; strengthen pools with preserved RGB hue and slight fixture-derived chroma, cap to same native188.
 scale=low+(1-low)*focus;scale=1-(1-scale)*border
 oldrows=np.concatenate([old[r['offset']//3:r['offset']//3+r['count']] for r in face_rows]).astype(float);lum=oldrows@np.array([.2126,.7152,.0722]);baseRGB=oldrows*scale[:,None];
 # An actual source can restore contrast at the pool centre but never brighten an originally black shadow.
 bump=(13*focus*border*smooth(30,90,lum))[:,None];hue=np.where(intensity[:,None]>0.001,color,0);hueLum=hue@np.array([.2126,.7152,.0722]);chroma=np.clip(hue/np.maximum(hueLum[:,None],.25),.6,1.65);tint=1+(.16*focus*border)[:,None]*(chroma-1);candidate=np.clip(baseRGB*tint+bump*hue,0,188);
 # Positive source-local hierarchy: only a real visible focal fixture with
 # meaningful incidence/falloff can lift its adjacent architectural surface.
 # No added light in black source shadow, central floor, or protected route edges.
 keyPeak=smooth(.055,.40,keyWeight);upperAccent=smooth(95,175,height)*(1-floorBlend);localAccent=keyPeak*border*upperAccent*smooth(25,65,lum);
 positive=oldrows+(35*localAccent)[:,None]*keyColor;restore=smooth(.08,.43,localAccent);candidate=candidate+(np.maximum(candidate,np.clip(positive,0,188))-candidate)*restore[:,None];candidate=np.rint(np.clip(candidate,0,188)).astype(np.uint8)
 # Do not lower any already-visible floor sample below a 70% source-luma ratio.
 assert np.all((candidate[floor]@np.array([.2126,.7152,.0722]))+1>=lum[floor]*.74)
 changed=[];scoped=np.zeros(len(old),bool)
 for row in face_rows:
  j=row['offset']//3;n=row['count'];a,z=row['span'];assert not np.any(scoped[j:j+n]);scoped[j:j+n]=True;new[j:j+n]=candidate[a:z];row['changedSamples']=int(np.any(old[j:j+n]!=new[j:j+n],axis=1).sum());
  if row['changedSamples']:changed.append(row)
 assert np.array_equal(new[~scoped],old[~scoped]);assert np.max(new)==188;L2=list(L);L2[8]=new.tobytes();assert len(L2[8])==len(L[8]);raw=bytearray(124);struct.pack_into('<i',raw,0,30)
 for i,l in enumerate(L2):
  while len(raw)%4:raw.append(0)
  struct.pack_into('<ii',raw,4+i*8,len(raw),len(l));raw.extend(l)
 assert [i for i,(a,z) in enumerate(zip(L,lumps(raw))) if a!=z]==[8];assert not west_ids.intersection({r['face'] for r in changed})
 out.write_bytes(raw);np.savez_compressed(R/'lighting-luxels.npz',points=P,normals=N,old=oldrows.astype(np.uint8),new=candidate,focus=focus,intensity=intensity,border=border,keyWeight=keyWeight,localAccent=localAccent)
 def stats(mask):
  a=lum[mask];z=(candidate@np.array([.2126,.7152,.0722]))[mask];return dict(count=int(len(a)),oldMean=float(a.mean()),newMean=float(z.mean()),oldP10=float(np.percentile(a,10)),newP10=float(np.percentile(z,10)),oldP90=float(np.percentile(a,90)),newP90=float(np.percentile(z,90)),medianRatio=float(np.median((z+1)/(a+1))))
 result=dict(status='source-grounded-baked-authority-lightmap-only',baseSHA=H(b),candidateSHA=H(raw),changedLumps=[8],allOtherLumpsExact=True,allWorldStyle0AllocationsExact=allocation,oldLightingBytes=len(L[8]),changedFaces=len(changed),selectedFaces=len(face_rows),changedSamples=int(np.any(new!=old,axis=1).sum()),selectedSamples=len(P),excluded=dict(excluded),westFaceIDsPreserved=len(west_ids),doorModelPreserved=True,fixtures=visible_rows,statistics={'all':stats(np.ones(len(P),bool)),'floor':stats(floor),'upper':stats(upper),'lowWall':stats(~floor&~upper),'peak':stats(focus>.65),'shadow':stats(focus<.12),'focalPositive':stats(localAccent>.35)},faceRecords=changed)
 proof.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['faceRecords','fixtures']},flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,default=BASE);p.add_argument('--out',type=Path,default=R/'hive_shift_vii_art_r20.bsp');p.add_argument('--proof',type=Path,default=R/'lighting.proof.json');a=p.parse_args();build(a.base,a.out,a.proof)
