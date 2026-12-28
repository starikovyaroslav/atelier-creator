"""R37B. Editable animation on the three approved Rocketbox rigs. Blender 4.3."""
import bpy,math,sys,json,numpy as np
from math import pi,cos,sin,sqrt
from mathutils import Matrix as Mat,Vector as Vec,Quaternion as Quat,Euler
from pathlib import Path
def rot(axis,ang):return Mat.Rotation(ang,3,axis)
def rz(a):return rot('Z',a)
def ease(v):return v*v*v*(10+v*(-15+6*v))
def seg(t,a,b):return min(1,max(0,(t-a)/(b-a)))
def swing(u):return sin(pi*u)**2
def move(shape,t):
 # double support at each boundary, distance and velocity in metres and seconds
 if shape in ('launch','launch-r'):return .25*(t-sin(t*pi)/pi)
 if shape in ('brake','brake-r'):return .25*(t+sin(t*pi)/pi)
 return t if shape=='walk' else 0.
def stamp(shape,t):
 # x lateral, y forward and z vertical. Turn about the planted shoe, not the ankle of both feet together.
 base=.132;foot=[];d=move(shape,t);arm=0;bob=0;sway=0;yaw=0;twist=0;mirror=shape.endswith('-r');shape=shape.removesuffix('-r')
 if shape=='turn':
  yaw=pi*.5*ease(t)
  # Two single-support steps. Each foot stays in global contact while the other is lifted.
  # Ease the chest into and out of the rotation.
  sway=.036*sin(2*pi*t)*-1
  twist=.055*sin(2*pi*t)
  for s in [-1,1]:
   a,b=(.045,.5) if s<0 else (.5,.955)
   u=seg(t,a,b);ang=ease(u)*pi/2
   pos=rz(ang-yaw)@Vec((s*(base+.085*swing(u)),-.004,.045*swing(u)))
   foot.append((pos,ang-yaw))
  bob=.020-.011*swing(t)
 elif shape=='idle':
  foot=[(Vec((s*base,-.004,0)),0) for s in [-1,1]]
  bob=.020+.002*swing(t);sway=.005*swing(t)
 else:
  walk=shape=='walk';lead=shape=='launch';first=t<=.5
  if walk:
   u=2*t if first else 2*t-1
   lf=.25 if first else .25+ease(seg(u,.023,.977))
   rf=-.25+ease(seg(u,.023,.977)) if first else .75
   ls=0 if first else 1;rs=1-ls
   arm=cos(2*pi*t);sway=-.025*sin(2*pi*t)
   bob=-.042+.026*swing(u)
  else:
   u=t;ls=1;rs=0
   if lead:
    lf=.5*ease(seg(t,.1,.96));rf=0
    arm=ease(t);sway=.032*swing(t)
   else:
    lf=-.25+.5*ease(seg(t,.04,.9));rf=.25
    arm=-ease(1-t);sway=.032*swing(t)
   bob=-.042*abs(arm)+.020*(1-abs(arm))+.005*swing(t)
  for s,f,lift in [(-1,lf,ls),(1,rf,rs)]:
   a=swing(seg(u,.023,.977))*lift
   foot.append((Vec((s*(base+.007*a),f-d-.004,(.071 if walk else .049)*a)),0))
  twist=.043*arm
 if mirror:
  foot=[(Vec((-p.x,p.y,p.z)), -a) for p,a in foot[::-1]];sway=-sway;arm=-arm;twist=-twist
 return foot,bob,sway,arm,yaw,twist
def orient(b,direction):
 return b.col[1].rotation_difference(direction.normalized()).to_matrix()@b
