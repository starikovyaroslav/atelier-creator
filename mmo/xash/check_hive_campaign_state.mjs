import {test} from 'node:test';
import assert from 'node:assert/strict';
import {campaignFromArrival,campaignState,campaignAppend,availableActions,readHiveCampaign,writeHiveCampaign,HIVE_CAMPAIGN_KEY} from './view/hive-campaign-state.mjs';
import {freshPersona} from './view/rpg-persona.mjs';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
const prologue={version:4,worldId:'hive',zoneId:'atrium-vii',player:{name:'Странник',appearance:CAMPAIGN_DEFAULT,persona:freshPersona('mechanic')},progress:{stage:'complete',items:{permit:1,sealEvidence:1,auditReceipt:1,rationReceipt:1},awards:{permit:true},credits:50,xp:25,reputation:{authority:2,residents:0},decision:'legal',checkpoint:'service-passage',completed:true,legacyPermit:false,legacyRation:false,skillUses:{}}};
function action(save,id,target){const st=campaignState(save),next=campaignAppend(save,{type:'choice',chapter:st.chapter,target,action:id});assert(next,id);return next;}
test('every ending has a connected, complete story path and no duplicate rewards',()=>{
 for(const tithe of ['report','bargain','mercy'])for(const vox of ['official','truth'])for(const ending of ['order','compromise','residents']){
  let s=campaignFromArrival(prologue);assert.equal(campaignState(s).progress.credits,50);
  assert.equal(campaignAppend(s,{type:'choice',chapter:'tithe',target:'ledger',action:'tithe-'+tithe}),null);
  for(const [id,t] of [['open-tithe','mara'],['inspect-west','cargo-west'],['inspect-east','cargo-east'],['hear-sari','sari'],['tithe-'+tithe,'ledger'],['tithe-depart','freight-lift']])s=action(s,id,t);
  assert.equal(campaignState(s).chapter,'vox');assert.equal(campaignAppend(s,{type:'choice',chapter:'tithe',target:'ledger',action:'tithe-'+tithe}),null);
  for(const [id,t] of [['open-vox','sigma'],['diagnose-vox','diagnostic'],['take-module','reserve'],['repair-vox','distribution'],['check-signal','relay'],['vox-'+vox,'report'],['vox-depart','freight-lift']])s=action(s,id,t);
  assert(!campaignState(s).progress.items.fuse);assert.equal(campaignState(s).progress.items.signal,1);
  for(const [id,t] of [['review-records','docket'],['hear-prefect','raven'],['hear-residents','ivo'],['check-stock','allocation'],['verdict-'+ending,'council'],['verdict-depart','threshold'],['visit-epilogue','square'],['epilogue-reaction','ivo'],['finish','vista']])s=action(s,id,t);
  const st=campaignState(s);assert(st.finished);assert.deepEqual(st.decisions,{arrival:'legal',tithe,vox,verdict:ending});assert.equal(st.progress.xp,185);assert.equal(availableActions(st).length,0);
  assert.equal(campaignAppend(s,{type:'train',skill:'communication'}),null);
 }
});
test('invalid/incomplete and cross-world saves fail, stored history cannot be reordered',()=>{
 assert.throws(()=>campaignFromArrival({...prologue,progress:{...prologue.progress,stage:'permit'}}));
 const s=campaignFromArrival(prologue),a=action(s,'open-tithe','mara'),b=action(a,'inspect-west','cargo-west');
 assert.throws(()=>campaignState({...b,worldId:'arrakis'}));
 assert.throws(()=>campaignState({...b,history:[...b.history].reverse()}));
 const m=new Map(),storage={setItem:(k,v)=>m.set(k,v),getItem:k=>m.get(k)};
 assert(writeHiveCampaign(storage,b));assert.equal(readHiveCampaign(storage).state.progress.items.cargoWest,1);assert.equal(m.size,1);assert(m.has(HIVE_CAMPAIGN_KEY));
});
test('later skills unlock evidence and bounded optional rewards without blocking ordinary paths',()=>{
 let s=campaignFromArrival(prologue);s=action(s,'open-tithe','mara');s=action(s,'inspect-west','cargo-west');s=action(s,'inspect-east','cargo-east');
 const ids=()=>availableActions(campaignState(s)).map(a=>a.id);
 assert(ids().includes('tithe-weigh'));assert(!ids().includes('tithe-cross-check'));
 s=action(s,'tithe-weigh','cargo-east');assert.equal(campaignState(s).progress.credits,65);assert.equal(campaignState(s).progress.xp,35);
 assert.equal(campaignAppend(s,{type:'choice',chapter:'tithe',target:'cargo-east',action:'tithe-weigh'}),null);
 s=campaignAppend(s,{type:'train',skill:'protocol'});assert(s);assert(ids().includes('tithe-cross-check'));s=action(s,'tithe-cross-check','ledger');assert.equal(campaignState(s).progress.credits,75);
 s=action(s,'tithe-report','ledger');s=action(s,'tithe-depart','freight-lift');assert.equal(campaignState(s).chapter,'vox');
});
