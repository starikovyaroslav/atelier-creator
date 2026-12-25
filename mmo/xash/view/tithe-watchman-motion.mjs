import {advanceRecordedTurn} from './shift-turn-motion.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
export const WATCHMAN_ANCHOR=Object.freeze([16,3,-17]);
export const WATCHMAN_LANE=Object.freeze([16,-13]);
export const WATCHMAN_SHA='5cb51c5ec820f25c8ae69ba5501c713e6ed6b5d249c304f2df162084b99d35ec';
export const WATCHMAN_SIZE=1267084;
export const WATCHMAN_STRIDE=1.311094;
export function verifyWatchman(item,bytes,hash){
 if(item?.id!=='watchman'||item.style!=='tithe-watchman'||item.legacyRosterStyle!=='guard'||item.hash!==WATCHMAN_SHA.slice(0,20)||item.file!=='a_'+item.hash+'.mdl'||item.sha!==WATCHMAN_SHA||hash!==WATCHMAN_SHA||item.bytes!==WATCHMAN_SIZE||item.bones!==80||item.sequences!==17||item.weightNormalization!=='studio-weight-sum255-v1'||!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((x,i)=>x===WATCHMAN_ANCHOR[i])||!Array.isArray(item.debugLaneEnd)||item.debugLaneEnd.length!==3||item.debugLaneEnd[0]!==WATCHMAN_LANE[0]||item.debugLaneEnd[1]!==3||item.debugLaneEnd[2]!==WATCHMAN_LANE[1]||item.motion!=='cmu-07-04-planted-v1'||item.turnMotion!=='cmu-69-17')throw Error('Дозорный: неверный проверенный источник');
 const p=validateCastBytes(item,bytes,{artCast:true});if(!p.weighted||!p.turn||Math.abs(p.stride-WATCHMAN_STRIDE)>1e-6)throw Error('Дозорный: неверный записанный шаг');return p;
}
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clampDt=dt=>Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
export class WatchmanMotion{
 // Original elevated supervision patrol, exact existing endpoints.
 // Both standing/crouch hulls and regular staircase access verified separately.
 constructor(policy,{fixture=false}={}){this.policy=policy;this.fixture=fixture;[this.x,this.y,this.z]=WATCHMAN_ANCHOR;this.yaw=face(WATCHMAN_LANE[0]-this.x,WATCHMAN_LANE[1]-this.z);this.phase=0;this.state='idle';this.dwell=0;this.direction=1;}
 tick(dt,{player=null,paused=false}={}){
  dt=paused?0:clampDt(dt);let sequence=0,speed=0,turnPhase=null;const near=!this.fixture&&player&&Number.isFinite(player.x)&&Number.isFinite(player.z)&&Number.isFinite(player.y)&&Math.abs(player.y-this.y)<.8&&Math.hypot(player.x-this.x,player.z-this.z)<1.15;
  if(near&&this.state!=='turn')dt=0;
  if(this.state==='idle'&&dt>0){this.dwell+=dt;if(this.dwell>=.5){this.state='walk';this.dwell=0;}}
  if(this.state==='walk'){const dst=this.direction>0?WATCHMAN_LANE:[WATCHMAN_ANCHOR[0],WATCHMAN_ANCHOR[2]],dx=dst[0]-this.x,dz=dst[1]-this.z,remaining=Math.hypot(dx,dz),move=Math.min(remaining,.9*dt);if(remaining>1e-8){this.x+=move*dx/remaining;this.z+=move*dz/remaining;}this.phase=(this.phase+move/this.policy.stride)%1;sequence=near?0:1;speed=dt>0?.9:0;if(remaining-move<1e-8){this.x=dst[0];this.z=dst[1];this.state='dwell';this.dwell=0;speed=0;sequence=0;}}
  else if(this.state==='dwell'){this.dwell+=dt;if(this.dwell>=.4){this.state='turn';this.turnTarget=this.yaw+Math.PI/2;this.quarter=0;}}
  if(this.state==='turn'&&dt>0){advanceRecordedTurn(this,this.turnTarget,dt,this.policy.turn);sequence=13;turnPhase=this.turnClip?.phase??.999;if(!this.recordedTurn){this.quarter++;if(this.quarter===2){this.direction*=-1;this.state='idle';this.dwell=0;}else this.turnTarget=this.yaw+Math.PI/2;}}
  else if(this.state==='turn'&&this.recordedTurn&&this.turnClip){sequence=13;turnPhase=this.turnClip.phase;}
  return{x:this.x,y:this.y,z:this.z,yaw:this.yaw,sequence,speed,stride:this.policy.stride,sequenceDuration:this.policy.durations[sequence],turnPhase,walkPhase:sequence===1?this.phase:null};
 }
}
