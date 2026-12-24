import {test} from 'node:test';
import assert from 'node:assert/strict';
import layout from './view/atrium-layout.json' with {type:'json'};
import {validateZone,actorRoster,interactionPositions} from './view/zone-contract.mjs';
import {ARRIVAL_TARGETS} from './view/arrival-content.mjs';
const clone=()=>structuredClone(layout);
test('single layout generates NPC slots and interaction coordinates',()=>{
 assert.equal(validateZone(layout).map,'hive_atrium_vii');
 const positions=interactionPositions(layout);
 for(const [id,p] of Object.entries(positions))assert.deepEqual(p,{x:ARRIVAL_TARGETS[id].x,y:ARRIVAL_TARGETS[id].y,z:ARRIVAL_TARGETS[id].z});
 assert.deepEqual(actorRoster(layout)[0],['prefect',-10,4.5,2.8,0,'clerk']);
 assert.equal(actorRoster(layout).length,9);
 assert.deepEqual(actorRoster(layout)[7],['enginseer',12.8,7.5,-9,Math.PI/2,'upper']);
});
test('invalid floors, out-of-bounds anchors and drift from real props fail',()=>{
 let l=clone();l.interactions[0].position[1]=7.5;assert.throws(()=>validateZone(l),/interaction area/);
 l=clone();l.actors[0].target='missing';assert.throws(()=>validateZone(l),/Invalid actor/);
 l=clone();l.interactions.find(t=>t.id==='ration').position[2]=-18;assert.throws(()=>validateZone(l),/not tied to prop/);
 l=clone();l.actors[1].id=l.actors[0].id;assert.throws(()=>validateZone(l),/actor IDs/);
 l=clone();l.stair.rise=2;assert.throws(()=>validateZone(l),/stair/);
});