def key_pose(shape,t):
 foot,bob,sway,gesture,yaw,wind=stamp(shape,t)
 wave=swing(t) if shape=='idle' else 0
 G=[];loc=Vec((sway,0,height+bob))
 for i,n in enumerate(names):
  rot0=Euler(idle[i,3:]).to_matrix()
  if i==0:rot0=Euler((pi/2,-.004,pi/2-.068-.039*gesture)).to_matrix()
  g=G[parents[i]].to_3x3()@rot0 if i else rot0
  if n=='Bip01 Spine2':g=rz(.034+wind)@rot('X',.009*wave)@g
  if n=='Bip01 Head':g=rz(-.032-.6*wind)@g
  h=G[parents[i]]@Vec(rest[i,:3]/36) if i else loc
  if n.endswith(('L UpperArm','R UpperArm','L Forearm','R Forearm')):
   side=-1 if ' L ' in n else 1
   amt=(.17 if woman else .15)*gesture
   # Natural arm length and forearm flexion; retarget the recorded idle orientation toward a narrow pendulum.
   if n.endswith('UpperArm'):
    g=orient(g,Vec((side*(.34 if woman else .30),.02+side*amt,-1)))
   else:
    g=orient(g,Vec((side*(.23 if woman else .12),(.39 if woman else .34)+side*amt,-1)))
  A=g.to_4x4();A.translation=h;G.append(A)
 for side,(target,angle) in zip('LR',foot):
  i,j,k=[names.index('Bip01 '+side+' '+v) for v in ['Thigh','Calf','Foot']]
  # Solve two rigid segments. No long-axis scale or translation on child bones.
  hip=G[i].translation;target.z+=bind[k].translation.z+sole
  a=Vec(rest[j,:3]/36).length;b=Vec(rest[k,:3]/36).length
  D=target-hip;dist=D.length;axis=D.normalized()
  assert abs(a-b)<dist<a+b-.001,(name,shape,t,side,dist,a+b)
  pole=rz(angle*.74)@Vec((-.093 if side=='L' else .093,1,0))
  pole=(pole-axis*axis.dot(pole)).normalized();u=(a*a-b*b+dist*dist)/(2*dist)
  knee=hip+axis*u+pole*sqrt(a*a-u*u)
  for idx,pt,vec in [(i,hip,knee-hip),(j,knee,target-knee),(k,target,None)]:
   g=rz(pi+angle*(1 if idx==k else .615))@bind[idx].to_3x3()
   if vec is not None:g=orient(g,vec)
   G[idx]=g.to_4x4();G[idx].translation=pt
 # Set local-space channels from IK and mocap parent-space frames.
 for i,n in enumerate(names):
  local=G[parents[i]].inverted()@G[i] if i else G[i]
  if n.endswith((' Toe0',' Toe0Nub')):local=localbind[i]
  elif i and parents[i] in legs and i not in legs:local=localbind[i]
  basis=localbind[i].inverted()@local
  p=arm.pose.bones[n];q=basis.to_quaternion()
  if q.dot(p.rotation_quaternion)<0:q.negate()
  p.rotation_mode='QUATERNION';p.rotation_quaternion=q
  if i==0:p.location=basis.translation
  else:p.location=(0,0,0)
  p.scale=(1,1,1)
 return move(shape,t),math.degrees(yaw)
clips={0:('idle',60,24),1:('walk',30,27.6),4:('launch',18,33.12),5:('brake',18,33.12),6:('launch-r',18,33.12),7:('brake-r',18,33.12),13:('turn',48,24)}
for source in sorted(Path('source').glob('*.blend')):
 name=source.stem;woman=name=='shift-resident'
 bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))
 arm=bpy.data.objects['Bip01'];arm.animation_data_clear();arm.animation_data_create()
 for p in arm.pose.bones:p.matrix_basis=Mat.Identity(4)
 data=np.load('work/'+name+'-base.npz');names=data['names'].tolist();parents=data['parent'];rest=data['rest'];idle=data['idle'][0]
 bind=[arm.data.bones[n].matrix_local.copy() for n in names]
 localbind=[bind[p].inverted()@b if p>=0 else b for p,b in zip(parents,bind)]
 for i,b in enumerate(bind):
  inv=np.array(b.inverted())[:3];ref=data['inverse'][i].copy();ref[:,3]/=36;assert abs(inv-ref).max()<.0001
 legs={i for i,n in enumerate(names) if n.endswith((' Thigh',' Calf',' Foot'))}
 sole=.003 if woman else .004
 height=bind[names.index('Bip01 L Foot')].translation.z+sum(Vec(rest[names.index('Bip01 L '+s),:3]/36).length for s in ('Calf','Foot'))-.029
 sc=bpy.context.scene;sc.render.fps=24;sc.frame_start=1
 profiles={};bpy.context.preferences.filepaths.save_version=0
 for idx,(label,N,fps) in clips.items():
  action=bpy.data.actions.new('R37B | '+label);action.use_fake_user=True;arm.animation_data.action=action
  xs=[];angles=[]
  for k in range(N+1):
   dist,heading=key_pose(label,k/N);xs.append(dist);angles.append(heading)
   for l,n in enumerate(names):
    pb=arm.pose.bones[n];pb.keyframe_insert('rotation_quaternion',frame=k+1)
    if not l:pb.keyframe_insert('location',frame=k+1)
  for curve in action.fcurves:
   for point in curve.keyframe_points:point.interpolation='LINEAR'
  action['native_fps']=fps;action['sequence']=idx;action['distance_m']=xs;action['heading_deg']=angles
  profiles[idx]=dict(name=label,frames=N+1,fps=fps,distance=xs,heading=angles)
  print(name,label,flush=True)
 Path('kit/'+name+'.json').write_text(json.dumps(profiles,indent=1)+'\n')
 arm.animation_data.action=bpy.data.actions['R37B | walk'];sc.frame_end=31;sc.frame_set(1)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('kit/'+name+'.blend').resolve()),compress=True)
