// Runtime-facing action availability. The domain still validates every actual
// native interaction, document sequence and durable save; optional human
// stories are full playable actions, never fabricated evidence or rewards.
import {shiftDomain,shiftAvailable} from './shift-vii-domain.mjs';
import {SHIFT_SIDE_SCENES} from './shift-side-scenes.mjs';
const allowed=new Set(['accept','listen','service-access','read-rule','worker-copy','inspect-seal','archive-copy','record-signal','print-counter-copy','confirm-witness','skill-trust-copy','skill-selftest','skill-regulation','skill-observe-seal','legal','witness','ration','share-personal-ration','keep-personal-ration','return-witness-copy','retain-witness-copy','exit',...Object.keys(SHIFT_SIDE_SCENES)]);
export function shiftPlayableOptions(state,target=null,{optional=true}={}){
 const options=shiftAvailable(state,target).filter(a=>allowed.has(a.id)&&(optional||!a.optional));
 // A real conversation may explain prerequisites, but is not a recorded
 // action or a way to acquire an unverified second copy.
 if((!target||target==='queue-witness')&&state.used.accept&&!state.used['confirm-witness']&&!state.decision&&(!state.used.listen||!state.facts.includes('workerCopy')))options.push({id:'witness-refusal',target:'queue-witness',label:'Спросить свидетеля'});
 return options;
}
export function createShiftPlayableDomain({optional=true}={}){
 return {...shiftDomain,options:(s,t)=>shiftPlayableOptions(s,t,{optional}),append:(s,e)=>e.type==='train'||allowed.has(e.action)?shiftDomain.append(s,e):null};
}
