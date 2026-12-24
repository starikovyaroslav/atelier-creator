// Actual typed Tithe replay-domain reachability with historical V24/V25
// accepted native Shift receipts. Not an engine/physics acceptance claim.
// Skill training variants are tested separately by check_tithe_shift_domain.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {TITHE_ACTIONS,newTitheSave,titheState,titheAvailable,titheAppend} from './view/tithe-shift-domain.mjs';
import {FREIGHT_OBJECTS,newFreightWorkbench,advanceFreightWorkbench} from './view/tithe-freight-proof.mjs';
import layout from './view/tithe-layout.json' with {type:'json'};
const targets=new Set(layout.interactions.map(a=>a.id));assert(TITHE_ACTIONS.every(a=>targets.has(a.target)));
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const key=s=>JSON.stringify([Object.keys(s.used).sort(),s.decision,s.finished]);
function actionEvent(a,s){
 let proof;const c=FREIGHT_OBJECTS[a.id];if(c){let model=newFreightWorkbench(a.id,s),last;for(const {verb,field} of c.steps){last=advanceFreightWorkbench(model,verb,field,s);assert(last&&last.status!=='retry');model=last.model;}assert(last.status==='complete');proof=last.proof;}
 return{type:'choice',chapter:'tithe',target:a.target,action:a.id,...(proof===undefined?{}:{proof})};
}
function audit(source){
 const initial=newTitheSave(source),s=titheState(initial),start=key(s),nodes=new Map([[start,{save:initial,state:s}]]),queue=[start],edges=new Map(),dead=[],invalid=[],ends={},terminal=[],actions={};let transitions=0,duplicates=0,roundtrips=0;
 for(let i=0;i<queue.length;i++){
  const k=queue[i],{save,state}=nodes.get(k);assert.equal(state.stock.a17.physicalLots,1);assert.equal(state.stock.b04.physicalLots,1);assert.equal(state.stock.b04.destination,'filters-reserved');
  const next=[];const opts=titheAvailable(state);
  if(i%17===0){assert.deepEqual(titheState(JSON.parse(JSON.stringify(save))),state);roundtrips++;}
  if(state.finished){terminal.push(k);ends[state.decision]=(ends[state.decision]??0)+1;assert.equal(opts.length,0);continue;}
  for(const a of opts){const candidate=titheAppend(save,actionEvent(a,state));if(!candidate){invalid.push({history:save.history.map(h=>h.action),action:a.id});continue;}const after=titheState(candidate),nk=key(after);transitions++;actions[a.id]=(actions[a.id]??0)+1;next.push(nk);
   if(!nodes.has(nk)){nodes.set(nk,{save:candidate,state:after});queue.push(nk);}else{duplicates++;const prev=nodes.get(nk).state;assert.deepEqual(prev.progress,after.progress);assert.deepEqual(prev.stock,after.stock);assert.deepEqual(prev.persona,after.persona);}
  }
  if(!next.length)dead.push(save.history.map(h=>h.action));
  edges.set(k,next);
 }
 const reverse=new Map();for(const [from,tos] of edges)for(const to of tos){const pred=reverse.get(to)??[];pred.push(from);reverse.set(to,pred);}
 const seen=new Set(terminal);for(let i=0;i<terminal.length;i++)for(const p of reverse.get(terminal[i])??[])if(!seen.has(p)){seen.add(p);terminal.push(p);}
 const trapped=queue.filter(k=>!seen.has(k)).map(k=>nodes.get(k).save.history.map(h=>h.action));
 assert.deepEqual(dead,[]);assert.deepEqual(invalid,[]);assert.deepEqual(trapped,[]);assert.deepEqual(Object.keys(ends).sort(),['negotiated','redistribute','report']);
 return{upstream:s.upstream,origin:s.persona?.origin??null,states:nodes.size,transitions,duplicates,roundtrips,terminalOutcomes:ends,dead,invalid,trapped,actions};
}
const rows=[];
for(const [folder,prefix,outcomes] of [['quest-expansion','shift-quest-expansion',['witness','legal','mixed']],['replay','normal',['witness','legal']]])for(const outcome of outcomes){
 const rel='./art-pipeline/'+folder+'/'+prefix+'-'+outcome+'-route.proof.json',bytes=readFileSync(new URL(rel,import.meta.url)),r=JSON.parse(bytes);assert.equal(r.status,'pass');rows.push({source:rel,sourceSha256:sha(bytes),...audit(r.save)});
}
console.log(JSON.stringify({status:'pass',scope:'Actual typed replay domain and exact five genuine prior native completed receipts, both Shift outcomes and both authored origin/no-origin classes. Tests all available choice orders and proof transitions; training variants separately tested. No actual Tithe map, prop, measurement or browser gameplay claim.',targets:[...targets],rows},null,2));
