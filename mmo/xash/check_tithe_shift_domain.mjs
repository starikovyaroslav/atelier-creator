import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import layout from './view/tithe-layout.json' with {type:'json'};
import {NativeHiveChapter} from './view/hive-native-chapter.mjs';
import {SHIFT_SAVE_KEY,shiftState} from './view/shift-vii-domain.mjs';
import {TITHE_SAVE_KEY,TITHE_ACTIONS,newTitheSave,titheState,titheAvailable,titheAppend,titheDomain,beginTitheFromShift,readTithe,writeTithe} from './view/tithe-shift-domain.mjs';
import {FREIGHT_OBJECTS,newFreightWorkbench,advanceFreightWorkbench,verifyFreightProof} from './view/tithe-freight-proof.mjs';

export const actualShift=(outcome,version='v25')=>JSON.parse(readFileSync(new URL(version==='v25'?'./art-pipeline/replay/normal-'+outcome+'-route.proof.json':'./art-pipeline/quest-expansion/shift-quest-expansion-'+outcome+'-route.proof.json',import.meta.url))).save;
export function objectProof(id,state){
 const config=FREIGHT_OBJECTS[id];if(!config)return undefined;
 let model=newFreightWorkbench(id,state),last;
 for(const {verb,field} of config.steps){last=advanceFreightWorkbench(model,verb,field,state);assert(last&&last.status!=='retry');model=last.model;}
 assert(last.status==='complete'&&verifyFreightProof(id,last.proof,state));return last.proof;
}
export function event(id,state){const a=TITHE_ACTIONS.find(a=>a.id===id);assert(a,id);const proof=objectProof(id,state);return{type:'choice',chapter:'tithe',target:a.target,action:id,...(proof===undefined?{}:{proof})};}
const apply=(save,id)=>{const n=titheAppend(save,event(id,titheState(save)));assert(n,id);return n;};
const play=(shift,ids)=>ids.reduce(apply,newTitheSave(shift));
const basis=['tithe-open','tithe-inspect-west','tithe-inspect-east'];
const documentRoute=[...basis,'tithe-reconcile'],materialRoute=[...basis,'tithe-measure','tithe-witness'];
const fullRoute=(choice)=>[...(choice==='report'?documentRoute:choice==='redistribute'?materialRoute:[...materialRoute,'tithe-reconcile']),'tithe-'+choice,'tithe-observe-allocation','tithe-observe-stock','tithe-exit'];
const rewards={report:[95,45,3,-2],redistribute:[55,45,-2,3],negotiate:[80,45,1,2]};
const dest={report:'authority-hold',redistribute:'resident-delivery',negotiate:'joint-approved'};
function memory(seed={}){const data=new Map(Object.entries(seed));return{getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k),data};}

