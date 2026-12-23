import test from 'node:test';
import assert from 'node:assert/strict';
import {deckMap,observedDeck,activeMapTargets} from './view/arrival-map.mjs';
test('schematic follows observed deck and does not invent a position',()=>{
 assert.equal(observedDeck(null),null);
 assert.equal(observedDeck({y:0}).id,'cargo');
 assert.equal(observedDeck({y:4.5}).id,'landing');
 assert.equal(observedDeck({y:7.5}).id,'service');
 assert.equal(observedDeck({y:6}).onStair,true);
 const pose={x:12.15,z:-7.2,y:7.5,yaw:Math.PI};
 const upper=deckMap('service',{stage:'investigate',flags:{hasEvidence:true,auditReady:false}},pose);
 assert.deepEqual(upper.player,{...pose,onStair:false});assert.equal(upper.pins[0].id,'engineer');
 assert.equal(deckMap('landing',{stage:'arrival'},pose).player,null);
 assert.equal(deckMap('cargo',{stage:'arrival'},null).route.length,0);
});
test('map markers are derived from chapter stage and evidence, not all interactables',()=>{
 const ids=s=>activeMapTargets(s).map(x=>x.id);
 assert.deepEqual(ids({stage:'arrival'}),['clerk']);
 assert.deepEqual(ids({stage:'investigate',flags:{hasEvidence:false}}),['worker','terminal']);
 assert.deepEqual(ids({stage:'investigate',flags:{hasEvidence:true,auditReady:false}}),['engineer','archive']);
 assert.deepEqual(ids({stage:'investigate',flags:{hasEvidence:true,auditReady:true}}),['clerk']);
 assert.deepEqual(ids({stage:'permit'}),['ration']);
 assert.deepEqual(ids({stage:'permit',flags:{rationReady:true}}),['exit']);
 assert.deepEqual(ids({stage:'complete'}),[]);
});
test('service bypass and stairs use authored dimensions',()=>{
 const a=deckMap('landing',{stage:'investigate',flags:{hasEvidence:true}},null);
 assert.deepEqual(a.route.slice(0,3),[[-10,9],[-7.8,9],[-5.6,9]]);
 assert.equal(a.stairs.steps,10);assert.equal(a.pins.length,0);
 assert(a.zones.some(z=>z.id==='crossing'));
 const b=deckMap('service',{},null);assert(b.zones.some(z=>z.id==='upper-bridge'));assert.equal(b.route.at(-1)[1],-6.1);
});
