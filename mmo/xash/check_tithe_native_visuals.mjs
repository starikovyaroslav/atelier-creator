import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import layout from './view/tithe-layout.json' with {type:'json'};
import {TITHE_VISUAL_BASE,TITHE_VISUAL_MODES,validateTitheVisualManifest,inspectTitheVisualManifest,prepareTitheVisuals,createTitheVisualController,createNativeTitheDomain} from './view/tithe-native-visuals.mjs';
import {newTitheSave,titheState,titheAppend,TITHE_ACTIONS} from './view/tithe-shift-domain.mjs';
import {FREIGHT_OBJECTS,newFreightWorkbench,advanceFreightWorkbench} from './view/tithe-freight-proof.mjs';
// Genuine locally encoded test-only simple box meshes, distinct texture bytes
// for every mode. They never substitute for authored native art or ship.
import * as THREE from '../../src/vendor/three.module.js';
import {encodeGoldSrcModel} from '../../src/goldsrc/mdl.mjs';
const fixtures=new Map(),entries=[];let variant=0;
for(const [kind,modes] of Object.entries(TITHE_VISUAL_MODES))for(const mode of modes){
 const g=new THREE.BoxGeometry(30,25,20),a=g.attributes.position,n=g.attributes.normal,t=g.attributes.uv,rgba=new Uint8Array(32*32*4);for(let i=0;i<32*32;i++)rgba.set([30+variant*16,60,90,255],i*4);variant++;
 const mesh={name:'test-only-box',position:Float32Array.from(a.array),normal:Float32Array.from(n.array),uv:Float32Array.from(t.array),indices:Uint32Array.from(g.index.array),texture:0};
 const encoded=await encodeGoldSrcModel({version:1,meshes:[mesh],textures:[{width:32,height:32,rgba,masked:false}]},{animated:false,targetTriangles:100});g.dispose();const bytes=encoded.bytes,hash=createHash('sha256').update(bytes).digest('hex'),f=layout.heroProps[kind==='scale'?'westBox':'ledger'].foundation,id='hive_tithe_r7_'+kind+'_'+mode,file=id+'.mdl';fixtures.set(file,Uint8Array.from(bytes));entries.push({kind,mode,id,file,anchor:[(f.x[0]+f.x[1])/2,f.y[1]+.12,(f.z[0]+f.z[1])/2],bytes:bytes.length,triangles:encoded.stats.triangles,sha256:hash});
}
function manifest(){return{version:1,zone:'tithe',entries:structuredClone(entries)};}
const fetcher=async url=>url.endsWith('manifest.json')?{ok:true,json:async()=>manifest()}:{ok:true,arrayBuffer:async()=>fixtures.get(url.split('/').at(-1)).buffer.slice(0)};
const actual=()=>JSON.parse(readFileSync(new URL('./art-pipeline/replay/normal-witness-route.proof.json',import.meta.url))).save;
function event(id,s){const a=TITHE_ACTIONS.find(a=>a.id===id);let proof,c=FREIGHT_OBJECTS[id];if(c){let model=newFreightWorkbench(id,s),last;for(const {verb,field} of c.steps){last=advanceFreightWorkbench(model,verb,field,s);model=last.model;}proof=last.proof;}return{type:'choice',chapter:'tithe',target:a.target,action:id,...(proof?{proof}:{})};}
const apply=(s,id)=>{const n=titheAppend(s,event(id,titheState(s)));assert(n,id);return n;};
const ack=(v,kind,mode)=>v.observe('HIVE_ACTOR_LOADED models/hive/hive_tithe_r7_'+kind+'_'+mode+'.mdl');

