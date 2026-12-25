import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';import {prepareArrakisCompound,createArrakisCompound} from '../../view/arrakis-compound.mjs';
const m=JSON.parse(await readFile(new URL('./compound/manifest.json',import.meta.url)));const mounted=new Map,fs={mkdirTree(){},writeFile:(k,v)=>mounted.set(k,v)};
const fetcher=async url=>new Response(await readFile(new URL('./compound/'+url.split('/').at(-1),import.meta.url)));
const entries=await prepareArrakisCompound(fs,fetcher);assert.equal(entries.length,4);assert.equal(mounted.size,4);
const body={dataset:{}},c=createArrakisCompound(entries,body),commands=[];for(let i=0;i<1000;i++)c.draw(v=>commands.push(v));assert.equal(commands.length,4000);assert.equal(body.dataset.arrakisCompoundFrames,'1000');assert.equal(body.dataset.arrakisCompoundCommands,'4000');for(const e of entries)assert(c.observe('HIVE_ACTOR_LOADED models/hive/'+e.file));assert.equal(body.dataset.arrakisCompound,'loaded');
const fail=new Map,bad={mkdirTree(){},writeFile:(k,v)=>fail.set(k,v)};
await assert.rejects(prepareArrakisCompound(bad,async url=>url.endsWith('manifest.json')?new Response(JSON.stringify({...m,entries:m.entries.map((e,i)=>i===0?{...e,slot:42}:e)})):fetcher(url)));assert.equal(fail.size,0);
await assert.rejects(prepareArrakisCompound(bad,async url=>url.endsWith('roof_main.mdl')?new Response(new Uint8Array(m.entries[0].bytes)):fetcher(url)));assert.equal(fail.size,0);
console.log(JSON.stringify({status:'pass',modelFiles:4,verifiedCommands:commands.length,actualAckRequired:true,slotAttackRejected:true,corruptionRejected:true,allOrNoneMount:true}));
