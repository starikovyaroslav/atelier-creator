import {advanceRecordedTurn} from './shift-turn-motion.mjs';
import {validateCastBytes} from './shift-cast-policy.mjs';
export const SARI_ANCHOR=Object.freeze([10,0,10]);
export const SARI_SHA='6ba53bc9f4ef788fd0d6bee093c408f12b2a931f68d155e67f577f9fa928404c';
export const SARI_SIZE=3642496;
export const SARI_STRIDE=1.291398978862481;
// Original felinid body Rig source rather than a Rocketbox human substitute.
// Native corrected root bind orientation has forward -Y at native yaw zero.
export const SARI_NATIVE_YAW_OFFSET=90;
export const SARI_DRAW_BUDGET=Object.freeze([14168,4632,10976,1892]);
export function verifySari(item,bytes,hash){
 if(item?.id!=='sari'||item.style!=='tithe-sari-original'||item.legacyRosterStyle!=='felinid'||item.hash!==SARI_SHA.slice(0,20)||item.file!=='a_'+item.hash+'.mdl'||item.sha!==SARI_SHA||hash!==SARI_SHA||item.bytes!==SARI_SIZE||item.bones!==61||item.sequences!==17||item.weightNormalization!=='studio-weight-sum255-v1'||!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((x,i)=>x===SARI_ANCHOR[i])||item.motion!=='cmu-07-04-planted-v1'||item.turnMotion!=='cmu-69-17'||item.originalFelinid!==true||item.tailBones!==8||item.bodyparts!==4||!Array.isArray(item.drawCommandVertices)||item.drawCommandVertices.length!==4||!item.drawCommandVertices.every((n,i)=>n===SARI_DRAW_BUDGET[i]))throw Error('Сари: неверный проверенный источник');
 const p=validateCastBytes(item,bytes,{artCast:true});verifyDrawBudget(bytes);if(!p.weighted||!p.turn||Math.abs(p.stride-SARI_STRIDE)>1e-6)throw Error('Сари: неверный записанный шаг');return p;
}
// Pinned Xash R_StudioDrawPoints accumulates emitted strip vertices across
// meshes per submodel; native unique vertex count is not the draw limit.
function verifyDrawBudget(bytes){const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),i=o=>{if(o<0||o+4>bytes.length)throw Error('Сари: неверная таблица');return v.getInt32(o,true);};if(i(204)!==4)throw Error('Сари: неверные части модели');const off=i(208);for(let b=0;b<4;b++){const p=off+b*76;if(i(p+64)!==1||i(p+68)!==1)throw Error('Сари: части должны отображаться одновременно');const m=i(p+72),n=i(m+72),q=i(m+76);if(n<1||n>10||i(m+80)>16384)throw Error('Сари: неверный бюджет Studio');let count=0;for(let k=0;k<n;k++){let j=i(q+k*20+4),strips=0;while(true){if(j<244||j+2>bytes.length||++strips>16384)throw Error('Сари: неверный список треугольников');const c=v.getInt16(j,true);j+=2;if(!c)break;const l=Math.abs(c);if(l<3||j+8*l>bytes.length||(count+=l)>16384)throw Error('Сари: переполнение Studio');j+=8*l;}}if(count!==SARI_DRAW_BUDGET[b])throw Error('Сари: изменился бюджет Studio');}}
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clampDt=dt=>Math.max(0,Math.min(.25,Number.isFinite(dt)?dt:0));
export class SariMotion{
 constructor(policy){this.policy=policy;this.x=SARI_ANCHOR[0];this.y=SARI_ANCHOR[1];this.z=SARI_ANCHOR[2];this.yaw=0;}
 tick(dt,{player=null,talking=false,paused=false}={}){
  dt=paused?0:clampDt(dt);let sequence=talking?12:0,turnPhase=null;
  if(!paused){const near=player&&Number.isFinite(player.x)&&Number.isFinite(player.z)&&Math.hypot(player.x-this.x,player.z-this.z)<3.6;if(near||this.recordedTurn){const target=near?face(player.x-this.x,player.z-this.z):this.recordedTurn.from+this.recordedTurn.delta;
   if(advanceRecordedTurn(this,target,dt,this.policy.turn)){sequence=13;turnPhase=this.turnClip.phase;}
  }}
  if(paused&&this.recordedTurn&&this.turnClip){sequence=13;turnPhase=this.turnClip.phase;}
  return{x:this.x,y:this.y,z:this.z,yaw:this.yaw,sequence,speed:0,stride:this.policy.stride,sequenceDuration:this.policy.durations[sequence],turnPhase,walkPhase:null};
 }
}