test('manifest requires every exact mode/unique ID at the existing physical anchor; absent or wrong data unavailable',async()=>{
 const m=manifest();assert.equal(validateTitheVisualManifest(m,layout).length,11);const bad=structuredClone(m);bad.entries[0].anchor[0]+=.01;assert.throws(()=>validateTitheVisualManifest(bad,layout));
 const missing=structuredClone(m);missing.entries.pop();assert.throws(()=>validateTitheVisualManifest(missing,layout));
 const dupe=structuredClone(m);dupe.entries[1]=dupe.entries[0];assert.throws(()=>validateTitheVisualManifest(dupe,layout));
 assert.deepEqual(await inspectTitheVisualManifest(layout,async()=>({ok:false})),{status:'unavailable'});
 const files=[];const prepared=await prepareTitheVisuals({mkdirTree(){},writeFile:(p,b)=>files.push({p,b})},layout,fetcher);assert.equal(prepared.length,11);assert.equal(files.length,11);assert(files.every(f=>f.b.length>244&&f.p.startsWith('/rodir/valve/models/hive/')));const identical=structuredClone(m);identical.entries[1].sha256=identical.entries[0].sha256;assert.throws(()=>validateTitheVisualManifest(identical,layout));
 const corruptFetcher=async url=>url.endsWith('manifest.json')?{ok:true,json:async()=>manifest()}:{ok:true,arrayBuffer:async()=>{const bad=fixtures.get(url.split('/').at(-1)).slice();bad[230]^=1;return bad.buffer;}};
 await assert.rejects(prepareTitheVisuals({mkdirTree(){},writeFile(){throw Error('must not mount corrupt bytes');}},layout,corruptFetcher),/целостности/);
});
test('controller commands existing hero slots and readiness requires exact native load telemetry, never switches by text or mismatched old state',async()=>{
 const commands=[],v=createTitheVisualController({em:{command:c=>commands.push(c)}},validateTitheVisualManifest(manifest(),layout)),s=titheState(newTitheSave(actual()));
 v.sync(s);assert(commands[0].startsWith('hive_static 0 hive_tithe_r7_scale_idle '));assert(commands[1].startsWith('hive_static 2 hive_tithe_r7_ledger_pending '));assert(!v.ready('scale','idle'));assert(!ack(v,'scale','reading'));assert(!v.ready('scale','idle'));
 assert(ack(v,'scale','idle'));assert(ack(v,'ledger','pending'));assert(v.ready('scale','idle'));v.show('scale','zeroed');assert(!v.ready('scale','idle'));assert(!v.ready('scale','zeroed'));assert.equal(await v.wait('scale','zeroed',{timeout:1}),false);assert(ack(v,'scale','zeroed'));assert(v.ready('scale','zeroed'));v.show('scale','zeroed',{retry:true});assert(v.ready('scale','zeroed'));
});
test('actual native-format visual ACK is required before accepting scale reading, outcome observation or exit (offline adapter test)',()=>{
 const commands=[],v=createTitheVisualController({em:{command:c=>commands.push(c)}},validateTitheVisualManifest(manifest(),layout)),domain=createNativeTitheDomain(v);
 const initial=['tithe-open','tithe-inspect-west','tithe-inspect-east','tithe-witness'].reduce(apply,newTitheSave(actual()));let s=titheState(initial);v.sync(s);assert(!domain.options(s).some(a=>a.id==='tithe-measure'));assert.equal(domain.append(initial,event('tithe-measure',s)),null);
 assert(ack(v,'scale','idle'));assert(ack(v,'ledger','pending'));assert(domain.options(s).some(a=>a.id==='tithe-measure'));
 v.show('scale','reading');assert.equal(domain.append(initial,event('tithe-measure',s)),null);assert(ack(v,'scale','reading'));
 const measured=domain.append(initial,event('tithe-measure',s));assert(measured);v.sync(titheState(measured));assert(ack(v,'scale','recorded'));
 const chosen=domain.append(measured,event('tithe-redistribute',titheState(measured)));assert(chosen);s=titheState(chosen);v.sync(s);
 assert.equal(domain.append(chosen,event('tithe-observe-allocation',s)),null);assert(!domain.options(s).some(a=>a.id==='tithe-observe-allocation'));
 assert(ack(v,'scale','redistribute'));assert.equal(domain.append(chosen,event('tithe-observe-allocation',s)),null);assert(ack(v,'ledger','redistribute'));assert(v.outcomeReady(s));
 const observed=domain.append(chosen,event('tithe-observe-allocation',s));assert(observed);assert.equal(domain.append(observed,event('tithe-exit',titheState(observed))),null);const stock=domain.append(observed,event('tithe-observe-stock',titheState(observed)));assert(stock);const finished=domain.append(stock,event('tithe-exit',titheState(stock)));assert(finished&&titheState(finished).finished);
});
