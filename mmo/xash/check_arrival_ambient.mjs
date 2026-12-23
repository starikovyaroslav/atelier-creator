import {test} from 'node:test';
import assert from 'node:assert/strict';
import {ambientActor} from './view/arrival-ambient.mjs';
test('cargo route is continuous, stays in lower clear lane and stops',()=>{
 const samples=Array.from({length:200},(_,i)=>ambientActor('cargo',[1.5,0,-9,0],i*.1));
 assert(samples.every(p=>p.x>=1.5&&p.x<=4.5&&p.z===-9&&p.y===0));
 assert(samples.some(p=>p.sequence===1)&&samples.some(p=>p.sequence===0));
 assert(samples.every((p,i)=>!i||Math.abs(p.x-samples[i-1].x)<.071));
});
test('upper worker patrol remains on correct deck',()=>{
 for(let t=0;t<40;t+=.1){const p=ambientActor('upper',[12.8,7.5,-9,0],t);assert(p.z<=-9&&p.z>=-13.6&&p.x===12.8&&p.y===7.5);}
});
test('story actor target unchanged; gestures and witness relocation are deterministic',()=>{
 const base=[-10.9,4.5,10.5,0],who=ambientActor('worker',base,100,{talking:true,player:{x:-10,z:12}});
 assert.equal(who.z,10.5);assert.equal(who.sequence,3);assert.equal(ambientActor('worker',base,200,{workerAdmitted:true}).z,-6.4);
});
