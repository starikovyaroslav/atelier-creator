import {test} from 'node:test';
import {readFileSync} from 'node:fs';import {dirname,join} from 'node:path';
import {validateCastBytes} from './view/shift-cast-policy.mjs';import assert from 'node:assert/strict';
import {ShiftNpcBrain,SHIFT_ART_NPCS,SHIFT_NPCS} from './view/shift-npc-brain.mjs';import {sampleShiftSegment,validateShiftNav} from './view/shift-vii-navigation.mjs';
test('seven role schedules, deterministic two-minute simulation, no step teleport or closed-gate crossing',()=>{validateShiftNav();const b=new ShiftNpcBrain(),a=new ShiftNpcBrain();let old=b.snapshot(),moved=new Set(),states=new Set();for(let i=0;i<480;i++){const now=b.tick(.25);a.tick(.25);for(const p of now){const q=old.find(x=>x.id===p.id);const d=Math.hypot(p.x-q.x,p.y-q.y,p.z-q.z);assert(d<.6,p.id+' teleported '+d);if(d>.01)moved.add(p.id);states.add(p.state);if(p.id!=='ration-keeper')assert(p.z>-8.7,p.id+' crossed closed gate');}old=now;}assert(moved.size>=6);assert(states.size>=5);assert.deepEqual(b.snapshot(),a.snapshot());});
test('witness moves only after committed decision plus native open; pause/freezing never advances hull',()=>{const b=new ShiftNpcBrain();b.setDecision('witness',false);for(let i=0;i<80;i++)b.tick(.25);assert(b.snapshot().find(a=>a.id==='worker').z>-8);b.setDecision('witness',true);for(let i=0;i<400;i++)b.tick(.25);assert.equal(b.snapshot().find(a=>a.id==='worker').state,'admitted');const q=b.snapshot();b.tick(10,{paused:true});assert.deepEqual(q,b.snapshot());b.freeze('worker');const p=b.snapshot().find(a=>a.id==='worker');b.tick(.25);const r=b.snapshot().find(a=>a.id==='worker');assert.deepEqual([p.x,p.y,p.z],[r.x,r.y,r.z]);});
test('art-clerk station gaze and conversation turn are bounded with unchanged hull',()=>{const b=new ShiftNpcBrain(SHIFT_ART_NPCS);const initial=b.snapshot().find(a=>a.id==='clerk');assert(Math.abs(initial.yaw-Math.PI/2)<.001);b.freeze('clerk',true,{x:5,z:2});let last=initial;for(let i=0;i<8;i++){const a=b.tick(.1).find(a=>a.id==='clerk');assert.deepEqual([a.x,a.y,a.z],[initial.x,initial.y,initial.z]);assert(Math.abs(Math.atan2(Math.sin(a.yaw-last.yaw),Math.cos(a.yaw-last.yaw)))<=.241);last=a;}assert(Math.abs(last.yaw-Math.PI)<.001);});
test('art bench state actually sits then rises, without visual teleport',()=>{const b=new ShiftNpcBrain(SHIFT_ART_NPCS),seen=new Set();let prev=b.snapshot().find(a=>a.id==='queue-resident');for(let i=0;i<600;i++){const a=b.tick(.25).find(a=>a.id==='queue-resident');assert(Math.hypot(a.x-prev.x,a.y-prev.y,a.z-prev.z)<.6);if(a.node==='bench-seat')seen.add(a.state);prev=a;}for(const state of ['sit-down','rest','rise'])assert(seen.has(state),'missing '+state);});
test('evidence-ready registrar physically returns to desk from reserved lane without teleport',()=>{
 const brain=new ShiftNpcBrain(SHIFT_ART_NPCS);for(let i=0;i<145;i++)brain.tick(.25);
 const a=brain.snapshot().find(a=>a.id==='clerk');assert(a.node!=='clerk'||a.next||Math.abs(a.z-2)>.1);
 brain.setCaseReady(true);let last=a;
 for(let i=0;i<240;i++){const now=brain.tick(.25).find(a=>a.id==='clerk');assert(Math.hypot(now.x-last.x,now.y-last.y,now.z-last.z)<.25);last=now;if(now.node==='clerk'&&!now.next)break;}
 assert.equal(last.node,'clerk');assert.equal(last.next,null);assert(Math.abs(last.x)<.01&&Math.abs(last.z-2)<.01);
});

function castOptions(){
 if(!process.env.HIVE_CAST_MANIFEST)return {};
 const f=process.env.HIVE_CAST_MANIFEST,rows=JSON.parse(readFileSync(f)),styles={clerk:'shift-clerk',worker:'shift-ivo','queue-witness':'shift-witness',engineer:'shift-rem',guard:'shift-guard','queue-resident':'shift-resident','ration-keeper':'shift-ration'},turnPolicies={},durations={};
 for(const [id,style] of Object.entries(styles)){const row=rows.find(x=>x.style===style),policy=validateCastBytes(row,readFileSync(join(dirname(f),row.file)),{artCast:true});assert(policy.weighted&&policy.turn);turnPolicies[id]=policy.turn;durations[id]=policy.durations;}
 return {turnPolicies,durations};
}
test('actual mixed public archive traffic deadlock yields physically and Ivo is served',()=>{
 const b=new ShiftNpcBrain(SHIFT_ART_NPCS,castOptions());
 // Reconstructed from actual native failure, not a save or teleport in gameplay.
 // Restore the two exact points on their already-authored lanes; start simulation
 // from this isolated observed geometry.
 const place=(id,node,next,u)=>{const a=b.actors.find(a=>a.id===id);a.node=node;a.next=next;a.u=u;const p=sampleShiftSegment(node,next,u);a.position={x:p.x,y:p.y,z:p.z};a.yaw=p.yaw;};
 place('worker','desk-west-south','south',(3.2-.805165242166404)/3.2);
 place('queue-resident','south','west-return',.396036/7);
 b.setCaseReady(true);b.setDecision('witness',true);b.setSocial({},true);
 let prev=b.snapshot(),yielded=false,served=false;
 for(let i=0;i<320;i++){
  const now=b.tick(.1),worker=now.find(a=>a.id==='worker'),resident=now.find(a=>a.id==='queue-resident');
  for(const a of now){const old=prev.find(p=>p.id===a.id);assert(Math.hypot(a.x-old.x,a.y-old.y,a.z-old.z)<=.132,'teleport '+a.id);}
  assert(Math.hypot(worker.x-resident.x,worker.z-resident.z)>=.54,'crossing penetration');
  yielded||=resident.node==='east-return'||resident.next==='east-return';
  prev=now;if(worker.state==='served'){served=true;break;}
 }
 assert(yielded,'resident never cleared the actual crossing');assert(served,'Ivo still blocked by crossing');
});

test('both art and default NPC schedules preserve physical movement at alternate witness decision times',()=>{
 for(const specs of [SHIFT_ART_NPCS,SHIFT_NPCS])for(let at=0;at<120;at+=5){
  const b=new ShiftNpcBrain(specs,castOptions());for(let t=0;t<at*4;t++)b.tick(.25);
  b.setCaseReady(true);b.setDecision('witness',true);b.setSocial({},true);
  let prev=b.snapshot(),served=false;
  for(let i=0;i<720;i++){const now=b.tick(.25);for(const a of now){const old=prev.find(p=>p.id===a.id);assert(Math.hypot(a.x-old.x,a.y-old.y,a.z-old.z)<.6,'teleport '+a.id);}prev=now;if(now.find(a=>a.id==='worker').state==='served'){served=true;break;}}
  assert(served,'Ivo failed at schedule '+at);
 }
});
