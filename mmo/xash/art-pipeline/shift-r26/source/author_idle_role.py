"""Blender 4.3 mathutils authoring over exact licensed Shift role clean idle local tracks.
No mesh/rig topology, bind, weights, non-hand channels, translations or timings changed.
Usage: blender -b -noaudio --python author_idle_role.py -- root role out target maxFlex"""
import sys,json,struct,hashlib,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Quaternion,Vector
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);role=args[1];out=Path(args[2]);target=float(args[3]);flex=float(args[4]);leftTarget=float(args[5]) if len(args)>5 else target;leftBind=(len(args)>6 and args[6]=='bind');out.mkdir(parents=True,exist_ok=True)
pins={'clerk':('hive-r16/clerk-native','be90eae040bccd8d1ec78946848d7506f9e5c227814dd69c559d42697ae78b85','5dcb641649690aa96c0a574bd63fe099463580222fef0aba744c7e9f8b3ee8ec'),'resident':('hive-r17/clerk-native','57b4140c893d54aabcc78adffb0f9fe7830ae32d0a8b3e5cbdb99dc0d5ffdcd4','5602642a90748475ec667f7802ddd52ee0deb724e13582e291b19c8472aa2c91')};source,expected,blend=pins[role];p=root/source/'clean/anim-clerk-Idle_Loop.glb';assert hashlib.sha256((root/source/'worker-rig.blend').read_bytes()).hexdigest()==blend
b=p.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha==expected
n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);bb=bytearray(b[28+n:]);names={x['name']:i for i,x in enumerate(j['nodes'])};nodes=j['nodes'];a=j['animations'][0]
def read(i):
 x=j['accessors'][i];v=j['bufferViews'][x['bufferView']];d={'SCALAR':1,'VEC3':3,'VEC4':4}[x['type']];return np.frombuffer(bb,'<f4',count=x['count']*d,offset=v.get('byteOffset',0)+x.get('byteOffset',0)).reshape((-1,d))
def quat(v):return Quaternion((float(v[3]),float(v[0]),float(v[1]),float(v[2]))).normalized()
def asq(q):return [q.x,q.y,q.z,q.w]
def unit(v):return v.normalized()
tracks={};beforeHash={};afterHash={};metrics={}
for ch in a['channels']:
 name=nodes[ch['target']['node']]['name'];path=ch['target']['path'];sp=a['samplers'][ch['sampler']];v=read(sp['output']);beforeHash[name+':'+path]=hashlib.sha256(v.tobytes()).hexdigest();factor=None
 if path=='rotation' and name.startswith(('Bip01 L ','Bip01 R ')):
  suffix=name[8:]
  if suffix=='Hand':
   side=name[6];fore=unit(Vector(nodes[ch['target']['node']]['translation']));mcp=[Vector(nodes[names['Bip01 '+side+' Finger'+str(d)]]['translation']) for d in range(1,5)];palm=unit(sum(mcp,Vector((0,0,0)))/4);before=[];after=[]
   for i,q0 in enumerate(v.copy()):
    q=quat(q0);direction=q@palm;delta=direction.rotation_difference(fore);ang=math.degrees(delta.angle);desired=max(12,min(leftTarget if side=='L' else target,ang*.35));f=max(0,(ang-desired)/max(ang,.00001));qnew=quat(nodes[ch['target']['node']].get('rotation',[0,0,0,1])) if leftBind and side=='L' else Quaternion((1,0,0,0)).slerp(delta,f)@q;v[i]=asq(qnew.normalized());before.append(ang);after.append(math.degrees((qnew@palm).angle(fore)))
   metrics[name]={'swingBefore':before,'swingAfter':after,'method':('exact licensed source neutral bind wrist due mixed-weight cuff constraints' if leftBind and side=='L' else 'shortest anatomical swing; preserves roll by minimal rotation')}
   factor=True
  elif suffix.startswith('Finger'):
   digit=suffix[6:];base=quat(nodes[ch['target']['node']].get('rotation',[0,0,0,1]));factor=flex*({'0':.55,'01':.75,'02':.85}.get(digit,1.0 if len(digit)==1 else 1.12 if digit[-1]=='1' else 1.18));factor=min(.92,factor)
   for i,q0 in enumerate(v.copy()):v[i]=asq(quat(q0).slerp(base,factor).normalized())
   metrics[name]={'factorTowardOriginalBind':factor}
 if factor is not None:
  assert len(v)==61 and read(sp['input']).shape==(61,1);v[-1]=v[0] # native looping source has exact endpoints
  tracks[name]=v.tolist()
  # Accessor min/max not required for quaternion outputs, update if present.
  x=j['accessors'][sp['output']]
  if 'min' in x:x['min']=v.min(0).tolist()
  if 'max' in x:x['max']=v.max(0).tolist()
 afterHash[name+':'+path]=hashlib.sha256(v.tobytes()).hexdigest()
assert len(tracks)==32,tracks.keys()
changed=[k for k in beforeHash if beforeHash[k]!=afterHash[k]];assert all(k.endswith(':rotation') and k.rsplit(':',1)[0] in tracks for k in changed)
# Record the edited original source clip, not a new model. Native output uses the same exact hierarchy.
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);assert len(bb)%4==0
q=out/(role+'-idle-relaxed.glb');q.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(bb),len(js),0x4e4f534a)+js+struct.pack('<II',len(bb),0x004e4942)+bb)
proof={'source':sha,'role':role,'exactSourceRig':blend,'sourcePath':source,'scope':'Original licensed accepted role Blender rig; idle local source hierarchy unchanged','sourceChannels':len(beforeHash),'editedRotationTracks':sorted(tracks),'changedChannels':sorted(changed),'allOtherChannelSHAExact':all(beforeHash[k]==afterHash[k] for k in beforeHash if k not in changed),'fps':24,'frames':61,'blender':bpy.app.version_string,'targetWristDegrees':target,'leftWristTargetDegrees':leftTarget,'leftUsesExactSourceNeutralBind':leftBind,'fingerFlexFraction':flex,'metrics':metrics,'outputSha256':hashlib.sha256(q.read_bytes()).hexdigest(),'tracks':tracks}
(out/'authored-idle-tracks.json').write_text(json.dumps(proof,indent=2)+'\n');print('Blender exact source corrected',len(changed),'rotation tracks',len(tracks),'sha',proof['outputSha256'])
