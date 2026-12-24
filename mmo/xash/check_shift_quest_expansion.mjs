import {test} from 'node:test';
import assert from 'node:assert/strict';
import {newShiftSave,shiftState,readShift,writeShift} from './view/shift-vii-domain.mjs';
import {createShiftPlayableDomain} from './view/shift-playable-domain.mjs';
import {shiftMapProjection} from './view/shift-map.mjs';
import {shiftGoal} from './view/shift-ui.mjs';
import {ACTIONS} from './design/shift-vii-contract.mjs';
import {OBJECTS} from './view/shift-object-contract.mjs';
const domain=createShiftPlayableDomain(),legacy=createShiftPlayableDomain({optional:false});
const event=id=>({type:'choice',chapter:'shift-vii',target:ACTIONS.find(a=>a.id===id).target,action:id,...(OBJECTS[id]?{proof:OBJECTS[id].steps.map(x=>({...x}))}:id==='record-signal'?{proof:{channel:'B',multiplier:2,confirmed:true}}:{})});
function play(ids){return ids.reduce((s,id)=>{const n=domain.append(s,event(id));assert(n,id);return n},newShiftSave())}
test('four authored side stories are normal options and never add quest rewards, facts or gate permissions',()=>{
 for(const [prior,id] of [[['accept','listen'],'ivo-home'],[['accept','service-access'],'rem-blackout'],[['accept','listen','worker-copy'],'witness-risk'],[['accept','read-rule'],'registry-deduction']]){
  const save=play(prior),s=shiftState(save);
  assert(domain.options(s).some(o=>o.id===id));assert(!legacy.options(s).some(o=>o.id===id));
  const n=domain.append(save,event(id));assert(n);const after=shiftState(n);
  for(const key of ['facts','progress','decision','finished'])assert.deepEqual(after[key],s[key]);
  assert(!domain.options(after).some(o=>o.id===id));assert(!domain.append(n,event(id)));
 }
});
test('public archive persists known rooms without revealing service or ration',()=>{
 const save=play(['accept','read-rule','registry-deduction','inspect-seal','archive-copy']);
 const data=new Map(),storage={getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v)};
 assert(writeShift(storage,save));const restored=readShift(storage);assert.equal(restored.status,'ready');
 const map=shiftMapProjection(restored.state,[],{x:0,y:0,z:24});
 assert.deepEqual(map.zones.map(z=>z.id),['entry','plaza','public-gallery','public-archive']);
});
test('public independent record plus Ivo testimony legitimately unlock witness without forced social copy',()=>{
 const incomplete=play(['accept','read-rule','inspect-seal','archive-copy']),s=shiftState(incomplete);
 assert(!domain.options(s).some(o=>o.id==='witness'));
 const heard=domain.append(incomplete,event('listen')),state=shiftState(heard);
 assert(domain.options(state).some(o=>o.id==='witness'));assert(!state.used['worker-copy']&&!state.used['confirm-witness']);
 assert(!shiftGoal(state,domain.options(state),false).includes('Не найден'));
 const n=domain.append(heard,event('witness'));assert(n);assert.equal(shiftState(n).decision,'witness');
});
