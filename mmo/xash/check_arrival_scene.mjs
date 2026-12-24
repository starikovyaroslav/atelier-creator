import {test} from 'node:test';
import assert from 'node:assert/strict';
import {ARRIVAL_INTRO,NativeLiftScene} from './view/arrival-scene.mjs';
const fake=(state={})=>({latest:null,movingObserved:false,landed:false,camera:()=>null,dockCamera:t=>[t,0,0,0,90],...state});

test('scene watches actual motion and holds after measured docking',()=>{
 const scene=new NativeLiftScene(ARRIVAL_INTRO,0);
 assert.equal(scene.step(100,fake()).cue,ARRIVAL_INTRO.cues.waiting);
 assert.equal(scene.step(500,fake({latest:{}})).start,true);
 const moving=scene.step(800,fake({latest:{},movingObserved:true,camera:()=>[1,2,3,0,90]}),{liftStarted:true});
 assert.equal(moving.cue,ARRIVAL_INTRO.cues.moving);assert.deepEqual(moving.view,[1,2,3,0,90]);assert.equal(moving.result,null);
 const landed=fake({latest:{},landed:true});
 assert.equal(scene.step(3500,landed,{liftStarted:true}).brake,true);
 const held=scene.step(4450,landed,{liftStarted:true});assert.equal(held.brake,false);assert.equal(held.view[0],.5);
 assert.equal(scene.step(5400,landed,{liftStarted:true}).result,'landed');
 assert.deepEqual(scene.step(5500,landed),{result:'landed'});
});
test('skip releases immediately and repeated actions are not replayed',()=>{
 const scene=new NativeLiftScene(ARRIVAL_INTRO,0);
 assert.deepEqual(scene.step(20,fake(),{skip:true}),{result:'skipped',start:true});
 assert.deepEqual(scene.step(40,fake(),{skip:true}),{result:'skipped'});
});
test('timeout is truthful and monotonic time required',()=>{
 const scene=new NativeLiftScene(ARRIVAL_INTRO,0);
 assert.equal(scene.step(22001,fake()).result,'timeout');
 assert.throws(()=>scene.step(1,fake()),/Non-monotonic/);
});
