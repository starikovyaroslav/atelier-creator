import {advanceRecordedTurn,angleDelta} from './shift-turn-motion.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
export const WATERKEEPER_ANCHOR=Object.freeze([-16,0,27]);
export const WATERKEEPER_LANE=Object.freeze([-16,0,24]);
// These exact source constants are written by the final role packaging gate.
import {WATERKEEPER_SHA,WATERKEEPER_SIZE,WATERKEEPER_STRIDE} from './arrakis-waterkeeper-integrity.mjs';
export function verifyWaterkeeper(item,bytes,hash){
 if(item?.id!=='waterkeeper'||item.style!=='arrakis-waterkeeper'||item.hash!==WATERKEEPER_SHA.slice(0,20)||item.file!=='a_'+item.hash+'.mdl'||item.sha!==WATERKEEPER_SHA||hash!==WATERKEEPER_SHA||item.bytes!==WATERKEEPER_SIZE||item.bones!==80||item.sequences!==17||item.weightNormalization!=='studio-weight-sum255-v1'||!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((x,i)=>x===WATERKEEPER_ANCHOR[i])||!Array.isArray(item.laneEnd)||item.laneEnd.length!==3||!item.laneEnd.every((x,i)=>x===WATERKEEPER_LANE[i])||item.motion!=='cmu-07-04-planted-v1'||item.turnMotion!=='cmu-69-17')throw Error('Смотритель воды: неверный проверенный источник');
 const p=validateCastBytes(item,bytes,{artCast:true});verifyDrawBudget(bytes);if(!p.weighted||!p.turn||Math.abs(p.stride-WATERKEEPER_STRIDE)>1e-6)throw Error('Смотритель воды: неверный записанный шаг');return p;
}
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clampDt=dt=>Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
export class WaterkeeperMotion{
 constructor(policy){this.policy=policy;[this.x,this.y,this.z]=WATERKEEPER_ANCHOR;this.yaw=face(WATERKEEPER_LANE[0]-this.x,WATERKEEPER_LANE[2]-this.z);this.phase=0;this.direction=1;this.dwell=0;}
 tick(dt,{player=null,talking=false,paused=false}={}){
  dt=paused?0:clampDt(dt);let sequence=talking?12:0,speed=0,turnPhase=null;
  const near=player&&Number.isFinite(player.x)&&Number.isFinite(player.z)&&Math.hypot(player.x-this.x,player.z-this.z)<3.8;
  const destination=this.direction>0?WATERKEEPER_LANE:WATERKEEPER_ANCHOR;
  const dx=destination[0]-this.x,dz=destination[2]-this.z,remaining=Math.hypot(dx,dz);
  let target=near||talking?(player&&Math.hypot(player.x-this.x,player.z-this.z)>.1?face(player.x-this.x,player.z-this.z):this.yaw):remaining>1e-8?face(dx,dz):this.yaw+Math.PI/2;
  if(this.recordedTurn||!paused&&(near||talking||remaining>1e-8&&Math.abs(angleDelta(target,this.yaw))>.045)){
   const delta=angleDelta(target,this.yaw),quarter=this.yaw+Math.max(-Math.PI/2,Math.min(Math.PI/2,delta));
   if(advanceRecordedTurn(this,quarter,dt,this.policy.turn)){sequence=13;turnPhase=this.turnClip.phase;}
  }else if(!paused&&!near&&!talking){
   if(remaining<1e-8){this.dwell+=dt;if(this.dwell>=.95){this.direction*=-1;this.dwell=0;}}
   else if(Math.abs(angleDelta(target,this.yaw))<=.045){const move=Math.min(remaining,.78*dt);if(move>0){this.x+=move*dx/remaining;this.z+=move*dz/remaining;this.phase=(this.phase+move/this.policy.stride)%1;sequence=1;speed=move/dt;}if(remaining-move<1e-8){this.x=destination[0];this.z=destination[2];sequence=0;speed=0;}}
  }
  return{x:this.x,y:this.y,z:this.z,yaw:this.yaw,sequence,speed,stride:this.policy.stride,sequenceDuration:this.policy.durations[sequence],turnPhase,walkPhase:sequence===1?this.phase:null};
 }
}

const WATERKEEPER_DRAW_BUDGET=[490,5324,3866];
function verifyDrawBudget(bytes){const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),i=o=>{if(o<0||o+4>bytes.length)throw Error('Смотритель воды: неверная таблица');return v.getInt32(o,true);};if(i(204)!==3)throw Error('Смотритель воды: неверные части модели');const off=i(208);for(let b=0;b<3;b++){const p=off+b*76;if(i(p+64)!==1||i(p+68)!==1)throw Error('Смотритель воды: части должны отображаться одновременно');const m=i(p+72),n=i(m+72),q=i(m+76);if(n<1||n>10||i(m+80)>16384)throw Error('Смотритель воды: неверный бюджет Studio');let count=0;for(let k=0;k<n;k++){let j=i(q+k*20+4),strips=0;while(true){if(j<244||j+2>bytes.length||++strips>16384)throw Error('Смотритель воды: неверный список треугольников');const c=v.getInt16(j,true);j+=2;if(!c)break;const l=Math.abs(c);if(l<3||j+8*l>bytes.length||(count+=l)>16384)throw Error('Смотритель воды: переполнение Studio');j+=8*l;}}if(count!==WATERKEEPER_DRAW_BUDGET[b])throw Error('Смотритель воды: изменился бюджет Studio');}}
