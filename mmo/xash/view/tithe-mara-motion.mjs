import {advanceRecordedTurn,angleDelta} from './shift-turn-motion.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
export const MARA_ANCHOR=Object.freeze([-10,0,9]);
export const MARA_SHA='b0d3739efb36fc6d20efc9b743ea3dca55c0bf295af61db6d5dde1aa0ae09e37';
export function verifyMara(item,bytes,hash){
 if(item?.id!=='mara'||item.style!=='tithe-mara'||item.hash!==MARA_SHA.slice(0,20)||item.file!=='a_'+item.hash+'.mdl'||item.sha!==MARA_SHA||hash!==MARA_SHA||item.bytes!==1134912||item.bones!==80||item.sequences!==17||item.weightNormalization!=='studio-weight-sum255-v1'||!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((x,i)=>x===MARA_ANCHOR[i])||item.motion!=='cmu-07-04-planted-v1'||item.turnMotion!=='cmu-69-17')throw Error('Мара: неверный проверенный источник');
 const p=validateCastBytes(item,bytes,{artCast:true});if(!p.weighted||!p.turn||Math.abs(p.stride-1.282)>1e-6)throw Error('Мара: неверный записанный шаг');return p;
}
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clampDt=dt=>Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
export class MaraMotion{
 constructor(policy,{fixture=false}={}){this.policy=policy;this.fixture=fixture;this.yaw=fixture?0:0;this.x=-10;this.z=9;this.phase=0;this.state='idle';this.dwell=0;this.direction=-1;this.quarter=0;}
 tick(dt,{player=null,talking=false,paused=false}={}){
  dt=paused?0:clampDt(dt);let sequence=0,speed=0,turnPhase=null;
  if(this.fixture){
   if(this.state==='idle'&&dt>0){this.dwell+=dt;if(this.dwell>=.5){this.state='walk';this.dwell=0;}}
   if(this.state==='walk'){const dst=this.direction<0?-13:-10,move=Math.min(Math.abs(dst-this.x),.92*dt);this.x+=move*this.direction;this.phase=(this.phase+move/this.policy.stride)%1;sequence=1;speed=dt>0?.92:0;
    if(this.x===dst){this.state='dwell';this.dwell=0;speed=0;sequence=0;}}
   else if(this.state==='dwell'){this.dwell+=dt;if(this.dwell>=.4){this.state='turn';this.turnTarget=this.yaw+Math.PI/2;this.quarter=0;}}
   if(this.state==='turn'&&dt>0){advanceRecordedTurn(this,this.turnTarget,dt,this.policy.turn);sequence=13;turnPhase=this.turnClip?.phase??.999;if(!this.recordedTurn){this.quarter++;if(this.quarter===2){this.direction*=-1;this.state='idle';this.dwell=0;}else this.turnTarget=this.yaw+Math.PI/2;}}
  }else if(!paused){
   const near=player&&Number.isFinite(player.x)&&Number.isFinite(player.z)&&Math.hypot(player.x-this.x,player.z-this.z)<3.6;
   if(near||this.recordedTurn){const target=near?face(player.x-this.x,player.z-this.z):this.recordedTurn.from+this.recordedTurn.delta;
    if(advanceRecordedTurn(this,target,dt,this.policy.turn)){sequence=13;turnPhase=this.turnClip.phase;}else if(talking)sequence=12;
   }else if(talking)sequence=12;
  }
  if(paused&&this.recordedTurn&&this.turnClip){sequence=13;turnPhase=this.turnClip.phase;}
  return{x:this.x,y:0,z:this.z,yaw:this.yaw,sequence,speed,stride:this.policy.stride,sequenceDuration:this.policy.durations[sequence],turnPhase,walkPhase:this.fixture&&sequence===1?this.phase:null};
 }
}
