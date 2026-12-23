import assert from 'node:assert/strict';
import {SoloWorld,SoloSocket} from './view/solo.mjs';
import {HiveSession} from './view/session.mjs';
import {test} from 'node:test';

test('solo session preserves all original objectives, distances, dialogue and rewards',()=>{
 const packets=[];const engine=new SoloWorld(p=>packets.push(p));engine.receive({type:'join',name:'Пилигрим'});const p=engine.player;
 assert.equal(packets[2].npcs.length,6);assert.equal(engine.dialogue('prefect').ok,true);
 assert.equal(engine.dialogue('enginseer').ok,false);assert.equal(engine.quest('invalid').ok,false);
 assert.equal(engine.quest('contract-1:1').ok,false);
 function axis(k,target){
  for(let i=0;i<500&&Math.abs(p[k]-target)>.6;i++){
   const d=Math.sign(target-p[k]);engine.receive({type:'move',dx:k==='x'?d:0,dz:k==='z'?d:0,run:true});engine.tick();
  }
  engine.receive({type:'move',dx:0,dz:0});engine.tick();
  assert.ok(Math.abs(p[k]-target)<=.6,'cannot reach '+k+' '+target+' from '+p[k]);
 }
 engine.receive({type:'action',action:'jump'});engine.tick();assert.equal(p.pose,'jump');for(let i=0;i<30;i++)engine.tick();assert.equal(p.pose,'idle');
 engine.receive({type:'action',action:'kneel'});engine.tick();assert.equal(p.pose,'kneel');engine.receive({type:'action',action:'kneel'});
 const steps=[];
 for(let i=0;i<12;i++){
  const target=engine.snapshot().target;assert.ok(target);
  if(Math.hypot(p.x-target.x,p.z-target.z)>target.range-.6){axis('x',0);axis('z',target.z);axis('x',target.x);}
  const result=engine.quest(target.id);assert.equal(result.ok,true);steps.push(target.id);
  assert.equal(engine.quest(target.id).ok,false,'a completed step must not reward again');
 }
 const q=engine.snapshot();assert.equal(q.completed,3);assert.equal(q.credits,295);assert.equal(q.xp,145);assert.equal(q.target,null);assert.equal(new Set(steps).size,12);
});
test('same client transport works without any network socket',async()=>{
 let packets=[];const session=new HiveSession({url:'local://hive',WebSocketImpl:SoloSocket,onPacket:p=>packets.push(p)});
 try{session.join({name:'Пилигрим',appearance:{height:168}});await new Promise(r=>setTimeout(r,100));assert.equal(session.id,'solo');assert.equal(session.players.size,1);assert.ok(session.target);assert.equal(session.npcs.length,6);let z=session.me.z;session.move(0,-1);await new Promise(r=>setTimeout(r,250));assert.ok(session.me.z<z);}
 finally{session.close();}
});
