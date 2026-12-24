import {test} from 'node:test';import assert from 'node:assert/strict';import {shiftGoal} from './view/shift-ui.mjs';
const opts=(...ids)=>ids.map(id=>({id}));
test('objective derives from real available actions without revealing an unavailable ending',()=>{
 assert.match(shiftGoal({used:{}},[],false),/регистратора/);
 assert.match(shiftGoal({used:{accept:true,listen:true}},opts('worker-copy'),false),/копию/);
 assert.match(shiftGoal({used:{accept:true}},opts('archive-copy'),false),/архиве/);
 assert.match(shiftGoal({used:{accept:true}},opts('legal'),false),/регистратору/);
 assert.match(shiftGoal({used:{},decision:'witness'},[],false),/открытия/);
 assert.match(shiftGoal({used:{ration:true},decision:'legal'},[],true),/выходу/);
});
