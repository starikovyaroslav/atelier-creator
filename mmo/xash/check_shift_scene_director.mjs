import {test} from 'node:test';import assert from 'node:assert/strict';
import {createShiftScene} from './view/shift-scene-director.mjs';
test('director only stages committed observed native outcomes, never mutates state',()=>{
 const s={decision:'witness',used:{witness:true}},before=structuredClone(s);
 assert.equal(createShiftScene('witness',s),null);assert.equal(createShiftScene('legal',s,{gateNative:true}),null);assert.equal(createShiftScene('ration',s,{gateNative:true}),null);
 const scene=createShiftScene('witness',s,{gateNative:true});assert.equal(scene.duration,6900);assert.match(scene.sample(2500).caption,/ИВО/);assert.deepEqual(scene.sample(6900).view,null);assert.deepEqual(s,before);
 const other=createShiftScene('legal',{decision:'legal',used:{legal:true}},{gateNative:true});assert.notEqual(other.sample(2500).caption,scene.sample(2500).caption);
 assert(createShiftScene('ration',{...s,used:{ration:true}},{gateNative:true}));
});
test('authored camera cuts stay finite and in physical map, track local actor only',()=>{
 const scene=createShiftScene('witness',{decision:'witness'},{gateNative:true});
 for(let t=0;t<6900;t+=100){const q=scene.sample(t,[{id:'worker',x:-4,y:0,z:8}]);assert(q.view.length===5&&q.view.every(Number.isFinite));assert(Math.abs(q.view[0])<18*36&&Math.abs(q.view[1])<28*36&&q.view[2]>36&&q.view[2]<6*36);}
 assert.deepEqual(scene.sample(2500,[{id:'worker',x:-18,y:3,z:23}]).view,scene.sample(2500).view);
});
