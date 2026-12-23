import {test} from 'node:test';
import assert from 'node:assert/strict';
import {ArrivalLiftMotion,LIFT_TRAVEL} from './view/arrival-lift.mjs';
test('only observed native brush pose moves the cinematic camera',()=>{
 const lift=new ArrivalLiftMotion();
 assert.equal(lift.camera(20),null);assert.equal(LIFT_TRAVEL,162);
 assert.equal(lift.observe('HIVE_ARRIVAL_LIFT_NATIVE 0 0 323',100),true);
 assert.equal(lift.status,'waiting-start');
 const initial=lift.camera(100)[2];assert.equal(lift.camera(10000)[2],initial);
 lift.observe('HIVE_ARRIVAL_LIFT_START_NATIVE',105);assert.equal(lift.started,true);
 lift.observe('HIVE_ARRIVAL_LIFT_NATIVE -30 -48 293',500);
 assert(lift.camera(500)[2]<initial-29);assert.equal(lift.delta,30);
 assert(lift.movingObserved&&!lift.landed);
 assert(lift.camera(10000)[2]>initial-36,'extrapolation is bounded by 100ms');
 lift.observe('HIVE_ARRIVAL_LIFT_NATIVE -162 0 161',4000);
 assert.equal(lift.delta,162);assert.equal(lift.status,'landed');
 assert.equal(lift.dockCamera(1)[1],-684);assert.equal(lift.dockCamera(1)[2],226);
});
test('reject stale, invalid, out of shaft position and excessive velocity',()=>{
 const lift=new ArrivalLiftMotion();lift.observe('HIVE_ARRIVAL_LIFT_NATIVE 0 0 323',100);
 for(const line of ['HIVE_ARRIVAL_LIFT_NATIVE 0 0 999','HIVE_ARRIVAL_LIFT_NATIVE 0 -99 300','HIVE_ARRIVAL_LIFT_NATIVE NaN 0 323'])assert.equal(lift.observe(line,200),false);
 assert.equal(lift.observe('HIVE_ARRIVAL_LIFT_NATIVE -12 -48 311',90),false);
 assert.equal(lift.delta,0);assert.equal(lift.count,1);
});
