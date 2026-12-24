// R1.04: authored incident in the actual Shift VII room, not a reward-bearing
// cutscene. Actor paths are staged inside the plaza; the native player remains
// at spawn. Both completion and Skip restore the same neutral initial scene.
import {actorRoster} from './zone-contract.mjs';
import {chapterSceneSample} from './hive-chapter-scenes.mjs';
import layout from './shift-vii-layout.json' with {type:'json'};
const roster=actorRoster(layout);
const home=new Map(roster.map(([style,x,y,z,yaw,id])=>[id,{style,x,y,z,yaw,sequence:0,speed:0}]));
const worker=home.get('worker');
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clamp=(v,l=0,h=1)=>Math.max(l,Math.min(h,v));
const shots=Object.freeze([
 {at:0,eye:[0,3.4,15],look:[0,1.4,2],caption:'Смена VII · Площадь регистрации'},
 {at:1800,eye:[-2.4,2.0,5.6],look:[0,1.6,2.8],caption:'Регистратор: «Наряд есть. Отметка счётчика отсутствует. Без неё пайка не будет».'},
 {at:4700,eye:[-2.7,2.2,7.3],look:[-1.1,1.35,4.7],caption:'Иво: «Я был здесь. Счётчик сбился. Я три смены не получал пайка».'},
 {at:7700,eye:[-0.8,2.2,10.5],look:[-4.4,1.4,8],caption:'Регистратор: «Следующий. Вы тоже без допуска. Подходите».'},
 {at:10400,eye:[0,1.78,24],look:[0,1.78,2],caption:'Подойдите к регистратору. Получите временный допуск.'}
]);
export const SHIFT_INTRO=Object.freeze({id:'hive.shift-vii.incident',shots});
export const SHIFT_INTRO_DURATION=shots.at(-1).at;
export function shiftIntroActor(id,time,{finished=false}={}){
 const base=home.get(id);if(!base)throw Error('Unknown Shift actor '+id);
 if(finished||time>=SHIFT_INTRO_DURATION)return {...base};
 const t=clamp(time,0,SHIFT_INTRO_DURATION);
 if(id==='worker'){
  const from={x:-1.4,z:4.2},u=clamp((t-4700)/3600),x=from.x+(worker.x-from.x)*u,z=from.z+(worker.z-from.z)*u;
  return {...base,x,z,yaw:u>0&&u<1?face(worker.x-from.x,worker.z-from.z):face(0-x,2-z),sequence:t>=4700&&t<8300?1:t<4700&&t>2100?3:0,speed:t>=4700&&t<8300?Math.hypot(worker.x-from.x,worker.z-from.z)/3.6:0};
 }
 if(id==='clerk')return {...base,yaw:face(-1.4,2.2),sequence:t>=1500&&t<4700?3:0};
 if(id==='queue-resident')return {...base,yaw:face(-1.4-base.x,4.2-base.z),sequence:t>4700&&t<6900?3:0};
 return {...base};
}
export function shiftIntroSample(time,{skip=false,reduced=false}={}){
 const ended=skip||reduced||time>=SHIFT_INTRO_DURATION;
 const actors=Object.fromEntries([...home.keys()].map(id=>[id,shiftIntroActor(id,time,{finished:ended})]));
 return ended?{done:true,view:null,caption:shots.at(-1).caption,actors,goal:'Подойдите к регистратору. Получите временный допуск.'}:{...chapterSceneSample(SHIFT_INTRO,Math.max(0,time)),actors,goal:null};
}
