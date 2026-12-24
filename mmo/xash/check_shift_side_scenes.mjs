import {test} from 'node:test';import assert from 'node:assert/strict';
import {newShiftSave,shiftAppend,shiftState,shiftAvailable} from './view/shift-vii-domain.mjs';
import {shiftEvidence} from './view/shift-evidence.mjs';
const event=(target,action)=>({type:'choice',chapter:'shift-vii',target,action});
test('optional native-target story only records flavor, no currency, XP, gate facts or duplicate',()=>{
 let save=newShiftSave();save=shiftAppend(save,event('clerk','accept'));assert(save);
 assert(!shiftAvailable(shiftState(save)).some(a=>a.optional));
 save=shiftAppend(save,event('worker','listen'));assert(save);const before=shiftState(save),after=shiftAppend(save,event('worker','ivo-home'));assert(after);
 const next=shiftState(after);assert.deepEqual(next.progress,before.progress);assert.deepEqual(next.facts,before.facts);assert.equal(next.decision,null);assert.equal(shiftAppend(after,event('worker','ivo-home')),null);
 const old=shiftEvidence(before),newer=shiftEvidence(next);assert.equal(newer.canSubmitLegal,old.canSubmitLegal);assert.equal(newer.canSubmitWitness,old.canSubmitWitness);assert(newer.records.some(r=>r.id==='ivo-home'&&r.claims.length===0));
});
