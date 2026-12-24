import {test} from 'node:test';import assert from 'node:assert/strict';
import {advanceRecordedTurn,angleDelta} from './view/shift-turn-motion.mjs';
import {ShiftNpcBrain,SHIFT_ART_NPCS} from './view/shift-npc-brain.mjs';
const motion={duration:1.75,heading:[0,10,34,72,90]};
test('recorded heading and phase turn at stationary position; reverse clip for opposite heading',()=>{
 for(const sign of [-1,1]){
  const a={yaw:0,x:2,z:5},target=sign*Math.PI/2,frames=[];
  while(Math.abs(angleDelta(target,a.yaw))>.001||a.recordedTurn){advanceRecordedTurn(a,target,.125,motion);frames.push(a.turnClip.phase);assert.equal(a.x,2);assert.equal(a.z,5);assert.ok(frames.length<25);}
  assert.ok(Math.abs(angleDelta(target,a.yaw))<.001);assert.ok(sign>0?frames.at(-1)>frames[0]:frames.at(-1)<frames[0]);
 }
});
test('worker turns before advancing already reserved lane without changing position',()=>{
 const b=new ShiftNpcBrain(SHIFT_ART_NPCS,{turnPolicies:{worker:motion}});
 b.time=22;let turns=0,walk=0,previous=b.snapshot().find(a=>a.id==='worker');
 for(let i=0;i<90;i++){const a=b.tick(.125).find(a=>a.id==='worker');if(a.turn){turns++;assert.equal(a.speed,0);assert.ok(Math.hypot(a.x-previous.x,a.z-previous.z)<1e-6);}if(a.speed>0)walk++;previous=a;}
 assert.ok(turns>0);assert.ok(walk>0);
});
