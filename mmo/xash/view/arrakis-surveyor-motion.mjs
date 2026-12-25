import {advanceRecordedTurn,angleDelta} from './shift-turn-motion.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
export const SURVEYOR_ANCHOR=Object.freeze([20,0,-10]);
export const SURVEYOR_LANE=Object.freeze([17,0,-10]);
// These exact source constants are written by the final role packaging gate.
import {SURVEYOR_SHA,SURVEYOR_SIZE,SURVEYOR_STRIDE} from './arrakis-surveyor-integrity.mjs';
export function verifySurveyor(item,bytes,hash){
 if(item?.id!=='surveyor'||item.style!=='arrakis-surveyor'||item.hash!==SURVEYOR_SHA.slice(0,20)||item.file!=='a_'+item.hash+'.mdl'||item.sha!==SURVEYOR_SHA||hash!==SURVEYOR_SHA||item.bytes!==SURVEYOR_SIZE||item.bones!==80||item.sequences!==17||item.weightNormalization!=='studio-weight-sum255-v1'||!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((x,i)=>x===SURVEYOR_ANCHOR[i])||!Array.isArray(item.laneEnd)||item.laneEnd.length!==3||!item.laneEnd.every((x,i)=>x===SURVEYOR_LANE[i])||item.motion!=='cmu-07-04-planted-v1'||item.turnMotion!=='cmu-69-17')throw Error('Разведчик: неверный проверенный источник');
 const p=validateCastBytes(item,bytes,{artCast:true});if(!p.weighted||!p.turn||Math.abs(p.stride-SURVEYOR_STRIDE)>1e-6)throw Error('Разведчик: неверный записанный шаг');return p;
}
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clampDt=dt=>Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
export class SurveyorMotion{
 constructor(policy){this.policy=policy;[this.x,this.y,this.z]=SURVEYOR_ANCHOR;this.yaw=face(SURVEYOR_LANE[0]-this.x,SURVEYOR_LANE[2]-this.z);this.phase=0;this.direction=1;this.dwell=0;}
 tick(dt,{player=null,talking=false,paused=false}={}){
  dt=paused?0:clampDt(dt);let sequence=talking?12:0,speed=0,turnPhase=null;
  const near=player&&Number.isFinite(player.x)&&Number.isFinite(player.z)&&Math.hypot(player.x-this.x,player.z-this.z)<2.6;
  const destination=this.direction>0?SURVEYOR_LANE:SURVEYOR_ANCHOR;
  const dx=destination[0]-this.x,dz=destination[2]-this.z,remaining=Math.hypot(dx,dz);
  let target=near||talking?(player&&Math.hypot(player.x-this.x,player.z-this.z)>.1?face(player.x-this.x,player.z-this.z):this.yaw):remaining>1e-8?face(dx,dz):this.yaw+Math.PI/2;
  if(this.recordedTurn||!paused&&(near||talking||remaining>1e-8&&Math.abs(angleDelta(target,this.yaw))>.045)){
   const delta=angleDelta(target,this.yaw),quarter=this.yaw+Math.max(-Math.PI/2,Math.min(Math.PI/2,delta));
   if(advanceRecordedTurn(this,quarter,dt,this.policy.turn)){sequence=13;turnPhase=this.turnClip.phase;}
  }else if(!paused&&!near&&!talking){
   if(remaining<1e-8){this.dwell+=dt;if(this.dwell>=.75){this.direction*=-1;this.dwell=0;}}
   else if(Math.abs(angleDelta(target,this.yaw))<=.045){const move=Math.min(remaining,.88*dt);if(move>0){this.x+=move*dx/remaining;this.z+=move*dz/remaining;this.phase=(this.phase+move/this.policy.stride)%1;sequence=1;speed=move/dt;}if(remaining-move<1e-8){this.x=destination[0];this.z=destination[2];sequence=0;speed=0;}}
  }
  return{x:this.x,y:this.y,z:this.z,yaw:this.yaw,sequence,speed,stride:this.policy.stride,sequenceDuration:this.policy.durations[sequence],turnPhase,walkPhase:sequence===1?this.phase:null};
 }
}
