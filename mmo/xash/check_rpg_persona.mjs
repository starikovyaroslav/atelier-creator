import {test} from 'node:test';
import assert from 'node:assert/strict';
import {ORIGINS,SKILLS,freshPersona,validatePersona,skillPoints,trainSkill,canUseSkill,personaSnapshot} from './view/rpg-persona.mjs';
test('four backgrounds each unlock distinct skill and none blocks baseline',()=>{
 assert.equal(ORIGINS.length,4);assert.equal(SKILLS.length,4);
 for(const o of ORIGINS){
  const p=freshPersona(o.id);assert(validatePersona(p,0));assert(canUseSkill(p,o.skill));
  assert.equal(SKILLS.filter(s=>canUseSkill(p,s.id)).length,1);assert.equal(skillPoints(p,0),0);
 }
});
test('earned skill points cannot be duplicated, overspent, downgraded or forged',()=>{
 const p=freshPersona('clerk');assert.equal(trainSkill(p,'technique',0),null);
 const q=trainSkill(p,'technique',25);assert(q);assert.equal(q.levels.technique,2);assert.equal(p.levels.technique,1);
 assert.equal(skillPoints(q,25),0);assert.equal(trainSkill(q,'observation',25),null);
 assert.equal(trainSkill(q,'unknown',50),null);assert(!validatePersona(q,0));
 assert(!validatePersona({...q,levels:{...q.levels,protocol:0}},25));
 assert(!validatePersona({...q,levels:{...q.levels,unknown:1}},25));
 const r=trainSkill(q,'technique',50);assert.equal(r.levels.technique,3);
 assert.equal(trainSkill(r,'technique',75),null);assert.equal(personaSnapshot(r,75).points,1);
});
