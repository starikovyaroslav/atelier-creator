import {advanceRecordedTurn,angleDelta} from './shift-turn-motion.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
export const GUIDE_ANCHOR=Object.freeze([13,0,25]);
export const GUIDE_LANE=Object.freeze([14.2,0,25]);
// These exact source constants are written by the final role packaging gate.
import {GUIDE_SHA,GUIDE_SIZE,GUIDE_STRIDE} from './arrakis-guide-integrity.mjs';
export function verifyGuide(item,bytes,hash){
 if(item?.id!=='guide'||item.style!=='arrakis-guide'||item.hash!==GUIDE_SHA.slice(0,20)||item.file!=='a_'+item.hash+'.mdl'||item.sha!==GUIDE_SHA||hash!==GUIDE_SHA||item.bytes!==GUIDE_SIZE||item.bones!==80||item.sequences!==17||item.weightNormalization!=='studio-weight-sum255-v1'||!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((x,i)=>x===GUIDE_ANCHOR[i])||!Array.isArray(item.laneEnd)||item.laneEnd.length!==3||!item.laneEnd.every((x,i)=>x===GUIDE_LANE[i])||item.motion!=='rocketbox-female-neutral-v1'||item.walkSourceSHA!=='e210c9e34949a4eacad0a85021d4d1a59aab177ca1737e6038309896147ebae2'||item.turnMotion!=='rocketbox-female-left-90'||item.turnSourceSHA!=='240d68bd4ef3ab65a7307256fb733b16bd66b8e2c0e6a437d412cd157e1096c9')throw Error('Проводник: неверный проверенный источник');
 const p=validateCastBytes(item,bytes,{artCast:true});if(!p.weighted||!p.turn||Math.abs(p.stride-GUIDE_STRIDE)>1e-6)throw Error('Проводник: неверный записанный шаг');return p;
}
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clampDt=dt=>Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
export class GuideMotion{
 constructor(policy){this.policy=policy;[this.x,this.y,this.z]=GUIDE_ANCHOR;this.yaw=face(GUIDE_LANE[0]-this.x,GUIDE_LANE[2]-this.z);this.phase=0;this.direction=1;this.dwell=0;}
 tick(dt,{player=null,talking=false,paused=false}={}){
  dt=paused?0:clampDt(dt);let sequence=talking?12:0,speed=0,turnPhase=null;
  const near=player&&Number.isFinite(player.x)&&Number.isFinite(player.z)&&Math.hypot(player.x-this.x,player.z-this.z)<3.0;
  const destination=this.direction>0?GUIDE_LANE:GUIDE_ANCHOR;
  const dx=destination[0]-this.x,dz=destination[2]-this.z,remaining=Math.hypot(dx,dz);
  let target=near||talking?(player&&Math.hypot(player.x-this.x,player.z-this.z)>.1?face(player.x-this.x,player.z-this.z):this.yaw):remaining>1e-8?face(dx,dz):this.yaw+Math.PI/2;
  if(this.recordedTurn||!paused&&(near||talking||remaining>1e-8&&Math.abs(angleDelta(target,this.yaw))>.045)){
   const delta=angleDelta(target,this.yaw),quarter=this.yaw+Math.max(-Math.PI/2,Math.min(Math.PI/2,delta));
   if(advanceRecordedTurn(this,quarter,dt,this.policy.turn)){sequence=13;turnPhase=this.turnClip.phase;}
  }else if(!paused&&!near&&!talking){
   if(remaining<1e-8){this.dwell+=dt;if(this.dwell>=2.1){this.direction*=-1;this.dwell=0;}}
   else if(Math.abs(angleDelta(target,this.yaw))<=.045){const move=Math.min(remaining,.72*dt);if(move>0){this.x+=move*dx/remaining;this.z+=move*dz/remaining;this.phase=(this.phase+move/this.policy.stride)%1;sequence=1;speed=move/dt;}if(remaining-move<1e-8){this.x=destination[0];this.z=destination[2];sequence=0;speed=0;}}
  }
  return{x:this.x,y:this.y,z:this.z,yaw:this.yaw,sequence,speed,stride:this.policy.stride,sequenceDuration:this.policy.durations[sequence],turnPhase,walkPhase:sequence===1?this.phase:null};
 }
}
