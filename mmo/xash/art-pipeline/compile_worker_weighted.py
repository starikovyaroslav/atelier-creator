"""Prepare exact source QC for pinned upstream pxstudiomdl and validate its
weighted v10 output. Uses existing tool, not another model binary encoder."""
import argparse,json,pathlib,subprocess,struct,hashlib
from gltf_units import convert
from normalize_studio_weights import normalize
MAPPING=[('idle','Idle_Loop',1),('walk','Walk_Loop',1),('run','Jog_Fwd_Loop',1),('gesture','Idle_Talking_Loop',1),('crouch','Crouch_Fwd_Loop',1),('crouch_idle','Crouch_Idle_Loop',1),('hop','Jump_Start',0),('leap','Jump_Loop',1),('fall','Jump_Loop',1),('land','Jump_Land',0),('kneel','Fixing_Kneeling',1),('work','Interact',1),('listen','Idle_Talking_Loop',1),('turn','Idle_Loop',1),('sit','Sitting_Idle_Loop',1),('rise','Sitting_Exit',0),('sitdown','Sitting_Enter',0)]
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compile(root,compiler,parts=False):
 root=root.resolve();r=json.loads((root/'clean-report.json').read_text())
 clips={a['source']:a for a in r['clips']};assert r['status']=='pass';pelvisBone=r.get('bindPelvisBone','spine05').encode()
 fps=int(clips['Walk_Loop']['fps']);turn='CMU_Turn_90' in clips
 mapping=[(name,'CMU_Turn_90',0) if name=='turn' and turn else (name,clip,loop) for name,clip,loop in MAPPING]
 # Alternate professionally authored actions are explicit and opt-in by
 # role, not a global replacement. The Studio sequence ABI stays intact.
 if (root/'role-sequences.json').exists():
  overrides=json.loads((root/'role-sequences.json').read_text())
  allowed={'idle':{'UAL2_Idle_FoldArms_Loop'},'work':{'Fixing_Kneeling','UAL2_Chest_Open'},'listen':{'UAL2_Idle_FoldArms_Loop','UAL2_Idle_No_Loop'},'turn':{'Rocketbox_Female_Turn_90'}}
  assert all(k in allowed and v in allowed[k] and v in clips for k,v in overrides.items())
  mapping=[(name,overrides.get(name,clip),loop) for name,clip,loop in mapping]
 qc=['$modelname "worker-weighted.mdl"','$cd "."','$cdtexture "."','$scale 1.0','$origin 0 0 0 90','$boneweights','$bbox -18 -18 0 18 18 66','$cbox -28 -28 0 28 28 72','$eyeposition 0 0 60']
 def unit_path(name):
  dest='goldsrc-units/'+name
  convert(root/name,root/dest)
  return dest
 if parts:
  for j,part in enumerate(json.loads((root/'parts-report.json').read_text())):qc.append(f'$body "part{j}" "{unit_path(part["file"])}"')
 else:qc.append(f'$body "worker" "{unit_path("worker-reference.glb")}"')
 meta=json.loads((root/'source-materials.json').read_text()) if (root/'source-materials.json').exists() else {'materials':[{'name':'atelier_mat_01','masked':True},{'name':'atelier_mat_02','masked':True}]}
 for t in meta['materials']:
  if t.get('masked'):qc.append(f'$texrendermode "{t["name"]}.tga" masked')
  if t.get('fullbright'):qc.append(f'$texrendermode "{t["name"]}.tga" fullbright')
 for name,clip,loop in mapping:
  a=clips[clip];assert a['fps']==fps
  qc.append(f'$sequence "{name}" "{unit_path('clean/'+a["file"])}" fps {fps}'+(' loop' if loop else ''))
 (root/'worker-weighted.qc').write_text('\n'.join(qc)+'\n')
 result=subprocess.run([str(compiler.resolve()),'worker-weighted.qc'],cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (root/'compile.log').write_bytes(result.stdout);result.check_returncode()
 assert b'Error:' not in result.stdout and b'unable to decode' not in result.stdout
 p=root/'worker-weighted.mdl';weightProof=normalize(p);(root/'weight-normalization-proof.json').write_text(json.dumps(weightProof,indent=2));b=p.read_bytes();i=lambda o:struct.unpack_from('<i',b,o)[0]
 assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b)
 assert i(136)&0xC0000000==0xC0000000 and 1<i(140)<128 and i(164)==17 and i(172)==1
 seq=[]
 for k,(name,clip,loop) in enumerate(mapping):
  o=i(168)+k*176;n=b[o:o+32].split(b'\0')[0].decode()
  f=struct.unpack_from('<f',b,o+32)[0];frames=i(o+56);duration=(frames-1)/f
  expected=clips[clip]['duration']
  assert n==name and abs(duration-expected)<=.1,(n,duration,expected)
  seq.append({'index':k,'name':n,'source':clip,'fps':f,'frames':frames,'duration':duration})
 weighted=0;total=0;pbase=i(208)
 for k in range(i(204)):
  bp=pbase+k*76
  for j in range(i(bp+64)):
   m=i(bp+72)+j*112;n=i(m+80);w=i(m+104)
   assert w>0 and n<=16384
   for v in range(n):
    r=struct.unpack_from('<4B4b',b,w+v*8);assert sum(r[:4])==255 and all(-1<=x<i(140) for x in r[4:]);assert all((x==-1 and weight==0) or x>=0 for x,weight in zip(r[4:],r[:4]))
    weighted+=sum(x>=0 for x in r[4:])>1;total+=1
 assert weighted>total*.1
 textures=[]
 for j in range(i(180)):
  o=i(184)+80*j;name=b[o:o+64].split(b'\0')[0].decode();flags=i(o+64);textures.append({'name':name,'flags':flags,'width':i(o+68),'height':i(o+72)})
 for a in meta['materials']:
  if a.get('masked'):assert any(a['name']+'.tga'==t['name'] and t['flags']&64 for t in textures),(a,textures)
  if a.get('fullbright'):assert any(a['name']+'.tga'==t['name'] and t['flags']&4 for t in textures),(a,textures)
 # A human bind pelvis must be roughly 33 units, not 0.93 metres:
 # the latter produced visibly stretched joints in the exact native engine.
 bi=i(144);pelvis=next(bi+j*112 for j in range(i(140)) if b[bi+j*112:bi+j*112+32].split(b'\0')[0]==pelvisBone)
 bindPelvisDistance=sum(v*v for v in struct.unpack_from('<3f',b,pelvis+64))**.5
 assert 25<bindPelvisDistance<45,bindPelvisDistance
 result={'status':'pass','mdlSha256':sh(p),'bytes':len(b),'bones':i(140),'sequences':seq,'vertices':total,'multiweightVertices':weighted,'flags':hex(i(136)&0xffffffff),'bindPelvisUnits':bindPelvisDistance,'bodyParts':i(204),'textures':textures,'compilerSha256':sh(compiler),'weightNormalization':weightProof,'turnDuration':clips[mapping[13][1]]['duration'] if mapping[13][1]!='Idle_Loop' else None,'note':('Actual weighted body and source retargeted animations; turn source '+mapping[13][1]) if mapping[13][1]!='Idle_Loop' else 'Actual weighted body and source retargeted animations; turn remains idle fallback'}
 (root/'compile-report.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=pathlib.Path);p.add_argument('compiler',type=pathlib.Path);p.add_argument('--parts',action='store_true');a=p.parse_args();compile(a.root,a.compiler,a.parts)
