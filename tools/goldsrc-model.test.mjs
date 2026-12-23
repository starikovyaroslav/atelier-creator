import assert from 'node:assert/strict';
import {test} from 'node:test';
import {encodeGoldSrcModel,quantizeTexture} from '../src/goldsrc/mdl.mjs';
const sample = () => ({
 version:1, state:{height:168}, meshes:[{name:'triangle',position:new Float32Array([0,0,0,2,0,0,0,0,2]),normal:new Float32Array([0,-1,0,0,-1,0,0,-1,0]),uv:new Float32Array([0,0,1,0,0,1]),indices:new Uint32Array([0,1,2]),texture:0}],
 textures:[{width:2,height:2,rgba:new Uint8Array([255,20,10,255,0,255,0,255,0,0,255,0,255,255,255,255]),masked:true,fullbright:false}]
});
test('palette reserves index 255 only for masked transparent pixels',()=>{
 const t=quantizeTexture(sample().textures[0]);assert.equal(t.indexed[2],255);assert.ok([t.indexed[0],t.indexed[1],t.indexed[3]].every(x=>x!==255));assert.deepEqual([...t.palette.slice(765)],[0,0,255]);
});
test('Studio model v10 layout, geometry, triangles, texture, bone and sequence', async()=>{
 const {bytes,stats}=await encodeGoldSrcModel(sample(),{animated:false});const d=new DataView(bytes.buffer);const i=o=>d.getInt32(o,true);
 assert.equal(new TextDecoder().decode(bytes.slice(0,4)),'IDST');assert.equal(i(4),10);assert.equal(i(72),bytes.length);
 assert.equal(i(140),1);assert.equal(i(164),1);assert.equal(i(180),1);assert.equal(i(204),1);
 const body=i(208),model=i(body+72),mesh=i(model+76),tris=i(mesh+4);assert.equal(i(model+80),3);assert.equal(i(mesh),1);assert.equal(d.getInt16(tris,true),3);assert.equal(d.getInt16(tris+26,true),0);
 const tex=i(184);assert.equal(i(tex+64),64);assert.equal(i(tex+68),2);assert.equal(i(tex+72),2);assert.equal(bytes[i(tex+76)+2],255);
 assert.deepEqual(stats,{triangles:1,parts:1,vertices:3,textures:1,bones:1,sequences:1});
});
test('rejects invalid snapshots and out-of-range geometry',async()=>{
 const s=sample();s.meshes[0].indices[0]=4;await assert.rejects(encodeGoldSrcModel(s),/Индекс/);
});
test('rigged model has independent idle and walk sequences and non-root attachment indices',async()=>{
 const s=sample();s.meshes[0].position.set([0,0,0,20,0,45,0,0,72]);
 const {bytes,stats}=await encodeGoldSrcModel(s);
 assert.ok(stats.bones>10);assert.equal(stats.sequences,10);
 const d=new DataView(bytes.buffer),i=o=>d.getInt32(o,true);
 const seq=i(168),walk=seq+176;
 assert.equal(new TextDecoder().decode(bytes.slice(walk,walk+4)),'walk');assert.equal(i(walk+56),25);
 const model=i(i(208)+72),vertBone=i(model+84);assert.ok(bytes.slice(vertBone,vertBone+3).some(b=>b>0));
 const {selectModelAnimation}=await import('../src/goldsrc/transfer.mjs');
 const changed=selectModelAnimation(bytes,'walk');assert.equal(new TextDecoder().decode(changed.slice(seq,seq+4)),'walk');
 assert.equal(new TextDecoder().decode(bytes.slice(seq,seq+4)),'idle');
});
test('BSP model replacement is fixed-width and does not modify source bytes',async()=>{
 const {patchLabMapModel}=await import('../src/goldsrc/map.mjs');
 const {readFile}=await import('node:fs/promises');
 const raw=new Uint8Array(await readFile(new URL('../wasm-lab/game/maps/atelier_lab.bsp',import.meta.url)));
 const next=patchLabMapModel(raw,'models/atelier_000012.mdl');
 const str=new TextDecoder().decode(next),prev=new TextDecoder().decode(raw);
 assert.equal(raw.length,next.length);assert.ok(str.includes('models/atelier_000012.mdl'));assert.ok(prev.includes('models/atelier_statue.mdl'));
 assert.throws(()=>patchLabMapModel(raw,'../bad'),/Некорректный/);
});
test('third-person copy rotates and shifts only player model root/bounds, retains gallery model',async()=>{
 const s=sample();s.meshes[0].position.set([0,0,0,20,0,45,0,0,72]);
 const {bytes,stats}=await encodeGoldSrcModel(s);assert.equal(stats.sequences,10);
 const {asPlayerModel}=await import('../src/goldsrc/transfer.mjs');
 const player=asPlayerModel(bytes),d=new DataView(bytes.buffer),p=new DataView(player.buffer),root=d.getInt32(144,true);
 assert.ok(Math.abs(p.getFloat32(root+72,true)-d.getFloat32(root+72,true)+36)<.001);
 assert.ok(Math.abs(p.getFloat32(root+84,true)-d.getFloat32(root+84,true)+Math.PI/2)<.001);
 assert.notEqual(p.getFloat32(root+84,true),d.getFloat32(root+84,true));
 assert.equal(p.getInt32(164,true),10);
});
