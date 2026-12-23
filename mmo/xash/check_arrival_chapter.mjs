import test from 'node:test';
import assert from 'node:assert/strict';
import {ArrivalChapter,ARRIVAL_SAVE_KEY,readArrivalSave} from './view/arrival-chapter.mjs';
import {ARRIVAL_TARGETS as TARGETS} from './view/arrival-content.mjs';
const storage=()=>{const map=new Map();return{getItem:k=>map.get(k)??null,setItem:(k,v)=>map.set(k,v),map};};
function at(world,id,time,{floor=TARGETS[id].y,dx=0,dz=1.5,pitch=16,yaw=90}={}){
 const t=TARGETS[id];world.observeEngineLine('HIVE_NATIVE_POSE '+[(t.x+dx)*36,-(t.z+dz)*36,(floor+1)*36,pitch,yaw,28,1].join(' '),time);
}
function interact(world,id,time,{fraction=1,solid=0}={}){
 at(world,id,time);const request=world.requestInteraction(time+1);assert.ok(request,id);assert.equal(world.pending.target.id,id);
 const accepted=world.observeEngineLine('HIVE_NATIVE_TRACE '+request.token+' '+fraction+' 0 '+solid,time+2);return accepted;
}
for(const approach of ['legal','witness'])test('complete native arrival with '+approach+', visible effect and checkpoint',()=>{
 const events=[],s=storage(),world=new ArrivalChapter(e=>events.push(e),{storage:s});
 assert.ok(world.join({name:'Пилигрим'}));assert.equal(world.progress.stage,'arrival');
 assert.equal(interact(world,'clerk',100),true);assert.equal(world.answer('accept'),true);assert.equal(world.progress.stage,'investigate');
 assert.ok(world.progress.items.entrySlip);
 if(approach==='legal'){
  assert.equal(interact(world,'terminal',200),true);assert.equal(world.answer('s-wrong'),false);assert.equal(world.modal.id,'terminal');
  assert.equal(world.answer('s-valid'),true);
 }else{
  assert.equal(interact(world,'worker',200),true);assert.equal(world.answer('listen'),true);
 }
 assert.equal(interact(world,'clerk',280),true);assert.equal(world.answer(approach),false,'audit is independently required');world.close();
 at(world,'engineer',290,{floor:4.5});assert.equal(world.requestInteraction(291),null,'cannot inspect upper deck from below');
 assert.equal(interact(world,'engineer',300),true);const rem=events.at(-1);assert.equal(rem.title,'Архивный механик Рем');assert.equal(world.answer('audit-drift'),false);assert.equal(world.answer('brief'),true);assert.equal(world.progress.items.auditReceipt,undefined);
 assert.equal(interact(world,'archive',310),true);assert.equal(events.at(-1).audit.index,0);assert.equal(world.answer('audit-drift'),false,'cannot skip archive steps');assert.equal(world.answer('row-registry'),false);assert.equal(world.answer('row-counter'),true);assert.equal(events.at(-1).audit.index,1);assert.equal(world.answer('late'),false);assert.equal(world.answer('on-time'),true);assert.equal(events.at(-1).audit.index,2);assert.equal(world.answer('audit-late'),false);assert.equal(world.progress.items.auditReceipt,undefined);assert.equal(world.answer('audit-drift'),true);assert.equal(world.progress.items.auditReceipt,1);
 assert.equal(interact(world,'archive',325),true);assert.equal(world.answer('archive-close'),true);assert.equal(world.progress.items.auditReceipt,1);
 assert.equal(interact(world,'clerk',350),true);
 const blocked=approach==='legal'?'witness':'legal';assert.equal(world.answer(blocked),false);
 assert.equal(world.answer(approach),true);assert.equal(world.progress.stage,'permit');assert.equal(world.progress.items.permit,1);assert.ok(!world.progress.items.entrySlip);
 const reward=world.progress.credits;assert.equal(world.answer(approach),false);assert.equal(world.progress.credits,reward);
 assert.equal(events.filter(e=>e.type==='arrival-native-effect').length,1);assert.equal(world.snapshot().flags.workerAdmitted,approach==='witness');
 assert.equal(interact(world,'exit',400),true);assert.match(events.at(-1).title,approach==='witness'?/исправленная/:/стандартный/);assert.equal(world.answer('leave'),true);assert.equal(world.progress.stage,'complete');
 assert.equal(readArrivalSave(s).status,'ready');
 const reloadEvents=[],again=new ArrivalChapter(e=>reloadEvents.push(e),{storage:s});assert.ok(again.join({resume:true}));assert.equal(again.progress.decision,approach);assert.equal(again.progress.credits,reward);assert.equal(again.progress.completed,true);assert.ok(reloadEvents.some(e=>e.type==='arrival-native-effect'&&e.restore));
});
test('blocked, wrong token, stale, different floor or behind target cannot advance',()=>{
 const world=new ArrivalChapter(()=>{}, {storage:storage()});world.join({});
 assert.equal(interact(world,'clerk',100,{fraction:.2}),false);assert.equal(world.modal,null);assert.equal(world.answer('accept'),false);
 at(world,'clerk',200,{floor:0});assert.equal(world.requestInteraction(201),null);
 at(world,'clerk',300,{yaw:-90});assert.equal(world.requestInteraction(301),null);
 at(world,'clerk',400);assert.equal(world.requestInteraction(900),null);
 at(world,'clerk',1000);const req=world.requestInteraction(1001);assert.ok(req);assert.equal(world.observeEngineLine('HIVE_NATIVE_TRACE 99999 1.0000 0 0',1002),false);assert.equal(world.progress.stage,'arrival');
 at(world,'clerk',1100);const stale=world.requestInteraction(1101);assert.ok(stale);assert.equal(world.observeEngineLine('HIVE_NATIVE_TRACE '+stale.token+' 1.0000 0 0',1700),false);
 assert.equal(interact(world,'clerk',2000),true);at(world,'worker',2100);assert.equal(world.modal,null);assert.equal(world.answer('accept'),false);
});
test('corrupt or cross-world saves fail closed and legacy keys untouched',()=>{
 const s=storage(),world=new ArrivalChapter(()=>{}, {storage:s});world.join({});
 const old=s.getItem(ARRIVAL_SAVE_KEY);const data=JSON.parse(old);data.worldId='arrakis';s.setItem(ARRIVAL_SAVE_KEY,JSON.stringify(data));assert.equal(readArrivalSave(s).status,'invalid');
 data.worldId='hive';data.progress.credits=999;s.setItem(ARRIVAL_SAVE_KEY,JSON.stringify(data));assert.equal(readArrivalSave(s).status,'invalid');
 assert.equal(s.getItem('hive.campaign.v1'),null);
});

