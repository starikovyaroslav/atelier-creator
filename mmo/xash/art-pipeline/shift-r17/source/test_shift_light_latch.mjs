import assert from 'node:assert/strict';
import {NativeMotionSample} from '../../../view/native-motion.mjs';
import {shiftQueueLightingAt} from '../../../view/hive-chapter-lights.mjs';
import {shiftServiceLightingAt} from '../../../view/shift-r15-performance.mjs';
const motion=new NativeMotionSample({x:[-18,18],y:[0,16],z:[-28,28]});
const service={x:[7.2,17.8],z:[-7.5,24]};let queue=false,svc=false,changes=[];
const update=t=>{const position=motion.current(t);if(position){const q=shiftQueueLightingAt(position),s=shiftServiceLightingAt(position,service);if(q!==queue||s!==svc)changes.push({t,q,s});queue=q;svc=s;}return [queue,svc];};
function pose(x,z,at,height=28){assert(motion.observeEngineLine('HIVE_NATIVE_POSE '+[x*36,-z*36,36,0,90,height,1].join(' '),at));}
assert.deepEqual(update(0),[false,false]);pose(-3.14,7.53,100);assert.deepEqual(update(101),[true,false]);
assert.equal(motion.current(600),null);assert.deepEqual(update(600),[true,false]);assert.deepEqual(update(5000),[true,false]);
pose(-3.14,7.53,5100,19);assert.equal(motion.current(5101),null);assert.deepEqual(update(5101),[true,false]);
pose(0,9.4,5200);assert.deepEqual(update(5201),[false,false]);
pose(11.5,9.4,5300);assert.deepEqual(update(5301),[false,true]);assert.equal(motion.current(6000),null);assert.deepEqual(update(6000),[false,true]);
pose(11.5,9.4,6100);assert.deepEqual(update(6101),[false,true]);pose(0,-3.5,6200);assert.deepEqual(update(6201),[false,false]);
assert.deepEqual(changes.map(x=>[x.q,x.s]),[[true,false],[false,false],[false,true],[false,false]]);
console.log(JSON.stringify({status:'PASS',scope:'presentation-only latch on confirmed native sample; stale or transitional sample retains last membership, actual outside restoration; strict interaction freshness unchanged',changes}));
