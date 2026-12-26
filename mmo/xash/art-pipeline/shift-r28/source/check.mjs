import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {loadWeighHall,activateWeighHall,weighHallLight} from './candidate/mmo/xash/view/shift-weigh-hall.mjs';
import {activateShiftIndustrial} from './candidate/mmo/xash/view/shift-industrial-runtime.mjs';
import {activateShiftGallery} from './candidate/mmo/xash/view/shift-gallery-runtime.mjs';
import {activateShiftIndustrial as oldIndustrial} from './baseline/mmo/xash/view/shift-industrial-runtime.mjs';
import {activateShiftGallery as oldGallery} from './baseline/mmo/xash/view/shift-gallery-runtime.mjs';
import {CHAPTER_LIGHTS} from './candidate/mmo/xash/view/hive-chapter-lights.mjs';
globalThis.document={body:{dataset:{}}};
const cmd=[],files=new Map(),engine={em:{command:t=>cmd.push(t)}},fs={mkdirTree(){},writeFile:(n,v)=>files.set(n,v)};
const data=p=>readFileSync('qa-r28-v67'+p),fetcher=async p=>new Response(data(p));
const badCases=[];
for(const file of ['counter','west','east','rose','piers']){
 await assert.rejects(loadWeighHall(fs,async p=>{const raw=data(p);if(p.endsWith(file+'.mdl'))raw[1701]^=1;return new Response(raw)}));assert.equal(files.size,0);badCases.push('altered '+file);
}
for(const field of ['slot','anchorNative','parts','bounds','sha256','bspSha256']){
 await assert.rejects(loadWeighHall(fs,async p=>{let raw=data(p);if(p.endsWith('manifest.json')){const m=JSON.parse(raw);m.entries[0][field]='tampered';raw=JSON.stringify(m)}return new Response(raw)}));assert.equal(files.size,0);badCases.push('manifest '+field);
}
const list=await loadWeighHall(fs,fetcher);
assert.equal(files.size,5);
oldIndustrial(engine);oldGallery(engine);const before=cmd.splice(0);
activateShiftIndustrial(engine);activateShiftGallery(engine);assert.deepEqual(cmd.splice(0),before);
activateShiftIndustrial(engine,true);activateShiftGallery(engine,true);activateWeighHall(engine,list);
const map=lines=>new Map(lines.map(s=>[+s.split(' ')[1],s]));
const a=map(before),b=map(cmd),changed=[...b.keys()].filter(k=>b.get(k)!==a.get(k));
assert.deepEqual(changed,[37,41,42,45,46]);assert.equal(cmd.length,b.size);assert.equal(a.size,b.size);
const after=cmd.splice(0);
let state=false;
for(const z of [12,-4.6,-7.3,-8.6,-10,-21,-25,-8,-7.3,-6,14])state=weighHallLight(engine,{x:0,y:0,z},state);
assert(!state);assert.equal(cmd.length,6);assert.equal(document.body.dataset.weighHallLighting,'original');const original=cmd.slice();
assert.equal(weighHallLight(engine,{x:NaN,y:0,z:-12},false),false);assert.equal(cmd.length,6);
assert.equal(weighHallLight(engine,{x:0,y:1.6,z:-16},false),true);assert.equal(document.body.dataset.weighHallLighting,'hall');assert.equal(cmd.length,9);
assert.equal(weighHallLight(engine,{x:0,y:1.6,z:-16},true),true);assert.equal(cmd.length,9);
assert.equal(weighHallLight(engine,{x:0,y:1.6,z:-6},true),false);assert.equal(document.body.dataset.weighHallLighting,'original');assert.equal(cmd.length,12);assert.deepEqual(cmd.slice(6),original);
for(let i=0;i<3;i++){
 const [x,y,z,r,g,b,d]=CHAPTER_LIGHTS['shift-reconstruction'][i];
 assert.equal(cmd[3+i],'hive_chapter_light '+[i,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),r,g,b,d].join(' '));
}
const r={scope:'real JS, local read of staged Studio files, recorded C commands without WASM',rejectedDamaged:true,badCases,changed,before,after,lights:cmd,originalLightsRestored:true};
writeFileSync('proof/controller.json',JSON.stringify(r,null,2));console.log(changed,cmd);
