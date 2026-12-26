// Accepted story events are the sole memory source. Witnesses are limited to
// direct participants and same-deck authored sight/range; no omniscience.
import {shiftSightClear} from './shift-vii-navigation.mjs';
const IDS=['clerk','worker','queue-witness','engineer','guard','queue-resident','ration-keeper'],residents=new Set(['worker','queue-witness','queue-resident','ration-keeper']),authority=new Set(['clerk','guard']);
const clamp=n=>Math.max(-10,Math.min(10,n));
const valid=p=>p&&[p.x,p.y,p.z].every(Number.isFinite)&&Math.abs(p.x)<=18&&Math.abs(p.z)<=28&&p.y>=0&&p.y<=12;
const xyz=p=>({x:p.x,y:p.y,z:p.z});
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
export function collectShiftObservation(target,player,actors,gateOpen=false){
 if(!valid(player)||!Array.isArray(actors))return null;
 const witnesses=[];for(const a of actors){
  if(!IDS.includes(a.id)||!valid(a)||witnesses.some(w=>w.id===a.id))continue;
  const direct=a.id===target;
  if((direct?distance(player,a)<=3:distance(player,a)<=3.8)&&shiftSightClear(player,a,{gateOpen}))witnesses.push({id:a.id,pos:xyz(a)});
 }
 return {player:xyz(player),gateOpen:Boolean(gateOpen),witnesses:witnesses.sort((a,b)=>a.id.localeCompare(b.id))};
}
export function verifyShiftObservation(target,o){
 if(!o||!valid(o.player)||typeof o.gateOpen!=='boolean'||!Array.isArray(o.witnesses)||o.witnesses.length>IDS.length)return false;
 if(o.witnesses.some(w=>!IDS.includes(w.id)||!valid(w.pos)))return false;
 const verified=collectShiftObservation(target,o.player,o.witnesses.map(w=>({id:w.id,...w.pos})),o.gateOpen);
 return JSON.stringify(verified)===JSON.stringify(o);
}
export function initialActorMemory(){return Object.fromEntries(IDS.map(id=>[id,{trust:0,suspicion:0,events:[]}]));}
export function rememberShiftEvent(memory,event){
 if(!event?.observation||!verifyShiftObservation(event.target,event.observation))return;
 for(const w of event.observation.witnesses){
  const m=memory[w.id];if(!m||m.events.some(e=>e.action===event.action))continue;
  let trust=0,suspicion=0;
  if(event.action==='witness'){if(residents.has(w.id))trust=2;else if(authority.has(w.id))suspicion=1;}
  else if(event.action==='legal'){if(authority.has(w.id))trust=2;else if(residents.has(w.id)){trust=-1;suspicion=1;}}
  else if(event.action==='share-personal-ration'&&w.id==='worker')trust=2;
  else if(['listen','worker-copy','confirm-witness','skill-trust-copy'].includes(event.action)&&w.id===event.target)trust=1;
  m.trust=clamp(m.trust+trust);m.suspicion=clamp(m.suspicion+suspicion);m.events.push({action:event.action,trust,suspicion});
 }
}
export function memoryReaction(memory,id){const m=memory[id];if(!m)return'neutral';if(m.suspicion>0)return'suspicious';if(m.trust>0)return'trusting';if(m.trust<0)return'cold';return'neutral';}
