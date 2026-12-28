// World-scoped, exact-byte material transport. Compression is only delivery:
// native engine receives the same original TGA bytes, paths, and palettes.
// No untrusted path aliases, external origin, or arbitrary archive loading.
import {unzipSync} from 'fflate';
export const MATERIAL_TRANSPORT_PROFILE='/xash/transport/material-packs.json';
const GROUPS=Object.freeze({
 shift:['xash/shift/materials/','xash/transport/shift-materials.zip'],
 arrakis:['xash/worlds/arrakis/basin/materials/','xash/transport/arrakis-materials.zip'],
 sky:['xash/worlds/arrakis/basin/sky/','xash/transport/arrakis-sky.zip'],
 atrium:['xash/atrium/materials/','xash/transport/atrium-materials.zip'],
 lab:['xash/lab/materials/','xash/transport/lab-materials.zip']
});
const HEX=/^[a-f0-9]{64}$/,TGA=/^[A-Za-z0-9_]+\.tga$/,MAX_ENTRY=4*1024*1024,MAX_PACK=48*1024*1024,MAX_DECODED=96*1024*1024,MAX_SHARD=20*1024*1024,MAX_SHIFT_SHARDS=8;
const r42MaterialDigest=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
function exactSize(n,max){return Number.isSafeInteger(n)&&n>0&&n<=max;}
export function validateMaterialTransport(data){
 const sharded=data?.version===2&&data.format==='exact-tga-deflate-v2';
 if(!sharded&&(data?.version!==1||data.format!=='exact-tga-deflate-v1')||!Array.isArray(data.groups)||data.groups.length<(sharded?6:5)||data.groups.length>(sharded?4+MAX_SHIFT_SHARDS:5))throw Error('Invalid material transport profile');
 const aliases=new Map(),groups=new Map(),shiftShards=new Set();let total=0,shiftDecoded=0,shiftMembers=0;
 for(const g of data.groups){
  const shard=sharded&&/^shift-0[1-8]$/.test(g.id),expected=shard?[GROUPS.shift[0],`xash/transport/shift-materials-${g.id.slice(-2)}.zip`]:Object.hasOwn(GROUPS,g.id)?GROUPS[g.id]:null;if(!expected||sharded&&g.id==='shift'||groups.has(g.id)||g.prefix!==expected[0]||g.archive!==expected[1]||!exactSize(g.bytes,sharded?MAX_SHARD:MAX_PACK)||!HEX.test(g.sha256)||!exactSize(g.decodedBytes,MAX_DECODED)||!Array.isArray(g.members)||!g.members.length||g.members.length>128)throw Error('Invalid material transport group');
  const members=new Map();let decoded=0;
  for(const m of g.members){if(!TGA.test(m.name)||members.has(m.name)||!exactSize(m.bytes,MAX_ENTRY)||!HEX.test(m.sha256))throw Error('Invalid material transport member');const path=g.prefix+m.name;if(aliases.has(path))throw Error('Duplicate material transport path');members.set(m.name,{...m,path});aliases.set(path,{id:g.id,name:m.name});decoded+=m.bytes;}
  if(decoded!==g.decodedBytes||decoded>MAX_DECODED)throw Error('Material transport size mismatch');
  if(shard){shiftShards.add(Number(g.id.slice(-2)));shiftDecoded+=decoded;shiftMembers+=members.size;}groups.set(g.id,{...g,members});total+=decoded;
 }
 if(sharded){if(shiftShards.size<2||shiftShards.size>MAX_SHIFT_SHARDS||shiftDecoded>MAX_DECODED||shiftMembers>128||Array.from({length:shiftShards.size},(_,i)=>i+1).some(i=>!shiftShards.has(i))||['arrakis','sky','atrium','lab'].some(id=>!groups.has(id)))throw Error('Invalid Shift shard set');}
 if(total!==data.decodedBytes||total>256*1024*1024)throw Error('Material transport total mismatch');
 return{aliases,groups};
}
export function createMaterialTransport(profile,{origin=location.origin,readArchive}={}){
 if(typeof readArchive!=='function')throw Error('Material transport archive reader required');
 const {aliases,groups}=validateMaterialTransport(profile),packs=new Map(),activeReads=new Set(),stats={packsLoaded:0,membersVerified:0,decodedBytes:0,mountedVerified:0,mountedBytes:0,liveArchives:0,liveArchiveBytes:0,releasedArchives:0,releasedArchiveBytes:0,closed:false};let releasePromise=null,closed=false;
 function path(url){const u=new URL(url,origin);if(u.origin!==origin)return null;return decodeURIComponent(u.pathname.slice(1));}
 function has(url){return aliases.has(path(url));}
 async function archive(g){
  if(!packs.has(g.id)){
   const entry={bytes:0,promise:null};packs.set(g.id,entry);
   entry.promise=(async()=>{const b=await readArchive('/'+g.archive);if(!(b instanceof Uint8Array)||b.byteLength!==g.bytes||await r42MaterialDigest(b)!==g.sha256)throw Error('Material transport archive integrity mismatch: '+g.archive);entry.bytes=b.byteLength;stats.packsLoaded++;stats.liveArchives++;stats.liveArchiveBytes+=entry.bytes;return b;})().catch(e=>{if(packs.get(g.id)===entry)packs.delete(g.id);throw e;});
  }
  return packs.get(g.id).promise;
 }
 async function decode(url){
  const item=aliases.get(path(url));if(!item)throw Error('Resource absent from material transport');
  const g=groups.get(item.id),expected=g.members.get(item.name),b=await archive(g),seen=new Set();let total=0;
  // Validate all central entries on every selective decode. Never allocate
  // every original world's TGA simultaneously just to mount one texture.
  const files=unzipSync(b,{filter(info){
    const r=g.members.get(info.name);
    if(!r||seen.has(info.name)||r.bytes!==info.originalSize||![0,8].includes(info.compression)||!exactSize(info.originalSize,MAX_ENTRY))throw Error('Unexpected material transport ZIP member');
    total+=info.originalSize;if(total>MAX_DECODED)throw Error('Material transport expanded beyond budget');seen.add(info.name);
    return info.name===item.name;
  }});
  if(seen.size!==g.members.size||total!==g.decodedBytes||Object.keys(files).length!==1)throw Error('Incomplete material transport archive');
  const data=files[item.name];if(!(data instanceof Uint8Array)||data.byteLength!==expected.bytes||await r42MaterialDigest(data)!==expected.sha256)throw Error('Material transport decoded SHA mismatch: '+expected.path);
  stats.membersVerified++;stats.decodedBytes+=data.byteLength;return data;
 }
 function read(url){
  if(closed)return Promise.reject(Error('Material transport archive lifecycle closed'));
  const task=decode(url);activeReads.add(task);
  return task.then(data=>{activeReads.delete(task);return data;},error=>{activeReads.delete(task);throw error;});
 }
 // Called after all required native mount verifications (including sky). The
 // batch owner settles in-flight mount tasks even on failure. Closing is
 // idempotent and waits all existing reads; new archive reads fail closed.
 // Exact byte lengths are application-held payloads, not measured JS heap/RSS.
 function releaseArchives(){
  if(releasePromise)return releasePromise;
  closed=true;stats.closed=true;
  releasePromise=(async()=>{
   await Promise.allSettled([...activeReads]);
   for(const entry of packs.values())if(entry.bytes){stats.releasedArchives++;stats.releasedArchiveBytes+=entry.bytes;}
   packs.clear();stats.liveArchives=0;stats.liveArchiveBytes=0;
   return {releasedArchives:stats.releasedArchives,releasedArchiveBytes:stats.releasedArchiveBytes,liveArchives:0,liveArchiveBytes:0};
  })();
  return releasePromise;
 }
 async function verifyMounted(url,data){
  const item=aliases.get(path(url));if(!item)throw Error('Mounted resource absent from transport');
  const r=groups.get(item.id).members.get(item.name);
  if(!(data instanceof Uint8Array)||data.byteLength!==r.bytes||await r42MaterialDigest(data)!==r.sha256)throw Error('Mounted material SHA mismatch: '+r.path);
  stats.mountedVerified++;stats.mountedBytes+=data.byteLength;return data;
 }
 return{has,read,verifyMounted,releaseArchives,stats};
}
// Gate supplied by the same verified physical Site inventory; absence means
// an old/unpacked distribution. If declared, corruption/absence fails closed.
export async function openMaterialTransport(gate,{origin=location.origin}={}){
 if(!gate)throw Error('Material transport inventory required');
 try{gate.record(MATERIAL_TRANSPORT_PROFILE);}catch(e){if(String(e.message).includes('Resource absent from verified inventory:'))return null;throw e;}
 const bytes=await gate.bytes(MATERIAL_TRANSPORT_PROFILE);
 if(bytes.byteLength>128*1024)throw Error('Oversized material transport profile');
 let data;try{data=JSON.parse(new TextDecoder().decode(bytes));}catch{throw Error('Invalid material transport JSON');}
 return createMaterialTransport(data,{origin,readArchive:path=>gate.bytes(path)});
}
