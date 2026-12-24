import {test} from 'node:test';import assert from 'node:assert/strict';
import {shiftEvidence} from './view/shift-evidence.mjs';
import {newShiftSave,shiftState,shiftAppend} from './view/shift-vii-domain.mjs';
import {OBJECTS} from './view/shift-object-contract.mjs';import {ACTIONS} from './design/shift-vii-contract.mjs';
const event=action=>({type:'choice',chapter:'shift-vii',target:ACTIONS.find(a=>a.id===action).target,action,...(OBJECTS[action]?{proof:OBJECTS[action].steps.map(x=>({...x}))}:{})});
const play=ids=>ids.reduce((s,id)=>{const n=shiftAppend(s,event(id));assert(n);return n;},newShiftSave());
test('journal never invents evidence from a mere quest unlock or incomplete route',()=>{const st=shiftState(play(['accept','listen'])),e=shiftEvidence(st);assert.equal(e.records.length,2);assert.equal(e.corroborated,false);assert(e.missing.includes('Исходная печать'));assert.equal(e.canSubmitWitness,false);});
test('social and protocol evidence have independent provenance and persist on replay',()=>{for(const ids of [['accept','listen','worker-copy','confirm-witness'],['accept','read-rule','inspect-seal','archive-copy'],['accept','service-access','record-signal','print-counter-copy']]){const s=play(ids),e=shiftEvidence(shiftState(s));assert(e.corroborated);assert(e.canSubmitLegal);assert.deepEqual(e,shiftEvidence(shiftState(JSON.parse(JSON.stringify(s)))));assert(e.identity.some(x=>e.counter.some(y=>x!==y)));}});
test('different source order produces same independent evidence inventory',()=>{const a=shiftEvidence(shiftState(play(['accept','listen','worker-copy','read-rule','inspect-seal','archive-copy']))),b=shiftEvidence(shiftState(play(['accept','read-rule','inspect-seal','listen','worker-copy','archive-copy'])));assert.deepEqual(a,b);});
