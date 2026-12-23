import test from 'node:test';
import assert from 'node:assert/strict';
import layout from './view/lab-layout.json' with {type:'json'};
import {decodeNativePose,decodeNativeTrace,NativeMotionSample} from './view/native-motion.mjs';
const bounds=layout.bounds;
test('native body-center sample converts into shared feet coordinate, distinct floors',()=>{
 const ground=decodeNativePose('HIVE_NATIVE_POSE 0 -324 36.03 0 90 28 1',bounds);
 const upper=decodeNativePose('HIVE_NATIVE_POSE 0 -324 144.03 0 90 28 1',bounds);
 assert.equal(ground.x,0);assert.equal(ground.z,9);assert.ok(Math.abs(upper.y-ground.y-3)<1e-8);
 assert.ok(Math.abs(ground.yaw-Math.PI)<1e-8);assert.equal(ground.grounded,true);
 const crouch=decodeNativePose('HIVE_NATIVE_POSE 0 -324 18 0 90 12 1',bounds);assert.equal(crouch.y,0);assert.equal(crouch.pose,'kneel');
});
test('invalid, out-of-zone and transitional or stale telemetry cannot authorize interaction',()=>{
 assert.equal(decodeNativePose('HIVE_NATIVE_POSE 0 99999 36 0 90 28 1',bounds),null);
 assert.equal(decodeNativePose('HIVE_NATIVE_POSE NaN 0 0 0 0 0 1',bounds),null);
 const adapter=new NativeMotionSample(bounds);
 assert.equal(adapter.observeEngineLine('HIVE_NATIVE_POSE 0 0 36 0 90 28 1',1000),true);
 assert.equal(adapter.current(1500),null);assert.ok(adapter.current(1100));
 adapter.observeEngineLine('HIVE_NATIVE_POSE 0 0 36 0 90 22 1',1100);assert.equal(adapter.current(1150),null);
 adapter.clear();assert.equal(adapter.current(),null);
});
test('native trace distinguishes obstruction and clear route; converts actual hit position',()=>{
 const hit=decodeNativeTrace('HIVE_LAB_TRACE 0.2300 12 0 -262 0 65');assert.equal(hit.clear,false);assert.equal(hit.point.z,-0);
 assert.equal(decodeNativeTrace('HIVE_LAB_TRACE 1.0000 0 0 0 96 36').clear,true);
 assert.equal(decodeNativeTrace('HIVE_LAB_TRACE 1.0000 0 1 0 96 36').clear,false);
 assert.equal(decodeNativeTrace('HIVE_LAB_TRACE 1.2 0 0 0 96 36'),null);
});

test('presentation locomotion derives from native displacement without changing contact',()=>{
 const adapter=new NativeMotionSample(bounds);
 adapter.observeEngineLine('HIVE_NATIVE_POSE 0 0 36 0 90 28 1',1000);
 adapter.observeEngineLine('HIVE_NATIVE_POSE 18 0 36 0 90 28 1',1200);
 assert.equal(adapter.current(1200).pose,'walk');
 adapter.observeEngineLine('HIVE_NATIVE_POSE 18 0 36 0 90 28 1',1400);
 assert.equal(adapter.current(1400).pose,'idle');
});
