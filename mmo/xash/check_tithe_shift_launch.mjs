import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {SHIFT_SAVE_KEY} from './view/shift-vii-domain.mjs';
import {TITHE_SAVE_KEY,readTithe} from './view/tithe-shift-domain.mjs';
import {inspectShiftTitheTransition,enterShiftTithe,SHIFT_R7_URL,TITHE_R7_URL} from './view/tithe-shift-launch.mjs';
import {FREIGHT_OBJECTS} from './view/tithe-freight-proof.mjs';
import {freightObjectFields} from './view/tithe-freight-ui.mjs';
const shift=id=>JSON.parse(readFileSync(new URL('./art-pipeline/replay/normal-'+id+'-route.proof.json',import.meta.url))).save;
function store(data={}){const d=new Map(Object.entries(data));return{getItem:k=>d.get(k)??null,setItem:(k,v)=>d.set(k,String(v)),removeItem:k=>d.delete(k),d};}
test('no transition without observed completed Shift; probe does not mutate prior storage',()=>{
 const s=store();assert.equal(inspectShiftTitheTransition(s).status,'unavailable');assert.equal(enterShiftTithe(s).status,'unavailable');
 const old=shift('witness');old.history.pop();s.setItem(SHIFT_SAVE_KEY,JSON.stringify(old));assert.equal(enterShiftTithe(s).status,'unavailable');
 const noObs=shift('witness');for(const h of noObs.history)delete h.observation;s.setItem(SHIFT_SAVE_KEY,JSON.stringify(noObs));assert.equal(enterShiftTithe(s).status,'legacy-unobserved');assert.equal(s.getItem(TITHE_SAVE_KEY),null);
});
test('actual Shift source enters only on explicit action; same source resumes exact; conflict refusal and archive exact',()=>{
 const w=shift('witness'),l=shift('legal'),raw=JSON.stringify(w),s=store({[SHIFT_SAVE_KEY]:raw});assert.equal(inspectShiftTitheTransition(s).status,'new');assert.equal(s.getItem(TITHE_SAVE_KEY),null);
 assert.deepEqual(enterShiftTithe(s),{status:'ready',url:TITHE_R7_URL});assert.equal(s.getItem(SHIFT_SAVE_KEY),raw);assert.deepEqual(readTithe(s).save.source.save,w);
 const t=s.getItem(TITHE_SAVE_KEY);assert.equal(inspectShiftTitheTransition(s).status,'resume');assert.deepEqual(enterShiftTithe(s),{status:'ready',url:TITHE_R7_URL});assert.equal(s.getItem(TITHE_SAVE_KEY),t);
 s.setItem(SHIFT_SAVE_KEY,JSON.stringify(l));assert.equal(inspectShiftTitheTransition(s).status,'conflict');assert.equal(enterShiftTithe(s).status,'conflict');assert.equal(s.getItem(TITHE_SAVE_KEY),t);assert.equal([...s.d.keys()].filter(k=>k.startsWith(TITHE_SAVE_KEY+'.backup.')).length,0);
 assert.equal(enterShiftTithe(s,{confirmed:true}).status,'ready');assert.deepEqual(readTithe(s).save.source.save,l);assert.equal([...s.d.entries()].filter(([k,v])=>k.startsWith(TITHE_SAVE_KEY+'.backup.')&&v===t).length,1);assert.equal(s.getItem(SHIFT_SAVE_KEY),JSON.stringify(l));
});
test('feature is opt-in and does not change debug or legacy query',()=>{
 const s=new URL(SHIFT_R7_URL,'https://example.test'),t=new URL(TITHE_R7_URL,'https://example.test');assert.equal(s.searchParams.get('tithe'),'1');assert.equal(s.searchParams.get('shift-story'),'1');assert.equal(s.searchParams.get('debug'),null);assert.equal(t.searchParams.get('chapter'),'tithe');assert.equal(t.searchParams.get('shift-continuation'),'1');assert.equal(t.searchParams.get('debug'),null);
});
test('all typed workbench steps have real named controls, not answer-choice quiz',()=>{
 for(const [id,c] of Object.entries(FREIGHT_OBJECTS)){const fields=freightObjectFields(id);assert(fields?.length,id);for(const step of c.steps)assert(fields.some(f=>f.verb===step.verb&&f.id===step.field),id+':'+step.field);}
 assert(freightObjectFields('tithe-reconcile').some(f=>f.verb==='mark'&&f.id==='b04-reference'));
 assert.equal(freightObjectFields('tithe-witness'),null);
});
