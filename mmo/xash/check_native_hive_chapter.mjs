import {test} from 'node:test';
import assert from 'node:assert/strict';
import layout from './view/tithe-layout.json' with {type:'json'};
import {NativeHiveChapter} from './view/hive-native-chapter.mjs';
import {campaignFromArrival} from './view/hive-campaign-state.mjs';
import {freshPersona} from './view/rpg-persona.mjs';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
const prologue={version:4,worldId:'hive',zoneId:'atrium-vii',player:{name:'Пилигрим',appearance:CAMPAIGN_DEFAULT,persona:freshPersona('clerk')},progress:{stage:'complete',items:{permit:1,testimony:1,auditReceipt:1,rationReceipt:1},awards:{permit:true},credits:40,xp:25,reputation:{authority:0,residents:2},decision:'witness',checkpoint:'service-passage',completed:true,legacyPermit:false,legacyRation:false,skillUses:{}}};
function at(w,id,now,{floor=null,yaw=90}={}){
 const t=w.positions[id];w.observe('HIVE_NATIVE_POSE '+[t.x*36,-(t.z+1.6)*36,((floor??t.y)+1)*36,0,yaw,28,1].join(' '),now);
}
function interact(w,id,now,clear=1){at(w,id,now);const req=w.request(now+1);assert(req,id);return w.observe('HIVE_NATIVE_TRACE '+req.token+' '+clear+' 0 0',now+2);}
test('tithe choices require actual native-format trace and valid physical action order',()=>{
 const events=[],s=campaignFromArrival(prologue),w=new NativeHiveChapter(layout,s,{emit:e=>events.push(e)});
 assert.equal(w.answer('open-tithe'),false);
 at(w,'mara',100,{floor:3});assert.equal(w.request(101),null);
 assert.equal(interact(w,'mara',200,.25),false);assert.equal(w.answer('open-tithe'),false);
 assert(interact(w,'mara',300));assert.equal(events.at(-1).target,'mara');assert.equal(w.answer('tithe-report'),false);assert(w.answer('open-tithe'));
 assert.equal(w.state.progress.items.invoice,1);assert(interact(w,'cargo-west',400));assert(w.answer('inspect-west'));assert(interact(w,'cargo-east',500));assert(w.answer('inspect-east'));
 assert(interact(w,'ledger',600));assert.equal(w.answer('tithe-bargain'),false);w.close();
 assert(interact(w,'sari',700));assert(w.answer('hear-sari'));assert(interact(w,'ledger',800));assert(w.answer('tithe-bargain'));
 assert.equal(w.state.decisions.tithe,'bargain');assert.equal(w.state.progress.credits,120);assert.equal(w.answer('tithe-bargain'),false);
 assert(interact(w,'freight-lift',900));assert(w.answer('tithe-depart'));assert.equal(events.at(-1).transition,'vox');
});
test('storage failure never changes money or transition',()=>{
 const w=new NativeHiveChapter(layout,campaignFromArrival(prologue),{storage:{setItem(){throw Error('quota');}}});
 assert(interact(w,'mara',100));assert.equal(w.answer('open-tithe'),false);assert.equal(w.state.progress.items.invoice,undefined);
});
