import assert from 'node:assert/strict';
import {test} from 'node:test';
import {CampaignWorld,CampaignSocket,readCampaignSave,SAVE_KEY} from './view/campaign.mjs';
import {TARGETS,SEAL_CASE,CARGO_CASES,REPAIR_CASE,validateCampaignContent} from './view/campaign-content.mjs';
import {HiveSession} from './view/session.mjs';
class MemoryStorage{items=new Map();getItem(k){return this.items.get(k)??null;}setItem(k,v){this.items.set(k,v);}removeItem(k){this.items.delete(k);}}
const init=(storage=new MemoryStorage(),resume=false,head='felinid')=>{const packets=[];const core=new CampaignWorld(p=>packets.push(p),{storage});core.receive({type:'join',name:'Пилигрим',appearance:{head,height:168},resume});return {core,storage,packets};};
function axis(core,key,target){
 const p=core.player;
 for(let i=0;i<800&&Math.abs(p[key]-target)>.4;i++){
  const direction=Math.sign(target-p[key]);core.receive({type:'move',dx:key==='x'?direction:0,dz:key==='z'?direction:0,run:true});core.tick();
 }
 core.receive({type:'move',dx:0,dz:0});core.tick();
 assert.ok(Math.abs(p[key]-target)<=.4,'blocked route '+key+':'+target+' at '+JSON.stringify(p));
}
function walk(core,t){axis(core,'x',0);axis(core,'z',t.z);axis(core,'x',t.x);assert.ok(Math.hypot(core.player.x-t.x,core.player.z-t.z)<t.range);}
function action(core,target,answer){
 walk(core,TARGETS[target]);core.receive({type:'quest',target});
 if(answer!==undefined){assert.ok(core.modal);core.receive({type:'campaign-answer',answer});assert.equal(core.modal,null,'modal should close on correct answer');}
}
function launch(core){
 action(core,'arrival');assert.equal(core.canOccupy(0,-20),false);
 walk(core,TARGETS.seal);core.receive({type:'quest',target:'seal'});assert.ok(core.modal);
 core.receive({type:'campaign-answer',answer:'s-wrong'});assert.equal(core.stage,'seal');
 core.receive({type:'campaign-close'});assert.equal(core.stage,'seal');
 action(core,'seal',SEAL_CASE.correct);action(core,'permit-report');
 assert.equal(core.canOccupy(0,-20),true);assert.equal(core.progress.items.permit,1);
 action(core,'tithe-order');
}
test('content references and original solo compatibility',()=>assert.equal(validateCampaignContent(),true));
for(const [choice,report,credits] of [['report','official',295],['bargain','truth',295],['mercy','truth',275]])test('complete episode with '+choice+' / '+report,()=>{
 let {core,storage,packets}=init(new MemoryStorage(),false,choice==='report'?'human':choice==='bargain'?'robot':'felinid');
 assert.equal(core.dialogue('merchant').ok,false);
 core.receive({type:'quest',target:'repair'});assert.equal(core.stage,'arrival');
 launch(core);
 // Both orders must be legal; reload between the two cargo interactions.
 const order=choice==='mercy'?['cargo-east','cargo-west']:['cargo-west','cargo-east'];
 action(core,order[0],CARGO_CASES[order[0]].correct);assert.equal(core.stage,'cargo');
 assert.equal(readCampaignSave(storage).status,'ready');
 core=init(storage,true).core;assert.equal(core.progress.items.permit,1);assert.equal(core.stage,'cargo');
 const old=core.progress.credits;core.receive({type:'quest',target:order[0]});assert.equal(core.progress.credits,old);
 action(core,order[1],CARGO_CASES[order[1]].correct);assert.equal(core.stage,'tithe-decision');
 action(core,'tithe-decision',choice);assert.equal(core.progress.decisions.tithe,choice);
 action(core,'vox-order');action(core,'diagnose');assert.equal(core.canOccupy(0,-33),false);
 action(core,'fuse');assert.equal(core.canOccupy(0,-33),true);
 walk(core,TARGETS.repair);core.receive({type:'quest',target:'repair'});
 core.receive({type:'campaign-answer',answer:['power','reset','voice']});assert.equal(core.stage,'repair');
 action(core,'repair',REPAIR_CASE.correct);assert.equal(core.progress.flags.power,true);assert.equal(core.progress.items.fuse,undefined);
 action(core,'signal');assert.equal(core.progress.flags.signal,true);action(core,'final-report',report);
 assert.equal(core.stage,null);assert.equal(core.progress.credits,credits);assert.equal(core.progress.xp,145);assert.equal(core.snapshot().completed,3);
 const save=readCampaignSave(storage);assert.equal(save.status,'ready');const restored=init(storage,true).core;
 assert.equal(restored.stage,null);assert.equal(restored.progress.credits,credits);
 restored.receive({type:'quest',target:'final-report'});assert.equal(restored.progress.credits,credits);
 assert.ok(packets.some(p=>p.type==='npcs'&&p.npcs.length===9));
});
test('save validates corruption and modal rejects travel',()=>{
 const {core,storage}=init();action(core,'arrival');walk(core,TARGETS.seal);core.receive({type:'quest',target:'seal'});
 const z=core.player.z;core.receive({type:'move',dx:0,dz:-1,run:true});for(let i=0;i<10;i++)core.tick();assert.equal(core.player.z,z);
 core.receive({type:'campaign-close'});storage.setItem(SAVE_KEY,'broken');assert.equal(readCampaignSave(storage).status,'invalid');
 const next=init(storage,true).core;assert.equal(next.player,null);
});
test('campaign socket uses existing session contract without network',async()=>{
 const s=new HiveSession({url:'local://campaign',WebSocketImpl:CampaignSocket});
 try{s.join({name:'Тест',appearance:{head:'human'}});await new Promise(r=>setTimeout(r,120));assert.equal(s.id,'solo');assert.equal(s.target.id,'arrival');assert.equal(s.npcs.length,9);}
 finally{s.close();}
});
test('optional sector events and reputation cannot be farmed',()=>{
 const {core,storage}=init();action(core,'arrival');
 const guard={x:3,z:-12,range:2.8};walk(core,guard);
 const before=core.progress.reputation.authority;
 const result=core.dialogue('guard','ledger');assert.equal(result.ok,true);
 assert.equal(core.progress.reputation.authority,before+1);assert.equal(core.progress.events.ledger,true);
 assert.equal(core.dialogue('guard','ledger').ok,false);assert.equal(core.progress.reputation.authority,before+1);
 const restored=init(storage,true).core;assert.equal(restored.progress.events.ledger,true);
});
test('market/worker side scenes and their outcomes are single-use',()=>{
 const {core}=init();launch(core);action(core,'cargo-west',CARGO_CASES['cargo-west'].correct);action(core,'cargo-east',CARGO_CASES['cargo-east'].correct);
 action(core,'tithe-decision','mercy');walk(core,{x:-6,z:13,range:2.8});
 let before=core.progress.reputation.residents;assert.equal(core.dialogue('merchant','market').ok,true);assert.equal(core.progress.reputation.residents,before+1);
 assert.equal(core.dialogue('merchant','market').ok,false);assert.equal(core.progress.reputation.residents,before+1);
 action(core,'vox-order');action(core,'diagnose');action(core,'fuse');action(core,'repair',REPAIR_CASE.correct);
 walk(core,{x:3,z:-34,range:2.8});before=core.progress.reputation.residents;
 assert.equal(core.dialogue('worker','worker').ok,true);assert.equal(core.progress.reputation.residents,before+1);assert.equal(core.dialogue('worker','worker').ok,false);
});
