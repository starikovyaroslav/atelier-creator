import {test} from 'node:test';
import assert from 'node:assert/strict';
import {wormSceneSample,WORM_COUNT,WORM_DURATION} from './view/arrakis-worm-scene.mjs';
test('worm surfaces, reaches monumental scale, remains behind desert boundary, then disappears',()=>{
 let visible=0,maxHeight=0,headVisible=false;
 for(let t=0;t<=WORM_DURATION;t+=100){
  const s=wormSceneSample(t);visible=Math.max(visible,s.segments.length);
  for(const a of s.segments){assert(a.y/36>29);assert(Number.isFinite(a.pitch)&&Math.abs(a.pitch)<=90);assert(Number.isFinite(a.yaw));maxHeight=Math.max(maxHeight,a.z/36);if(a.slot===0)headVisible=true;}
  assert(s.segments.length<=WORM_COUNT);
 }
 assert(headVisible);assert(visible>=4);assert(maxHeight>=12);assert.equal(wormSceneSample(WORM_DURATION).segments.length,0);assert.equal(wormSceneSample(WORM_DURATION).done,true);
});
