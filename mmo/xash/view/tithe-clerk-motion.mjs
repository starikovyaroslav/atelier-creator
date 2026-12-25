import {advanceRecordedTurn} from './shift-turn-motion.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
export const CLERK_ANCHOR=Object.freeze([2.4,0,-11]);
export const CLERK_SHA='ed296f38ceb4fb63feec95193a31c7595eb36267ee7c771980936e79b71bdb31';
export const CLERK_SIZE=954676;
export const CLERK_STRIDE=1.311094;
export function verifyClerk(item,bytes,hash){
 if(item?.id!=='clerk'||item.style!=='tithe-clerk'||item.legacyRosterStyle!=='prefect'||item.hash!==CLERK_SHA.slice(0,20)||item.file!=='a_'+item.hash+'.mdl'||item.sha!==CLERK_SHA||hash!==CLERK_SHA||item.bytes!==CLERK_SIZE||item.bones!==80||item.sequences!==17||item.weightNormalization!=='studio-weight-sum255-v1'||!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((x,i)=>x===CLERK_ANCHOR[i])||item.motion!=='cmu-07-04-planted-v1'||item.turnMotion!=='cmu-69-17')throw Error('Учётчик: неверный проверенный источник');
 const p=validateCastBytes(item,bytes,{artCast:true});if(!p.weighted||!p.turn||Math.abs(p.stride-CLERK_STRIDE)>1e-6)throw Error('Учётчик: неверный записанный шаг');return p;
}
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clampDt=dt=>Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
// Normal clerk never changes the authored anchor. Debug gait is separate,
// only allowed after caller validates an explicit short clear native BSP lane.
export class ClerkMotion{
 constructor(policy,{fixtureLane=null}={}){this.policy=policy;this.x=CLERK_ANCHOR[0];this.y=CLERK_ANCHOR[1];this.z=CLERK_ANCHOR[2];this.yaw=0;this.fixtureLane=null;this.phase=0;this.state='idle';this.dwell=0;this.direction=1;
  if(fixtureLane!==null){if(!Array.isArray(fixtureLane)||fixtureLane.length!==2||fixtureLane.some(v=>!Number.isFinite(v))||Math.hypot(fixtureLane[0]-this.x,fixtureLane[1]-this.z)<1||Math.hypot(fixtureLane[0]-this.x,fixtureLane[1]-this.z)>4)throw Error('Учётчик: неверный отладочный маршрут');this.fixtureLane=[...fixtureLane];this.yaw=face(fixtureLane[0]-this.x,fixtureLane[1]-this.z);}}
 tick(dt,{player=null,talking=false,paused=false}={}){
  dt=paused?0:clampDt(dt);let sequence=0,speed=0,turnPhase=null;
  if(this.fixtureLane){
   if(this.state==='idle'&&dt>0){this.dwell+=dt;if(this.dwell>=.5){this.state='walk';this.dwell=0;}}
   if(this.state==='walk'){const dst=this.direction>0?this.fixtureLane:[CLERK_ANCHOR[0],CLERK_ANCHOR[2]], dx=dst[0]-this.x,dz=dst[1]-this.z,remaining=Math.hypot(dx,dz),move=Math.min(remaining,.9*dt);if(remaining>1e-8){this.x+=move*dx/remaining;this.z+=move*dz/remaining;}this.phase=(this.phase+move/this.policy.stride)%1;sequence=1;speed=dt>0?.9:0;
    if(remaining-move<1e-8){this.x=dst[0];this.z=dst[1];this.state='dwell';this.dwell=0;speed=0;sequence=0;}}
   else if(this.state==='dwell'){this.dwell+=dt;if(this.dwell>=.4){this.state='turn';this.turnTarget=this.yaw+Math.PI/2;this.quarter=0;}}
   if(this.state==='turn'&&dt>0){advanceRecordedTurn(this,this.turnTarget,dt,this.policy.turn);sequence=13;turnPhase=this.turnClip?.phase??.999;if(!this.recordedTurn){this.quarter++;if(this.quarter===2){this.direction*=-1;this.state='idle';this.dwell=0;}else this.turnTarget=this.yaw+Math.PI/2;}}
  }else if(!paused){
   const near=player&&Number.isFinite(player.x)&&Number.isFinite(player.z)&&Math.hypot(player.x-this.x,player.z-this.z)<(talking?4.5:3.6);
   if(near||this.recordedTurn){const target=near?face(player.x-this.x,player.z-this.z):this.recordedTurn.from+this.recordedTurn.delta;
    if(advanceRecordedTurn(this,target,dt,this.policy.turn)){sequence=13;turnPhase=this.turnClip.phase;}else if(talking)sequence=12;
   }else if(talking)sequence=12;
  }
  if(paused&&this.recordedTurn&&this.turnClip){sequence=13;turnPhase=this.turnClip.phase;}
  return{x:this.x,y:this.y,z:this.z,yaw:this.yaw,sequence,speed,stride:this.policy.stride,sequenceDuration:this.policy.durations[sequence],turnPhase,walkPhase:this.fixtureLane&&sequence===1?this.phase:null};
 }
}
