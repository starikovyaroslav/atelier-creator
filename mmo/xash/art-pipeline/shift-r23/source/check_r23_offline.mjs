import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import * as old from '../hive-r22-signal/work/source/mmo/xash/view/shift-vii-domain.mjs';
import * as next from './work/source/mmo/xash/view/shift-vii-domain.mjs';
import {shiftPlayableOptions} from './work/source/mmo/xash/view/shift-playable-domain.mjs';
import {collectShiftObservation} from './work/source/mmo/xash/view/shift-actor-memory.mjs';
import {ShiftNpcBrain,SHIFT_ART_NPCS} from './work/source/mmo/xash/view/shift-npc-brain.mjs';
import {QuickTalk,quickTalkLine} from './work/source/mmo/xash/view/shift-quick-talk.mjs';
import {shiftNarrative} from './work/source/mmo/xash/view/shift-narrative.mjs';
import {shiftGoal} from './work/source/mmo/xash/view/shift-ui.mjs';
import * as nav from './work/source/mmo/xash/view/shift-vii-navigation.mjs';
import * as oldNav from '../hive-r22-signal/work/source/mmo/xash/view/shift-vii-navigation.mjs';
import {validateCastBytes} from './work/source/mmo/xash/view/shift-cast-policy.mjs';
const {findShiftPath}=nav;
import {validateDefinition} from './work/source/mmo/xash/design/shift-vii-contract.mjs';
import {OBJECTS} from './work/source/mmo/xash/view/shift-object-contract.mjs';
const share='share-personal-ration',keep='keep-personal-ration',ids=s=>shiftPlayableOptions(s).map(x=>x.id);
const files=['../hive-r17/actual-r17-full/audit.json','../hive-r18/actual-r18-full/audit.json','../hive-r15/actual-r15-resume/audit.json','../hive-r16/actual-r16-archive-resume/audit.json','../hive-r19-archive-v6/actual-r19-v6-shards-downstream/ledger-progress.json','../hive-r22-signal/actual-r22-v5-full-v2/service-native-save.json'];
const saves=[];let legacyPrefixes=0;
for(const filename of files){const p=new URL(filename,import.meta.url);const j=JSON.parse(fs.readFileSync(p));const s=j.save??j;assert(s.history?.length);for(let i=0;i<=s.history.length;i++){const q={...s,history:s.history.slice(0,i)};assert.deepEqual(next.shiftState(q),old.shiftState(q));legacyPrefixes++}saves.push({filename,decision:next.shiftState(s).decision,finished:next.shiftState(s).finished,events:s.history.length,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),save:s});}
assert(saves.some(s=>s.decision==='legal'&&s.finished));assert(saves.some(s=>s.decision==='witness'&&s.finished));
const legal=saves.find(s=>s.decision==='legal'&&s.finished).save,prefix={...legal,history:legal.history.slice(0,legal.history.findIndex(e=>e.action==='ration')+1)};
const before=next.shiftState(prefix);assert(before.used.ration&&!before.finished);assert(ids(before).includes(share)&&ids(before).includes(keep));assert(!shiftPlayableOptions(before,null,{optional:false}).some(x=>[share,keep].includes(x.id)));
const eye={x:-4.8,y:0,z:11},worker={id:'worker',x:-4.8,y:0,z:9},observation=collectShiftObservation('worker',eye,[worker],true);
assert(observation?.witnesses.some(w=>w.id==='worker'));
const event=(action,o=observation,target='worker')=>({type:'choice',chapter:'shift-vii',target,action,...(o?{observation:o}:{})});
assert.equal(next.shiftAppend(prefix,event(share,null)),null);assert.equal(next.shiftAppend(prefix,event(share,collectShiftObservation('worker',eye,[worker],false))),null);assert.equal(next.shiftAppend(prefix,event(share,collectShiftObservation('worker',eye,[],true))),null);assert.equal(next.shiftAppend(prefix,event(share,observation,'clerk')),null);
const pre={...prefix,history:prefix.history.slice(0,-1)};assert(!ids(next.shiftState(pre)).includes(share));assert.equal(next.shiftAppend(pre,event(share)),null);
const witness=saves.find(s=>s.decision==='witness'&&s.finished).save,wpre={...witness,history:witness.history.slice(0,witness.history.findIndex(e=>e.action==='ration')+1)};assert(!ids(next.shiftState(wpre)).includes(share));assert.equal(next.shiftAppend(wpre,event(share)),null);
assert.equal(next.shiftAppend(legal,event(share)),null);assert(validateDefinition());
assert.deepEqual(findShiftPath('ration','worker',{gateOpen:true}),['ration','gate-out','gate-in','south','desk-west-south','desk-west','queue','worker']);assert.equal(findShiftPath('ration','worker',{gateOpen:false}),null);
const results=[];
for(const action of [share,keep]){
 const saved=next.shiftAppend(prefix,event(action));assert(saved);const state=next.shiftState(saved),give=action===share;
 assert.deepEqual(state.rationAllocation,{issued:1,retained:give?.5:1,transferredToIvo:give?.5:0});
 assert(state.rationAllocation.retained+state.rationAllocation.transferredToIvo===1);assert.deepEqual(state.progress,before.progress);assert.deepEqual(state.facts,before.facts);assert.deepEqual(state.items,before.items);assert.deepEqual(state.projection,before.projection);assert(state.eventCount===before.eventCount+1);assert(!ids(state).includes(share)&&!ids(state).includes(keep));assert.equal(next.shiftAppend(saved,event(share)),null);assert.equal(next.shiftAppend(saved,event(keep)),null);
 const finished=next.shiftAppend(saved,event('exit',null,'exit'));assert(next.shiftState(finished).finished);assert.deepEqual(next.shiftState(JSON.parse(JSON.stringify(finished))),next.shiftState(finished));
 const b=new ShiftNpcBrain(SHIFT_ART_NPCS);b.setDecision('legal',true);b.setSocial(state.memory,true,state.rationAllocation);const w=b.actors.find(a=>a.id==='worker');assert.deepEqual(b.target(w),{node:give?'west-personal-wait':'worker',state:give?'helped-but-denied':'waiting-denied'});for(let time=0;time<20;time+=.12)b.tick(.12);assert.equal(b.snapshot().find(a=>a.id==='worker').state,give?'helped-but-denied':'waiting-denied');
 const q=new QuickTalk(),reply=q.startRationReply(state.memory,100);assert(reply.line===quickTalkLine('worker',state.memory));assert.equal(q.startRationReply(state.memory,200),null);assert.equal(q.completeAfter('worker',500,1400),true);assert.equal(q.tick(1899),null);assert.equal(q.tick(1900),'worker');
 assert(shiftGoal(state,shiftPlayableOptions(state),true)==='Пройдите к выходу из сектора.');
 results.push({action,allocation:state.rationAllocation,progressUnchanged:true,permitUnchanged:true,workerState:b.target(w).state,reply:reply.line,exactReplay:true});
}
assert(shiftNarrative('worker',before,{actions:ids(before)}).text.includes('половина'));
assert(shiftGoal(before,shiftPlayableOptions(before),true).includes('вернуться к Иво'));
// New leaf is never on any old path; exact native-model turn policies.
nav.validateShiftNav();let oldPathPairs=0;for(const a of oldNav.SHIFT_NODES)for(const b of oldNav.SHIFT_NODES)for(const gateOpen of [true,false]){assert.deepEqual(nav.findShiftPath(a.id,b.id,{gateOpen}),oldNav.findShiftPath(a.id,b.id,{gateOpen}));oldPathPairs++;}
const castDir=new URL('../hive-r22-signal/hive-shift-v63-r22-signal-cathedral-checked-dist/xash/shift/cast/',import.meta.url),manifest=JSON.parse(fs.readFileSync(new URL('manifest.json',castDir))),styles={clerk:'shift-clerk',worker:'shift-ivo','queue-witness':'shift-witness',engineer:'shift-rem',guard:'shift-guard','queue-resident':'shift-resident','ration-keeper':'shift-ration'},turnPolicies={},durations={};for(const [id,style] of Object.entries(styles)){const item=manifest.find(x=>x.style===style),bytes=fs.readFileSync(new URL(item.file,castDir));assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),item.sha);const policy=validateCastBytes(item,bytes,{artCast:true});if(policy.turn)turnPolicies[id]=policy.turn;if(policy.durations)durations[id]=policy.durations;}
let starts=0,worst=0,oldNotAtWorker=[];for(let phase=0;phase<120;phase++){const b=new ShiftNpcBrain(SHIFT_ART_NPCS,{turnPolicies,durations});for(let t=0;t<phase;t+=.12)b.tick(.12);b.setDecision('legal',true);b.setCaseReady(true);for(let t=0;t<30;t+=.12)b.tick(.12);const start=b.snapshot().find(a=>a.id==='worker');if(start.node!=='worker'||start.next){oldNotAtWorker.push(phase);continue;}starts++;b.setSocial({},true,{issued:1,retained:.5,transferredToIvo:.5});let t=0,p=start,travel=0;for(;t<45;t+=.12){b.tick(.12);const a=b.snapshot().find(x=>x.id==='worker');const d=Math.hypot(a.x-p.x,a.z-p.z);assert(d<=.139+1e-6);travel+=d;p=a;assert(a.y===0);if(a.node==='west-personal-wait'&&!a.next&&a.state==='helped-but-denied')break;}assert(t<45&&travel>2.52&&travel<2.54);worst=Math.max(worst,t);}
const proof={nativeTurnPolicyRoles:Object.keys(turnPolicies),oldPathPairs,postChoiceStationaryStarts:starts,oldNotAtWorker,maximumLocalTravelSeconds:worst,status:'R23-offline-domain-native-lane-policy-pass',legacyExactPrefixes:legacyPrefixes,actualPriorSaves:saves.map(({save,...s})=>s),branchTests:results,requiredDirectObservation:true,gateClosedReject:true,wrongTargetReject:true,beforeRationReject:true,witnessBranchReject:true,finishedReject:true,mutualExclusion:true,optionalBypass:true,noNewRewardsOrOfficialFacts:true,realRouteOnlyPending:true};
fs.writeFileSync(new URL('r23-offline.proof.json',import.meta.url),JSON.stringify(proof,null,2)+'\n');console.log(JSON.stringify(proof,null,2));
