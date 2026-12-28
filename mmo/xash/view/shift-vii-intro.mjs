// R38: a five-beat witnessed incident, blocked inside the exact Shift VII
// native plaza. Cuts, actors and captions only; the player's native hull,
// interaction targets, outcome, and ledger are never displaced or changed.
import {actorRoster} from './zone-contract.mjs';
import layout from './shift-vii-layout.json' with {type:'json'};
const roster=actorRoster(layout);
const home=new Map(roster.map(([style,x,y,z,yaw,id])=>[id,{style,x,y,z,yaw,sequence:0,speed:0}]));
const worker=home.get('worker'),clerk=home.get('clerk');
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clamp=(v,l=0,h=1)=>Math.max(l,Math.min(h,v));
const delta=(a,b)=>Math.atan2(Math.sin(a-b),Math.cos(a-b));
const smooth=u=>u*u*(3-2*u);
// Exact stationary subjects during speech; a short native-floor approach from
// the existing queue to Ivo's unchanged home, not a new game/navigation route.
const stand={x:-3,z:6.375};
const workerTalkYaw=face(clerk.x-stand.x,clerk.z-stand.z);
const workerTravelYaw=workerTalkYaw+Math.PI;
const clerkWorkerYaw=face(stand.x-clerk.x,stand.z-clerk.z);
const clerkPlayerYaw=face(0-clerk.x,24-clerk.z);
const WALK_START=11800,WALK_END=14030,TURN_START=8300,QUARTER_MS=1750;
const shots=Object.freeze([
 {at:0,eye:[0,2.4,22],look:[0,3.8,2],caption:'Смена VII · Площадь регистрации'},
 {at:2050,eye:[2.3,1.85,6.8],look:[-1.25,1.48,3.8],caption:'Регистратор: «Наряд есть. Отметка счётчика отсутствует. Без неё пайка не будет».'},
 {at:5650,eye:[-1.25,1.65,5.5],look:[stand.x,1.48,stand.z],caption:'Иво: «Я был здесь. Счётчик сбился. Я три смены не получал пайка».'},
 {at:8400,eye:[1.05,1.72,4.6],look:[0,1.46,2],caption:'Регистратор: «Следующий. Вы тоже без допуска. Подходите».'},
 {at:12200,eye:[0,1.78,24],look:[0,1.78,2],caption:'Подойдите к регистратору. Получите временный допуск.'},
 {at:14900,eye:[0,1.78,24],look:[0,1.78,2],caption:'Подойдите к регистратору. Получите временный допуск.'}
]);
export const SHIFT_INTRO=Object.freeze({id:'hive.shift-vii.incident',shots});
export const SHIFT_INTRO_DURATION=shots.at(-1).at;
// Use recorded native turn heading rather than double-applying root rotation.
// A non-art fallback eases only yaw; no new animation assets or slots.
function stagedTurn(p,from,to,u,policy){
 u=clamp(u);const d=delta(to,from),right=d<0;
 if(!policy?.heading?.length)return {...p,yaw:from+d*smooth(u)};
 const h=policy.heading,last=h.at(-1),v=right?1-u:u,i=Math.floor(v*(h.length-1)),j=Math.min(i+1,h.length-1),f=v*(h.length-1)-i;
 const phase=clamp(v,0,.999),normalized=clamp(((1-f)*h[i]+f*h[j])/last);
 return {...p,yaw:from+d*(right?1-normalized:normalized),sequence:13,turn:{phase,direction:right?-1:1}};
}
function stagedSpeech(p,t,start,end,sequence=3){
 if(t<start||t>=end)return p;
 // A single, phase-controlled existing gesture/listen clip, not repeated loops.
 return {...p,sequence,speechSequence:sequence,speechPhase:clamp((t-start)/(end-start),0,.999)};
}
function walkFraction(t){
 const duration=(WALK_END-WALK_START)/1000,ramp=.22,elapsed=clamp((t-WALK_START)/1000,0,duration),total=duration-ramp;
 const distance=elapsed<ramp?elapsed*elapsed/(2*ramp):elapsed>duration-ramp?total-(duration-elapsed)**2/(2*ramp):elapsed-ramp/2;
 const factor=elapsed<ramp?elapsed/ramp:elapsed>duration-ramp?(duration-elapsed)/ramp:1;
 return {u:clamp(distance/total),speed:Math.hypot(worker.x-stand.x,worker.z-stand.z)*factor/total};
}
export function shiftIntroActor(id,time,{finished=false,turnPolicies={}}={}){
 const base=home.get(id);if(!base)throw Error('Unknown Shift actor '+id);
 if(finished||time>=SHIFT_INTRO_DURATION)return {...base};
 const t=clamp(Number.isFinite(time)?time:0,0,SHIFT_INTRO_DURATION),policy=turnPolicies[id];
 if(id==='worker'){
  const p={...base,...stand,yaw:workerTalkYaw};
  if(t<TURN_START)return stagedSpeech(p,t,5650,8290);
  if(t<WALK_START){const u=(t-TURN_START)/QUARTER_MS,first=u<1,from=workerTalkYaw+(first?0:Math.PI/2),to=from+Math.PI/2;return stagedTurn(p,from,to,first?u:u-1,policy);}
  if(t<WALK_END){const {u,speed}=walkFraction(t);return {...p,x:stand.x+(worker.x-stand.x)*u,z:stand.z+(worker.z-stand.z)*u,yaw:workerTravelYaw,sequence:1,speed};}
  if(t<14760)return stagedTurn(base,workerTravelYaw,base.yaw,(t-WALK_END)/(14760-WALK_END),policy);
  return {...base};
 }
 if(id==='clerk'){
  const p={...base,yaw:clerkWorkerYaw};
  if(t<8400)return stagedSpeech(p,t,2150,5060);
  if(t<9130)return stagedTurn(p,clerkWorkerYaw,clerkPlayerYaw,(t-8400)/730,policy);
  if(t<12100)return stagedSpeech({...base,yaw:clerkPlayerYaw},t,9140,12060);
  if(t<13850)return stagedTurn(base,clerkPlayerYaw,base.yaw,(t-12100)/1750,policy);
  return {...base};
 }
 if(id==='queue-resident')return stagedSpeech(base,t,5650,8290,12);
 return {...base};
}
function viewOf(shot){const e=shot.eye,s=shot.look,dx=s[0]-e[0],dy=s[1]-e[1],dz=s[2]-e[2];return[e[0]*36,-e[2]*36,e[1]*36,-Math.atan2(dy,Math.hypot(dx,dz))*180/Math.PI,Math.atan2(-dz,dx)*180/Math.PI];}
export function shiftIntroSample(time,{skip=false,reduced=false,turnPolicies={}}={}){
 const ended=skip||reduced||time>=SHIFT_INTRO_DURATION,t=Number.isFinite(time)?Math.max(0,time):0;
 const actors=Object.fromEntries([...home.keys()].map(id=>[id,shiftIntroActor(id,t,{finished:ended,turnPolicies})]));
 if(ended)return {done:true,view:null,caption:shots.at(-1).caption,actors,goal:shots.at(-1).caption};
 let beat=0;while(beat+1<shots.length&&t>=shots[beat+1].at)beat++;
 const shot=shots[beat];return {done:false,beat,view:viewOf(shot),caption:shot.caption,actors,goal:null};
}
