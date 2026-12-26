import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';import {pathToFileURL} from 'node:url';
const source=process.env.HIVE_SOURCE||'hive-transport-v59/work/source',moduleUrl=p=>pathToFileURL(resolve(source,p)).href;
const {zipSync}=await import(moduleUrl('node_modules/fflate/esm/index.mjs'));const {createAssetGate}=await import(moduleUrl('mmo/xash/view/asset-gate.mjs'));const {openMaterialTransport,createMaterialTransport,validateMaterialTransport,MATERIAL_TRANSPORT_PROFILE}=await import(moduleUrl('mmo/xash/view/material-transport.mjs'));
const root=process.env.HIVE_STAGE||'hive-transport-shards/qa-shards',base=process.env.HIVE_BASE||'hive-r18/hive-shift-v59-r18-authority-axis-checked-dist',origin='http://127.0.0.1:18889';
const inv=JSON.parse(await readFile(root+'/shift-lab-manifest.json','utf8')),profile=JSON.parse(await readFile(root+MATERIAL_TRANSPORT_PROFILE,'utf8')),sha=b=>createHash('sha256').update(b).digest('hex');
const requests=[];const fetcher=async url=>{const u=new URL(url,origin);assert.equal(u.origin,origin);requests.push(u.pathname);const b=await readFile(root+u.pathname);return{ok:true,arrayBuffer:()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)};};
const g=createAssetGate(inv,{origin,fetcher}),t=await openMaterialTransport(g,{origin});assert(t);
assert.deepEqual(requests,[MATERIAL_TRANSPORT_PROFILE]);
const rows=[];
for(const group of profile.groups){
 const before=t.stats.packsLoaded;
 for(const m of group.members){const path=group.prefix+m.name;assert(t.has('/'+path));const b=await t.read('/'+path),old=await readFile(base+'/'+path);assert.deepEqual(Buffer.from(b),old);assert.equal(sha(b),m.sha256);await t.verifyMounted('/'+path,b);rows.push({path,bytes:b.byteLength,sha256:sha(b)});}
 assert.equal(t.stats.packsLoaded,before+1);
}
assert.equal(t.stats.membersVerified,153);assert.equal(t.stats.mountedVerified,153);assert.equal(t.stats.decodedBytes,profile.decodedBytes);assert.equal(t.stats.mountedBytes,profile.decodedBytes);
assert.equal(requests.length,7);assert(requests.slice(1).every(p=>p.startsWith('/xash/transport/')&&p.endsWith('.zip')));assert(!requests.some(p=>p.endsWith('.tga')));
assert.equal(t.has('https://not-authorized.example/xash/shift/materials/AT_STONE.tga'),false);await assert.rejects(()=>t.read('https://not-authorized.example/xash/shift/materials/AT_STONE.tga'),/absent/);
const first=profile.groups[0],path='/'+first.prefix+first.members[0].name;
const badMounted=(await t.read(path)).slice();badMounted[0]^=1;await assert.rejects(()=>t.verifyMounted(path,badMounted),/Mounted material SHA/);
const corrupt=await readFile(root+'/'+first.archive);corrupt[200]^=1;const tc=createMaterialTransport(profile,{origin,readArchive:async()=>new Uint8Array(corrupt)});await assert.rejects(()=>tc.read(path),/archive integrity/);
const p2=structuredClone(profile);p2.groups[0].members[0].sha256='0'.repeat(64);const tm=createMaterialTransport(p2,{origin,readArchive:async p=>new Uint8Array(await readFile(root+p))});await assert.rejects(()=>tm.read(path),/decoded SHA/);
let invalid=structuredClone(profile);invalid.groups[0].members.push(invalid.groups[0].members[0]);assert.throws(()=>validateMaterialTransport(invalid),/Invalid material transport member/);
invalid=structuredClone(profile);invalid.groups[0].members[0].name='../bad.tga';assert.throws(()=>validateMaterialTransport(invalid),/Invalid material transport member/);
invalid=structuredClone(profile);invalid.groups[0].bytes=49*1024*1024;assert.throws(()=>validateMaterialTransport(invalid),/Invalid material transport group/);
invalid=structuredClone(profile);invalid.groups[0].members[0].bytes=5*1024*1024;assert.throws(()=>validateMaterialTransport(invalid),/Invalid material transport member/);
invalid=structuredClone(profile);invalid.groups[0].bytes=20*1024*1024+1;assert.throws(()=>validateMaterialTransport(invalid),/Invalid material transport group/);
invalid=structuredClone(profile);invalid.groups[1].members.push(invalid.groups[0].members[0]);invalid.groups[1].decodedBytes+=invalid.groups[0].members[0].bytes;invalid.decodedBytes+=invalid.groups[0].members[0].bytes;assert.throws(()=>validateMaterialTransport(invalid),/Duplicate material transport path/);
invalid=structuredClone(profile);invalid.groups[1].id='shift-03';invalid.groups[1].archive='xash/transport/shift-materials-03.zip';assert.throws(()=>validateMaterialTransport(invalid),/Invalid Shift shard set/);
invalid=structuredClone(profile);invalid.groups[0].archive='xash/transport/../bad.zip';assert.throws(()=>validateMaterialTransport(invalid),/Invalid material transport group/);
const oldProfile=JSON.parse(await readFile('hive-transport-v59/hive-shift-v59-packed-checked-dist'+MATERIAL_TRANSPORT_PROFILE,'utf8'));assert.equal(validateMaterialTransport(oldProfile).groups.size,5);
const payload=new Uint8Array([1,2,3,4]),zip=zipSync({'test.tga':payload,'../unexpected.tga':payload}),p3=structuredClone(profile),oldDecoded=p3.groups[0].decodedBytes;
p3.groups[0]={...p3.groups[0],bytes:zip.byteLength,sha256:sha(zip),decodedBytes:payload.length,members:[{name:'test.tga',bytes:payload.length,sha256:sha(payload)}]};p3.decodedBytes+=payload.length-oldDecoded;
const tu=createMaterialTransport(p3,{origin,readArchive:async()=>zip});await assert.rejects(()=>tu.read('/'+p3.groups[0].prefix+'test.tga'),/Unexpected material transport ZIP member/);
const oldInv=JSON.parse(await readFile(base+'/shift-lab-manifest.json','utf8')),oldGate=createAssetGate(oldInv,{origin,fetcher:()=>{throw Error('Old stage should not request transport profile')}});assert.equal(await openMaterialTransport(oldGate,{origin}),null);
const proof={status:'PASS',logicalMembers:153,exactBytes:profile.decodedBytes,requestedOnlyPhysicalZipArchives:requests.slice(1),groupsLoadedOnDemand:6,allDecodedBytesExact:true,allMountedVerificationExact:true,physicalProfileAndPacksVerified:true,corruptionAndPathTraversalRejected:true,oldUnpackedInventoryFallback:true,rows};await writeFile(process.env.HIVE_PROOF||'hive-transport-shards/transport-js-proof.json',JSON.stringify(proof,null,2)+'\n');console.log({status:proof.status,logicalMembers:proof.logicalMembers,bytes:proof.exactBytes,requests});
