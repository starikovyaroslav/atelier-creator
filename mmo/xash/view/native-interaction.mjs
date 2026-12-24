// R1.02 shared native interaction boundary. No DOM, rewards, save logic or
// guessed JS collision: a fresh grounded predicted hull, stable aimed anchor,
// and one matching native trace are all mandatory for a domain interaction.
import {NativeMotionSample} from './native-motion.mjs';
import {SCALE} from './fps-view.mjs';
export const nativeDistance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
export function nativeCandidate(pose,targets){
 if(!pose?.grounded||!pose.stable)return null;
 const eye=[pose.x,pose.eyeY,pose.z],front=[Math.sin(pose.yaw)*Math.cos(pose.pitch),-Math.sin(pose.pitch),Math.cos(pose.yaw)*Math.cos(pose.pitch)];
 return targets.flatMap(t=>{
  if(!t||typeof t.id!=='string'||![t.x,t.y,t.z,t.eye,t.range].every(Number.isFinite)||t.range<=0||t.range>4||Math.abs(t.y-pose.y)>.35||nativeDistance(t,pose)>t.range)return[];
  const delta=[t.x-eye[0],t.y+t.eye-eye[1],t.z-eye[2]],len=Math.hypot(...delta);
  if(len>4)return[];
  const aim=delta.reduce((n,v,i)=>n+v*front[i],0)/Math.max(.01,len);
  return aim>=.63?[{...t,score:aim-len*.025}]:[];
 }).sort((a,b)=>b.score-a.score)[0]??null;
}
export function decodeNativeInteractionTrace(line){
 const m=/(?:^|\s)HIVE_NATIVE_TRACE\s+(\d{1,8})\s+([\d.]+)\s+(-?\d+)\s+(0|1)\s*$/.exec(line);if(!m)return null;
 const fraction=Number(m[2]),entity=Number(m[3]);if(!Number.isFinite(fraction)||fraction<0||fraction>1||!Number.isSafeInteger(entity))return null;
 return {token:m[1],fraction,entity,startSolid:m[4]==='1',clear:fraction>=.995&&m[4]==='0'};
}
export class NativeInteraction{
 constructor(bounds,{timeout=500}={}){this.motion=new NativeMotionSample(bounds);this.timeout=timeout;this.pending=null;this.seq=0;}
 candidate(targets,now=performance.now()){return nativeCandidate(this.motion.current(now),targets);}
 request(targets,now=performance.now()){
  if(this.pending&&now>=this.pending.at&&now-this.pending.at<this.timeout)return null;
  this.pending=null;const target=this.candidate(targets,now),pose=this.motion.current(now);if(!target||!pose)return null;
  this.seq=this.seq%99_999_999+1;const token=String(this.seq);this.pending={token,at:now,target,anchor:pose};
  return {token,coordinates:[target.x*SCALE,-target.z*SCALE,(target.y+target.eye)*SCALE]};
 }
 resolve(line,targets,now=performance.now()){
  const trace=decodeNativeInteractionTrace(line),req=this.pending;
  if(!trace||!req||trace.token!==req.token)return{status:'ignored'};
  this.pending=null;const pose=this.motion.current(now),target=this.candidate(targets,now);
  if(!trace.clear||!pose||!target||target.id!==req.target.id||now<req.at||now-req.at>this.timeout||nativeDistance(pose,req.anchor)>.4||nativeDistance(target,req.target)>.05||Math.abs(target.eye-req.target.eye)>.05)return{status:'rejected'};
  return{status:'accepted',target,pose,proof:{token:req.token,fraction:trace.fraction,at:now}};
 }
 observePose(line,now=performance.now()){return this.motion.observeEngineLine(line,now);}
 cancel(){this.pending=null;}
 clear(){this.cancel();this.motion.clear();}
}