test('v1 investigation and admitted saves migrate without deleting evidence or duplicating awards',()=>{
 const s=storage(),world=new ArrivalChapter(()=>{},{storage:s});world.join({});
 const makeOld=progress=>{const a=JSON.parse(s.getItem(ARRIVAL_SAVE_KEY));a.version=1;a.progress=progress;s.setItem(ARRIVAL_SAVE_KEY,JSON.stringify(a));};
 makeOld({stage:'investigate',items:{entrySlip:1,testimony:1},reputation:{authority:0,residents:0},awards:{},decision:null,credits:0,xp:0,checkpoint:'arrival-landing',completed:false});
 const i=new ArrivalChapter(()=>{},{storage:s});assert.ok(i.join({resume:true}));assert.equal(i.progress.items.testimony,1);assert.equal(i.progress.legacyPermit,false);assert.equal(i.progress.items.auditReceipt,undefined);assert.equal(JSON.parse(s.getItem(ARRIVAL_SAVE_KEY)).version,2);
 makeOld({stage:'complete',items:{permit:1,sealEvidence:1},reputation:{authority:2,residents:0},awards:{permit:true},decision:'legal',credits:50,xp:25,checkpoint:'service-passage',completed:true});
 const events=[],c=new ArrivalChapter(e=>events.push(e),{storage:s});assert.ok(c.join({resume:true}));assert.equal(c.progress.legacyPermit,true);assert.equal(c.progress.completed,true);assert.equal(c.progress.credits,50);assert.equal(c.progress.items.auditReceipt,undefined);assert.ok(events.some(e=>e.restore));assert.equal(readArrivalSave(s).status,'ready');
});

test('archive must be traced at correct deck and incomplete review resets without reward',()=>{
 const s=storage(),world=new ArrivalChapter(()=>{},{storage:s});world.join({});interact(world,'clerk',100);world.answer('accept');
 at(world,'archive',200,{floor:4.5});assert.equal(world.requestInteraction(201),null);
 assert.equal(interact(world,'archive',250,{fraction:.4}),false);assert.equal(world.progress.items.auditReceipt,undefined);
 assert.equal(interact(world,'archive',300),true);world.answer('row-counter');world.close();assert.equal(interact(world,'archive',400),true);assert.equal(world.modal.auditStep,0);assert.equal(world.answer('audit-drift'),false);assert.equal(readArrivalSave(s).save.progress.items.auditReceipt,undefined);
});