test('strict observed V24/V25 source seed preserves actual decisions, earned progress, origin and optional knowledge without inventing legacy Arrival',()=>{
 for(const [version,outcome] of [['v24','witness'],['v24','legal'],['v24','mixed'],['v25','witness'],['v25','legal']]){
  const old=actualShift(outcome,version),source=shiftState(old),next=newTitheSave(old),s=titheState(next);
  assert.deepEqual(next.source.save,old);assert.equal(next.source.observed,true);assert.equal(next.version,2);assert.equal(s.upstream,source.decision);assert.deepEqual(s.progress,source.progress);assert.deepEqual(s.memory,source.memory);assert.deepEqual(s.persona,source.persona);assert.deepEqual(s.knownFacts,source.facts);assert.deepEqual(next.history,[]);
  assert.equal(s.stock.a17.physicalLots,1);assert.equal(s.stock.b04.physicalLots,1);
 }
 const old=actualShift('witness'),incomplete=structuredClone(old);incomplete.history.pop();assert.throws(()=>newTitheSave(incomplete),/completed/);
 const n=newTitheSave(old);n.seed.progress.xp++;assert.throws(()=>titheState(n),/differs/);
 const noObs=structuredClone(old);for(const h of noObs.history)delete h.observation;assert.throws(()=>newTitheSave(noObs),/migration/);
});
test('all six upstream/outcome combinations complete, conserve one A17/B04, use equal authored XP and no duplicate decision/reward',()=>{
 for(const upstream of ['witness','legal'])for(const choice of ['report','redistribute','negotiate']){
  const old=actualShift(upstream),seed=shiftState(old),save=play(old,fullRoute(choice)),s=titheState(save);
  assert(s.finished);assert.equal(s.upstream,upstream);assert.equal(s.decision,choice==='negotiate'?'negotiated':choice);assert.equal(s.stock.a17.destination,dest[choice]);assert.equal(s.stock.a17.physicalLots,1);assert.equal(s.stock.b04.physicalLots,1);assert.equal(s.stock.b04.destination,'filters-reserved');
  const [credit,xp,auth,res]=rewards[choice];assert.equal(s.progress.credits,seed.progress.credits+credit);assert.equal(s.progress.xp,seed.progress.xp+xp);assert.equal(s.progress.reputation.authority,Math.max(-10,Math.min(10,seed.progress.reputation.authority+auth)));assert.equal(s.progress.reputation.residents,Math.max(-10,Math.min(10,seed.progress.reputation.residents+res)));
  for(const [k,v] of Object.entries(seed.items))assert.equal(s.progress.items[k],v);
  assert.deepEqual(titheAvailable(s),[]);assert.equal(titheAppend(save,event('tithe-report',s)),null);assert.deepEqual(titheState(JSON.parse(JSON.stringify(save))),s);
 }
});
test('no specialist required; both cargo orders and independent evidence routes work',()=>{
 const old=actualShift('legal','v24');
 const a=play(old,['tithe-open','tithe-inspect-west','tithe-inspect-east','tithe-reconcile']),b=play(old,['tithe-open','tithe-inspect-east','tithe-inspect-west','tithe-reconcile']);
 assert.equal(titheState(a).persona,null);assert.deepEqual(titheState(a).progress,titheState(b).progress);assert(titheAvailable(titheState(a)).some(x=>x.id==='tithe-report'));assert(!titheAvailable(titheState(a)).some(x=>x.id==='tithe-negotiate'));
 const material=play(old,materialRoute);assert(titheAvailable(titheState(material)).some(x=>x.id==='tithe-redistribute'));assert(!titheAvailable(titheState(material)).some(x=>x.id==='tithe-report'));
});
test('wrong object order/target, false measurement, fabricated ledger and missing outcome observation are rejected',()=>{
 const old=actualShift('witness');let save=newTitheSave(old),s=titheState(save);assert.equal(titheAppend(save,{...event('tithe-open',s),target:'ledger'}),null);
 assert.equal(titheAppend(save,{type:'choice',chapter:'tithe',target:'mara',action:'tithe-open'}),null);const wb=newFreightWorkbench('tithe-open',s),retry=advanceFreightWorkbench(wb,'take','invoice',s);assert.equal(retry.status,'retry');assert.equal(retry.model,wb);
 save=basis.reduce(apply,save);s=titheState(save);const bad=event('tithe-measure',s);bad.proof.reading.lotCount=2;assert.equal(titheAppend(save,bad),null);
 const ledger=event('tithe-reconcile',s);ledger.proof.steps.at(-2).field='b04-reference';assert.equal(titheAppend(save,ledger),null);
 assert.equal(titheAppend(save,event('tithe-report',s)),null);assert.equal(titheAppend(save,event('tithe-exit',s)),null);
 const accepted=apply(save,'tithe-reconcile'),decided=apply(accepted,'tithe-report'),d=titheState(decided);const wrong=event('tithe-observe-allocation',d);wrong.proof.reading.a17='resident-delivery';assert.equal(titheAppend(decided,wrong),null);assert.equal(titheAppend(decided,event('tithe-exit',d)),null);
 assert.equal(titheAppend(decided,event('tithe-report',d)),null);assert.equal(titheAppend(decided,event('tithe-redistribute',d)),null);
 const observed=apply(decided,'tithe-observe-allocation');assert.equal(titheAppend(observed,event('tithe-observe-allocation',titheState(observed))),null);assert.equal(titheAppend(observed,event('tithe-exit',titheState(observed))),null);assert(apply(apply(observed,'tithe-observe-stock'),'tithe-exit'));assert(apply(apply(apply(decided,'tithe-observe-stock'),'tithe-observe-allocation'),'tithe-exit'));
});
test('earned specialist shortcut still requires verified measurement; alternatives cannot give duplicate measurement or award',()=>{
 const old=actualShift('legal'),seed=shiftState(old),save=play(old,basis),s=titheState(save);assert.equal(s.persona.levels.technique,2);assert(titheAvailable(s).some(a=>a.id==='tithe-measure-assisted'));
 const bad=event('tithe-measure-assisted',s);bad.proof.steps.pop();assert.equal(titheAppend(save,bad),null);
 const assisted=apply(save,'tithe-measure-assisted'),n=titheState(assisted);assert.equal(n.progress.items.titheMeasurement,1);assert.equal(n.progress.xp,seed.progress.xp);assert.equal(n.progress.credits,seed.progress.credits);
 assert(!titheAvailable(n).some(a=>a.id==='tithe-measure'));assert.equal(titheAppend(assisted,event('tithe-measure',n)),null);
 const protocol=titheAppend(assisted,{type:'train',skill:'protocol'});assert(protocol);const learned=titheState(protocol);assert(learned.persona.levels.protocol>=2);assert(titheAvailable(learned).some(a=>a.id==='tithe-reconcile-assisted'));
 const proof=apply(protocol,'tithe-reconcile-assisted');assert(!titheAvailable(titheState(proof)).some(a=>a.id==='tithe-reconcile'));
});
test('continuation starts once from exact completed save, conflicts require confirmation and preserve prior campaign, legacy and Shift keys',()=>{
 const witness=actualShift('witness'),legal=actualShift('legal'),oldShift=JSON.stringify(witness),legacy='legacy bytes unchanged',storage=memory({[SHIFT_SAVE_KEY]:oldShift,'hive.production.v1':legacy});
 const started=beginTitheFromShift(storage,witness);assert.equal(started.status,'ready');
 const partial=apply(started.save,'tithe-open');assert(writeTithe(storage,partial));const active=storage.getItem(TITHE_SAVE_KEY);
 assert.deepEqual(beginTitheFromShift(storage,witness).save,partial);assert.equal(storage.getItem(TITHE_SAVE_KEY),active);
 assert.deepEqual(beginTitheFromShift(storage,legal),{status:'conflict'});assert.equal(storage.getItem(TITHE_SAVE_KEY),active);
 const alt=beginTitheFromShift(storage,legal,{confirmed:true,now:7});assert.equal(alt.state.upstream,'legal');assert.deepEqual(alt.save.history,[]);
 assert.equal(storage.getItem(TITHE_SAVE_KEY+'.backup.7'),active);assert.equal(storage.getItem(SHIFT_SAVE_KEY),oldShift);assert.equal(storage.getItem('hive.production.v1'),legacy);assert(readTithe(storage).status==='ready');
});
function at(w,id,now,{floor=null,yaw=90}={}){const t=w.positions[id];w.observe('HIVE_NATIVE_POSE '+[t.x*36,-(t.z+1.6)*36,((floor??t.y)+1)*36,0,yaw,28,1].join(' '),now);}
function interact(w,id,now,clear=1){at(w,id,now);const req=w.request(now+1);assert(req,id);return w.observe('HIVE_NATIVE_TRACE '+req.token+' '+clear+' 0 0',now+2);}
test('new domain reuses existing actual targets and native trace adapter rejects wrong floor, obstruction, absent proof and invalid decision (offline native-format fixture)',()=>{
 const storage=memory(),w=new NativeHiveChapter(layout,newTitheSave(actualShift('witness')),{storage,domain:titheDomain});
 assert(TITHE_ACTIONS.every(a=>layout.interactions.some(t=>t.id===a.target)));
 assert.equal(w.answer('tithe-open'),false);at(w,'mara',100,{floor:3});assert.equal(w.request(101),null);assert.equal(interact(w,'mara',200,.25),false);
 assert(interact(w,'mara',300));assert.equal(w.answer('tithe-open'),false);assert(w.answer('tithe-open',objectProof('tithe-open',w.state)));assert.equal(w.state.progress.items.titheInvoice,1);
 assert(interact(w,'cargo-west',400));assert.equal(w.answer('tithe-inspect-east',objectProof('tithe-inspect-east',w.state)),false);assert(w.answer('tithe-inspect-west',objectProof('tithe-inspect-west',w.state)));
 assert(interact(w,'cargo-east',500));assert(w.answer('tithe-inspect-east',objectProof('tithe-inspect-east',w.state)));
 assert(interact(w,'ledger',600));assert.equal(w.answer('tithe-report'),false);assert(w.answer('tithe-reconcile',objectProof('tithe-reconcile',w.state)));
 assert(interact(w,'ledger',700));assert(w.answer('tithe-report'));assert.equal(w.state.stock.a17.destination,'authority-hold');
 at(w,'freight-lift',750);assert.equal(w.request(751),null);
 assert(interact(w,'ledger',800));assert(w.answer('tithe-observe-allocation',objectProof('tithe-observe-allocation',w.state)));
 at(w,'freight-lift',850);assert.equal(w.request(851),null);assert(interact(w,'cargo-west',870));assert(w.answer('tithe-observe-stock',objectProof('tithe-observe-stock',w.state)));
 assert(interact(w,'freight-lift',900));assert(w.answer('tithe-exit'));assert(w.state.finished);assert.deepEqual(readTithe(storage).save,w.save);
});
test('storage quota at native adapter never awards or accepts the action',()=>{
 const w=new NativeHiveChapter(layout,newTitheSave(actualShift('witness')),{domain:titheDomain,storage:{setItem(){throw Error('quota')}}});
 assert(interact(w,'mara',1000));assert.equal(w.answer('tithe-open',objectProof('tithe-open',w.state)),false);assert.equal(w.state.progress.items.titheInvoice,undefined);assert.equal(w.save.history.length,0);
});
