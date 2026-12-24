// Actual replay domain (not design-only graph). Audit every equivalence class
// of valid accepted action sets + persona skill levels, preserving representative
// real histories. Order-independence of facts, rewards and skills is checked.
import assert from 'node:assert/strict';
import {newShiftSave,shiftState,shiftAppend,shiftAvailable,readShift,writeShift} from './view/shift-vii-domain.mjs';
import {ACTIONS} from './design/shift-vii-contract.mjs';
import {OBJECTS} from './view/shift-object-contract.mjs';
import {ORIGINS,SKILLS,skillPoints} from './view/rpg-persona.mjs';
import {SHIFT_SIDE_SCENES} from './view/shift-side-scenes.mjs';
import {shiftEvidence} from './view/shift-evidence.mjs';
import {createShiftPlayableDomain,shiftPlayableOptions} from './view/shift-playable-domain.mjs';
import {shiftGoal} from './view/shift-ui.mjs';
import layout from './view/shift-vii-layout.json' with {type:'json'};
const targetIds=new Set(layout.interactions.map(a=>a.id));
assert(ACTIONS.every(a=>targetIds.has(a.target)));
const event=a=>({type:'choice',chapter:'shift-vii',target:a.target,action:a.id,...(OBJECTS[a.id]?{proof:OBJECTS[a.id].steps.map(x=>({...x}))}:['record-signal','skill-selftest'].includes(a.id)?{proof:{channel:'B',multiplier:2,confirmed:true}}:{})});
const key=s=>JSON.stringify([Object.keys(s.used).sort(),s.persona?SKILLS.map(k=>s.persona.levels[k.id]):null,s.decision,s.finished]);
const signature=s=>JSON.stringify([s.facts,s.skills,s.progress.xp,s.progress.credits,s.progress.reputation,s.eventCount]);
const path=s=>s.history.map(e=>e.action??'train:'+e.skill);
function audit(origin,presentation){
 const domain=createShiftPlayableDomain({optional:presentation});
 const first=newShiftSave(origin),initial=shiftState(first),nodes=new Map([[key(initial),{save:first,state:initial}]]),queue=[key(initial)],edges=new Map(),dead=[],invalid=[],projectedDead=[],terminals={legal:0,witness:0},actions=new Map(),orders={};let transitions=0,trainTransitions=0,duplicates=0,refusalOnly=0,roundtrips=0;
 for(let i=0;i<queue.length;i++){
  const k=queue[i],{save,state:s}=nodes.get(k);const visible=shiftPlayableOptions(s,null,{optional:presentation}),opts=visible.filter(a=>a.id!=='witness-refusal'),valid=[];
  const refusal=visible.some(a=>a.id==='witness-refusal');
  assert.deepEqual(domain.options(s),visible);assert(!shiftGoal(s,visible,Boolean(s.decision)).includes('Не найден следующий сюжетный шаг'),'visible goal dead end '+JSON.stringify(path(save)));
  if(!s.finished&&!s.decision&&s.used.accept&&(s.used.listen||s.used['service-access']||s.used['read-rule'])&&!opts.length&&!refusal)projectedDead.push(path(save));
  if(i%127===0){const data=new Map(),storage={getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v)};assert(writeShift(storage,save));const resumed=readShift(storage);assert.equal(resumed.status,'ready');assert.equal(signature(resumed.state),signature(s));roundtrips++;}
  if(s.finished){terminals[s.decision]++;continue;}
  for(const a of opts){const next=domain.append(save,event(a));if(!next){invalid.push({path:path(save),offered:a.id,evidence:shiftEvidence(s)});continue;}if(a.optional){const post=shiftState(next);assert.deepEqual(post.facts,s.facts);assert.deepEqual(post.progress,s.progress);assert.equal(post.decision,s.decision);assert.equal(post.finished,s.finished);}
   valid.push([next,a.id]);actions.set(a.id,(actions.get(a.id)??0)+1);if(!orders[a.id])orders[a.id]=path(next);}
  if(s.persona&&skillPoints(s.persona,s.progress.xp)>0)for(const skill of SKILLS){const next=domain.append(save,{type:'train',skill:skill.id});if(next){valid.push([next,'train:'+skill.id]);trainTransitions++;}}
  if(!valid.length){dead.push(path(save));if(refusal)refusalOnly++;}
  const dest=[];for(const [next,id] of valid){transitions++;const n=shiftState(next),nk=key(n);dest.push(nk);if(!nodes.has(nk)){nodes.set(nk,{save:next,state:n});queue.push(nk);}else{duplicates++;assert.equal(signature(nodes.get(nk).state),signature(n),'order-sensitive gameplay state: '+id);}}
  edges.set(k,dest);

 }
 // Reachability from every state, not just one path per ending. Reverse graph
 // proves a terminal reachable by actual accepted transitions from each node.
 const reverse=new Map();for(const [from,tos] of edges)for(const to of tos){const pred=reverse.get(to)??[];pred.push(from);reverse.set(to,pred);}
 const done=[...nodes].filter(([,n])=>n.state.finished).map(([k])=>k),seen=new Set(done);for(let i=0;i<done.length;i++)for(const p of reverse.get(done[i])??[])if(!seen.has(p)){seen.add(p);done.push(p);}
 const trapped=[...nodes.keys()].filter(k=>!seen.has(k)).map(k=>path(nodes.get(k).save));
 return {origin,presentation,states:nodes.size,transitions,trainTransitions,duplicates,terminals,roundtrips,refusalOnly,dead,projectedDead,invalid,trapped,actions:Object.fromEntries(actions),representativeOrders:orders};
}
const mode=process.env.HIVE_GRAPH_MODE==='optional'?[true]:process.env.HIVE_GRAPH_MODE==='normal'?[false]:[false,true];const origins=process.env.HIVE_GRAPH_ORIGIN?[process.env.HIVE_GRAPH_ORIGIN==='none'?null:process.env.HIVE_GRAPH_ORIGIN]:[null,...ORIGINS.map(o=>o.id)];const result=[];
for(const presentation of mode)for(const origin of origins){const a=audit(origin,presentation);console.error(JSON.stringify({origin,presentation,states:a.states,transitions:a.transitions,dead:a.dead.length,projectedDead:a.projectedDead.length,invalid:a.invalid.length,trapped:a.trapped.length}));result.push(a);}
console.log(JSON.stringify({scope:'Actual replay domain, legitimate authored action proofs, no native geometry or interaction reachability claim. The exact shared runtime option projection is exercised with optional stories off (legacy V23) and on (candidate). Every goal is generated by actual playable options. Optional scenes cannot affect facts, rewards or permissions. Memory observations affect story reactions but not available actions, XP, facts or skill gates.',targets:[...targetIds],result},null,2));
