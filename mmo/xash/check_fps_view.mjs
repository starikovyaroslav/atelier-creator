import test from 'node:test';
import assert from 'node:assert/strict';
import {firstPersonView,eyeHeight,lookDelta,movementAxes,contextualTarget} from './view/fps-view.mjs';
const p={x:2,y:0,z:3,pose:'idle',appearance:{height:180}};
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-6, a+' != '+b);
test('camera at measured eye height; coordinate and look signs agree with GoldSrc',()=>{
 const north=firstPersonView(p,Math.PI,0);near(north[0],72);near(north[1],-108);near(north[2],eyeHeight(p)*36);near(north[3],0);near(north[4],90);
 const east=firstPersonView({...p,y:3},Math.PI/2,.5);near(east[2],(3+eyeHeight(p))*36);near(east[3],.5*180/Math.PI);near(east[4],0);
 assert.ok(eyeHeight({...p,pose:'kneel'})<eyeHeight(p));
});
test('relative mouse motion wraps yaw continuously, clamps pitch and honors inversion',()=>{
 const next=lookDelta(0,0,2000,9000,1,false);
 assert.ok(next.yaw>=-Math.PI&&next.yaw<=Math.PI);assert.ok(next.pitch<Math.PI/2);
 assert.ok(lookDelta(0,0,0,100,1,true).pitch<0);
 assert.ok(lookDelta(0,0,0,100,2,false).pitch>lookDelta(0,0,0,100,1,false).pitch);
});
test('camera-relative movement is orthonormal and normalized diagonally',()=>{
 const [x,z]=movementAxes(Math.PI,1,0);near(x,0);near(z,-1);const [a,b]=movementAxes(Math.PI,0,1);near(a,1);near(b,0);
 near(Math.hypot(...movementAxes(.5,1,1)),1);assert.deepEqual(movementAxes(0,0,0),[0,0]);
});
test('context action selects in front, rejects walls, behind, range and different floor',()=>{
 const t={id:'npc',x:2,z:1,y:1.4,range:2.8};
 assert.equal(contextualTarget(p,Math.PI,0,[t],[])?.id,'npc');
 assert.equal(contextualTarget(p,0,0,[t],[]),null);
 assert.equal(contextualTarget(p,Math.PI,0,[t],[[2,2,1,.4,3]]),null);
 assert.equal(contextualTarget({...p,y:3},Math.PI,0,[t],[]),null);
 assert.equal(contextualTarget(p,Math.PI,0,[{...t,z:-5}],[]),null);
});
