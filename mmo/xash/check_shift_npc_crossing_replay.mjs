// Reconstruct the two mutually blocked NPCs from an actual failed native
// mixed-route receipt. This is a deterministic offline regression, not a
// substitute for the normal native browser test or a manipulated game save.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {dirname,join} from 'node:path';
import {createHash} from 'node:crypto';
import {ShiftNpcBrain,SHIFT_ART_NPCS} from './view/shift-npc-brain.mjs';
import {sampleShiftSegment,shiftNode} from './view/shift-vii-navigation.mjs';
import {validateCastBytes} from './view/shift-cast-policy.mjs';
const [failurePath,manifestPath]=process.argv.slice(2);
const failureBytes=readFileSync(failurePath),manifestBytes=readFileSync(manifestPath),failure=JSON.parse(failureBytes),rows=JSON.parse(manifestBytes);
const sha=b=>createHash('sha256').update(b).digest('hex');
assert.deepEqual(failure.save.history.map(e=>e.action),['accept','read-rule','registry-deduction','inspect-seal','archive-copy','listen','ivo-home','witness','ration','exit']);
const styles={clerk:'shift-clerk',worker:'shift-ivo','queue-witness':'shift-witness',engineer:'shift-rem',guard:'shift-guard','queue-resident':'shift-resident','ration-keeper':'shift-ration'},turnPolicies={},durations={};
for(const [id,style] of Object.entries(styles)){const row=rows.find(x=>x.style===style),bytes=readFileSync(join(dirname(manifestPath),row.file));assert.equal(sha(bytes),row.sha);const p=validateCastBytes(row,bytes,{artCast:true});assert(p.weighted&&p.turn);turnPolicies[id]=p.turn;durations[id]=p.durations;}
const brain=new ShiftNpcBrain(SHIFT_ART_NPCS,{turnPolicies,durations});
for(const observed of failure.snapshot){
 const actor=brain.actors.find(a=>a.id===observed.id);assert(actor);actor.node=observed.node;actor.next=observed.next;actor.yaw=observed.yaw;actor.speed=observed.speed;actor.state=observed.state;
 const p=shiftNode(actor.node),n=actor.next?shiftNode(actor.next):p,dx=n.x-p.x,dz=n.z-p.z,dy=n.y-p.y;
 actor.u=actor.next?((observed.x-p.x)*dx+(observed.z-p.z)*dz+(observed.y-p.y)*dy)/(dx*dx+dz*dz+dy*dy):0;
 actor.position=actor.next?sampleShiftSegment(actor.node,actor.next,actor.u):{x:p.x,y:p.y,z:p.z};
 assert(Math.hypot(actor.position.x-observed.x,actor.position.y-observed.y,actor.position.z-observed.z)<.001);
}
brain.setCaseReady(true);brain.setDecision('witness',true);brain.setSocial({},true);
const trace=[],pair=s=>s.filter(a=>['worker','queue-resident'].includes(a.id));let prev=brain.snapshot(),maxStep=0,minPair=Infinity,served=null,yielded=false;
for(let i=0;i<600;i++){
 const now=brain.tick(.1),[worker,resident]=pair(now),seconds=(i+1)/10;
 for(const a of now){const old=prev.find(p=>p.id===a.id),d=Math.hypot(a.x-old.x,a.y-old.y,a.z-old.z);maxStep=Math.max(maxStep,d);assert(d<=.132);}
 const sep=Math.hypot(worker.x-resident.x,worker.z-resident.z);minPair=Math.min(minPair,sep);assert(sep>=.54);
 const current=brain.actors.find(a=>a.id==='queue-resident');
 yielded||=current.yield?.to==='east-return';
 if(i%5===0||worker.state==='served')trace.push({seconds,worker,resident,yield:current.yield??null});
 prev=now;if(worker.state==='served'){served=seconds;break;}
}
assert(yielded&&served!==null);
console.log(JSON.stringify({status:'pass',scope:'Offline deterministic replay of seven actual failure snapshot positions, exact weighted native cast turn curves; not a new game/browser proof.',failureSha256:sha(failureBytes),castManifestSha256:sha(manifestBytes),initialPair:pair(failure.snapshot),servedSeconds:served,maxPhysicalStepM:maxStep,minPairSeparationM:minPair,trace},null,2));
