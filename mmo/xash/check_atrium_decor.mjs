import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import layout from './view/atrium-decor-layout.json' with {type:'json'};
import {validateDecor} from './view/atrium-decor.mjs';
const base=new URL('./.build/atrium-decor/',import.meta.url),manifest=JSON.parse(readFileSync(new URL('manifest.json',base)));
test('original decor models have verified IDST identity and explicit triangle budgets',()=>{
 assert(validateDecor(manifest));const invalid=structuredClone(manifest);invalid.placements[0].anchor[0]=0;assert(!validateDecor(invalid));assert.equal(manifest.version,1);assert.deepEqual(manifest.placements,layout.placements);
 assert.equal(manifest.entries.length,3);let tris=0;
 for(const e of manifest.entries){
  const bytes=readFileSync(new URL(e.file,base)),d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  assert.equal(bytes.subarray(0,4).toString(),'IDST');assert.equal(d.getInt32(4,true),10);assert.equal(d.getInt32(72,true),bytes.length);
  assert.equal(createHash('sha256').update(bytes).digest('hex'),e.sha256);assert.equal(bytes.length,e.bytes);
  assert(e.triangles<=1800&&e.triangles>0);tris+=e.triangles;
  assert(e.bounds.every(a=>a.length===3&&a.every(Number.isFinite)));
 }
 assert(tris<3000);
});
test('art placement is explicitly outside primary player path or above head level',()=>{
 const used=new Set();
 for(const p of layout.placements){
  assert(!used.has(p.id));used.add(p.id);assert([0,60,90,270,300].includes(p.nativeYaw));
  const e=manifest.entries.find(e=>e.id===p.model);assert(e);
  const [x,y,z]=p.anchor;assert(Math.abs(x)<18&&Math.abs(z)<28&&y>4.5);
  if(p.model==='atrium_banner'||p.model==='atrium_carriage'){const deck=p.id==='banner-service'?7.5:p.model==='atrium_carriage'?7.5:4.5;assert(y+e.bounds[0][2]/36>deck+2.0);}
  if(p.model==='atrium_lantern')assert(x< -12.4||x> -7.8);
  if(p.id==='lantern-landing'||p.id==='lantern-passage'||p.id==='lantern-arrival'){
   // Facing +x: attachment is about 0.32m behind the model centre;
   // inner pilaster face at -13.55. Decorative lamp remains outside lane.
   assert(Math.abs((x-.32)-(-13.55))<.08);
  }
 }
});
