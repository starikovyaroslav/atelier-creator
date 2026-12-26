import {readFile} from 'node:fs/promises';
import {webcrypto} from 'node:crypto';
import {strict as assert} from 'node:assert';
import {loadShiftRecordsKit,activateShiftRecordsKit} from '../runtime/shift-r19-records-kit.mjs';
globalThis.crypto??=webcrypto;globalThis.document={body:{dataset:{}}};
const manifest=JSON.parse(await readFile(new URL('../kit/native/manifest.json',import.meta.url),'utf8'));
const bin=new Map(await Promise.all(manifest.entries.map(async e=>[e.file,new Uint8Array(await readFile(new URL('../kit/native/'+e.file,import.meta.url)))])));
const fsMock=()=>{const writes=[];return {writes,mkdirTree(p){assert.equal(p,'/rodir/valve/models/hive')},writeFile(p,b){writes.push([p,b])}}};
const fetcher=(bad='')=>async p=>{
 const name=p.split('/').at(-1);assert(p.startsWith('/xash/shift/records-kit/'));
 if(name==='manifest.json'){
  const clone=structuredClone(manifest);if(bad==='slot')clone.entries[0].slot=7;if(bad==='reorder')clone.entries.reverse();if(bad==='sha')clone.entries[1].sha256='0'.repeat(64);
  return {ok:true,json:async()=>clone};
 }
 const data=bin.get(name);assert(data);const clone=new Uint8Array(data);
 if(bad==='tamper'&&name===manifest.entries[1].file)clone[100]^=1;
 return {ok:true,arrayBuffer:async()=>clone.buffer};
};
const fs=fsMock(),entries=await loadShiftRecordsKit(fs,fetcher());assert.deepEqual(entries,manifest.entries);assert.equal(fs.writes.length,3);
const commands=[];activateShiftRecordsKit({em:{command(x){commands.push(x)}}},entries);assert.equal(globalThis.document.body.dataset.shiftR19RecordsCount,'3');
assert.deepEqual(commands.map(c=>Number(c.split(' ')[1])),[36,18,17]);assert(commands.every(c=>c.startsWith('hive_static ')));
for(const bad of ['slot','reorder','sha','tamper']){const f=fsMock();await assert.rejects(loadShiftRecordsKit(f,fetcher(bad)));assert.equal(f.writes.length,0);}
console.log(JSON.stringify({status:'PASS',normal:entries.length,commands,mutationsRejectedBeforeMount:4}));
