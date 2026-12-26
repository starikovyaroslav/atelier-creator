import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import * as old from './base/mmo/xash/view/shift-vii-domain.mjs';
import * as next from './work/mmo/xash/view/shift-vii-domain.mjs';
import {shiftPlayableOptions} from './work/mmo/xash/view/shift-playable-domain.mjs';
import {collectShiftObservation} from './work/mmo/xash/view/shift-actor-memory.mjs';
import {shiftEvidence} from './work/mmo/xash/view/shift-evidence.mjs';
import {shiftNarrative} from './work/mmo/xash/view/shift-narrative.mjs';
import {shiftGoal} from './work/mmo/xash/view/shift-ui.mjs';
import {quickTalkLine,QuickTalk} from './work/mmo/xash/view/shift-quick-talk.mjs';
import {ShiftNpcBrain,SHIFT_ART_NPCS} from './work/mmo/xash/view/shift-npc-brain.mjs';
import {shiftNode} from './work/mmo/xash/view/shift-vii-navigation.mjs';
import {validateDefinition} from './work/mmo/xash/design/shift-vii-contract.mjs';
assert(validateDefinition());
const ret='return-witness-copy',keep='retain-witness-copy',id='queue-witness',opts=s=>shiftPlayableOptions(s).map(a=>a.id);
const files=['../../hive-resume/Hive-V28-R2-actual-witness-ration-checkpoint.json','../../hive-r17/actual-r17-full/audit.json','../../hive-r18/actual-r18-full/audit.json','../../hive-r15/actual-r15-resume/audit.json','../../hive-r16/actual-r16-archive-resume/audit.json','../../hive-r19-archive-v6/actual-r19-v6-shards-downstream/ledger-progress.json','../../hive-r22-signal/actual-r22-v5-full-v2/service-native-save.json','../../hive-r23/actual-keep/ledger-progress.json','../../hive-r23/v2-share-genuine-choice-import.json','../../hive-r23/v2-keep-genuine-choice-import.json'];
const hash=v=>crypto.createHash('sha256').update(v).digest('hex');let prefixes=0;const evidence=[];
for(const f of files){const raw=fs.readFileSync(new URL(f,import.meta.url));const j=JSON.parse(raw),s=j.save??j;assert(s.history.length);for(let i=0;i<=s.history.length;i++){const q={...s,history:s.history.slice(0,i)};assert.deepEqual(next.shiftState(q),old.shiftState(q));prefixes++}evidence.push({file:f,sha:hash(raw),events:s.history.length});}
const raw=fs.readFileSync(new URL(files[0],import.meta.url));const seed=JSON.parse(raw).save;const pre=next.shiftState(seed);assert(pre.used['confirm-witness']&&pre.used.ration&&pre.decision==='witness'&&pre.items.witnessCounterCopy===1&&!pre.finished);
assert(opts(pre).includes(ret)&&opts(pre).includes(keep));assert(shiftGoal(pre,shiftPlayableOptions(pre),true).includes('свидетелю'));assert(shiftNarrative(id,pre,{actions:[ret,keep]}).text.includes('Подпись уже в реестре'));
const pos=shiftNode('west-wait'),player={x:pos.x+.4,y:pos.y,z:pos.z};const observation=collectShiftObservation(id,player,[{...pos,id}],true);assert(observation.witnesses.length===1);
const evt=(action,o=observation,target=id)=>({type:'choice',chapter:'shift-vii',target,action,observation:o});
assert.equal(next.shiftAppend(seed,evt(ret,null)),null);
assert.equal(next.shiftAppend(seed,evt(ret,{...observation,gateOpen:false})),null);
assert.equal(next.shiftAppend(seed,evt(ret,{...observation,witnesses:[]})),null);
assert.equal(next.shiftAppend(seed,evt(ret,observation,'worker')),null);
assert.equal(next.shiftAppend(seed,evt(ret,{...observation,witnesses:[{id,pos:{x:0,y:0,z:24}}]})),null);
assert.equal(next.shiftAppend({...seed,history:seed.history.slice(0,-1)},evt(ret)),null);
const states={};for(const action of [ret,keep]){
 const s=next.shiftAppend(seed,evt(action));assert(s);const st=next.shiftState(s),returned=action===ret;
 assert.deepEqual(st.witnessCopyCustody,{issued:1,retained:returned?0:1,returned:returned?1:0});
 assert.equal(st.items.witnessCounterCopy,returned?undefined:1);assert.deepEqual(st.facts,pre.facts);assert.deepEqual(shiftEvidence(st),shiftEvidence(pre));assert.equal(st.decision,pre.decision);assert.deepEqual(st.projection,pre.projection);assert.equal(st.progress.xp,pre.progress.xp);assert.equal(st.progress.credits,pre.progress.credits);assert.deepEqual(st.progress.awards,pre.progress.awards);assert.deepEqual(st.progress.reputation,pre.progress.reputation);assert.equal(st.items.permit,1);assert.equal(st.items.auditReceipt,1);assert.equal(st.items.rationReceipt,1);assert.equal(st.eventCount,pre.eventCount+1);
 assert.equal(opts(st).includes(ret),false);assert.equal(opts(st).includes(keep),false);assert.equal(next.shiftAppend(s,evt(ret)),null);assert.equal(next.shiftAppend(s,evt(keep)),null);assert.deepEqual(next.shiftState(JSON.parse(JSON.stringify(s))),st);
 assert(st.memory[id].events.some(e=>e.action===action));assert(quickTalkLine(id,st.memory).includes(returned?'Копия снова':'Оставьте копию'));const talk=new QuickTalk();const reply=talk.startWitnessCopyReply(st.memory,100);assert.equal(reply.id,id);assert.equal(talk.tick(12100),id);
 const brain=new ShiftNpcBrain(SHIFT_ART_NPCS);brain.setDecision(st.decision,true);brain.setSocial(st.memory,true,null,st.witnessCopyCustody);const a=brain.actors.find(x=>x.id===id);const before={...a.position};let maxStep=0,steps=0;for(let i=0;i<600;i++){const prior={...a.position};brain.tick(.1);const delta=Math.hypot(a.position.x-prior.x,a.position.y-prior.y,a.position.z-prior.z);maxStep=Math.max(delta,maxStep);if(delta>.0001)steps++;assert(delta<=a.spec.speed*.1+1e-5,delta);}
 assert(steps>0);if(returned){assert.equal(a.node,'regulation');assert.equal(a.state,'inspect');assert(!a.next);assert(Math.hypot(a.position.x-pos.x,a.position.z-pos.z)>3)}
 const final=next.shiftAppend(s,{type:'choice',chapter:'shift-vii',target:'exit',action:'exit'});assert(final&&next.shiftState(final).finished);assert.deepEqual(next.shiftState(final).witnessCopyCustody,st.witnessCopyCustody);
 states[action]={copy:st.witnessCopyCustody,physicalItem:st.items.witnessCounterCopy??0,unchangedEvidence:true,reply:reply.line,maxMotionStep:maxStep,motionSteps:steps,node:a.node,state:a.state,exit:true};
}
const absent=evidence.length; // Check genuine archive-only and legal states cannot see optional custody.
for(const f of files.slice(1)){const j=JSON.parse(fs.readFileSync(new URL(f,import.meta.url))),s=j.save??j;for(let i=0;i<=s.history.length;i++){const q={...s,history:s.history.slice(0,i)},st=next.shiftState(q);if(st.decision!=='witness'||!st.used['confirm-witness']||!st.used.ration||st.finished){assert(!opts(st).includes(ret)&&!opts(st).includes(keep));assert.equal(next.shiftAppend(q,evt(ret)),null)}}}
const proof={status:'OFFLINE_ONLY',genuineSource:evidence[0],oldSavePrefixesExact:prefixes,oldSaveInputs:evidence,mutualExclusive:true,correctDirectObservationRequired:true,noAlteredFactAwardPermitRation:true,noDuplicate:false,...states};proof.noDuplicate=true;fs.writeFileSync(new URL('r29-offline.proof.json',import.meta.url),JSON.stringify(proof,null,2)+'\n');console.log(proof);
