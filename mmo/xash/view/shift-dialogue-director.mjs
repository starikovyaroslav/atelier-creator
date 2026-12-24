// Important conversations use authored first-person composition: the native
// player's eye is fixed; only the view angle is eased toward a real actor.
import {memoryReaction} from './shift-actor-memory.mjs';
import {shiftNarrative} from './shift-narrative.mjs';
export function dialoguePlan(target,state,{refusal=false,actions=[]}={}){
 const scene=shiftNarrative(target,state,{refusal,actions});if(!scene)return null;
 let text=scene.text;
 const reaction=memoryReaction(state.memory,target);
 const last=state.memory[target]?.events?.find(e=>e.action==='legal'||e.action==='witness');
 if(last&&reaction==='trusting')text+=' Я запомнил ваш выбор.';
 if(last&&reaction==='suspicious')text+=' Я помню, что порядок был нарушен.';
 return {id:'shift-dialogue-'+target,title:scene.title,text,reaction};
}
const d2r=Math.PI/180,r2d=180/Math.PI,limit=(n,l,h)=>Math.max(l,Math.min(h,n));
export function createDialogueFocus(player,actor,now,{reduced=false}={}){
 if(reduced||!player||!actor||![player.x,player.z,player.eyeY,player.yaw,player.pitch,actor.x,actor.y,actor.z,now].every(Number.isFinite))return null;
 const dx=actor.x-player.x,dz=actor.z-player.z,dy=actor.y+1.5-player.eyeY;
 if(Math.hypot(dx,dz)<.2)return null;
 const startYaw=Math.atan2(-Math.cos(player.yaw),Math.sin(player.yaw))*r2d,startPitch=player.pitch*r2d,goalYaw=Math.atan2(-dz,dx)*r2d,goalPitch=-Math.atan2(dy,Math.hypot(dx,dz))*r2d;
 const yawDelta=limit(((goalYaw-startYaw+540)%360)-180,-52,52),pitchDelta=limit(goalPitch-startPitch,-24,24);
 return{sample(time){let u=limit((time-now)/360,0,1);u=u*u*(3-2*u);return[player.x*36,-player.z*36,player.eyeY*36,startPitch+pitchDelta*u,startYaw+yawDelta*u];}};
}
