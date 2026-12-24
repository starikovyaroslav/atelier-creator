import {test} from 'node:test';
import assert from 'node:assert/strict';
import {ambientActor,workerRoute,actorAnimation} from './view/arrival-ambient.mjs';
test('cargo route is continuous, stays in lower clear lane and stops',()=>{
 const samples=Array.from({length:200},(_,i)=>ambientActor('cargo',[1.5,0,-9,0],i*.1));
 assert(samples.every(p=>p.x>=1.5&&p.x<=4.5&&p.z===-9&&p.y===0));
 assert(samples.some(p=>p.sequence===1)&&samples.some(p=>p.sequence===0));
 assert(samples.every((p,i)=>!i||Math.abs(p.x-samples[i-1].x)<.071));
});
test('upper worker patrol remains on correct deck',()=>{
 for(let t=0;t<40;t+=.1){const p=ambientActor('upper',[12.8,7.5,-9,0],t);assert(p.z<=-9&&p.z>=-13.6&&p.x===12.8&&p.y===7.5);}
});
test('story actor target unchanged; restored witness and gestures are deterministic',()=>{
 const base=[-10.9,4.5,10.5,0],who=ambientActor('worker',base,100,{talking:true,player:{x:-10,z:12}});
 assert.equal(who.z,10.5);assert.equal(who.sequence,3);assert.equal(ambientActor('worker',base,200,{workerAdmitted:true,workerTravel:Infinity}).z,-6.4);
});

test('witness departs only after opening and walks continuously via the gate',()=>{
 assert.equal(workerRoute(0).z,10.5);assert.equal(workerRoute(1).z,10.5);
 const samples=Array.from({length:230},(_,i)=>workerRoute(i*.1));
 assert(samples.some(p=>p.sequence===1&&p.z>0));assert(samples.some(p=>p.sequence===1&&p.z< -3.2));assert(samples.every(p=>p.x>=-11.75&&p.x<=-10));
 assert(samples.every((p,i)=>!i||Math.hypot(p.x-samples[i-1].x,p.z-samples[i-1].z)<.216));
 assert.equal(samples.at(-1).z,-6.4);assert.equal(samples.at(-1).arrived,true);
 assert.equal(ambientActor('worker',[-10.9,4.5,10.5,0],100,{workerAdmitted:true,workerTravel:4,talking:true}).sequence,1);
});

test('actor clocks desynchronize idle and tie gait phase to distance',()=>{
 const pose={sequence:0},a=actorAnimation('queue1',pose,0),b=actorAnimation('queue2',pose,0);
 assert.notEqual(a.phase,b.phase);
 let c=actorAnimation('worker',{sequence:1,speed:.8},1,a);
 assert.equal(c.phase,0);
 c=actorAnimation('worker',{sequence:1,speed:.8},1.2,c);
 assert(Math.abs(c.phase-.2)<1e-9);assert.equal(c.rate,1);
 assert.equal(actorAnimation('worker',{sequence:3},1.3,c).phase,0);
});
