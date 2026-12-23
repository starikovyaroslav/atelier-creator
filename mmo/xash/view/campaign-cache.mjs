// Bounded local binary cache for the original Atelier->MDL baking pipeline.
// The cache is not an authority for appearance or game progression.
let opening;
const DB='hive-atelier-model-cache-v2',STORE='mdl',MAX=24;
function db(){
 if(!globalThis.indexedDB)return Promise.resolve(null);
 if(!opening)opening=new Promise(resolve=>{try{
  const req=indexedDB.open(DB,1);
  req.onupgradeneeded=()=>{req.result.createObjectStore(STORE,{keyPath:'key'});};
  req.onsuccess=()=>resolve(req.result);req.onerror=req.onblocked=()=>resolve(null);
 }catch{resolve(null);}});
 return opening;
}
function valid(bytes){return bytes instanceof Uint8Array&&bytes.byteLength>=244&&bytes.byteLength<=2*1024*1024&&String.fromCharCode(...bytes.subarray(0,4))==='IDST'&&new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength).getInt32(4,true)===10&&new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength).getInt32(72,true)===bytes.byteLength;}
export async function cachedModel(key){
 try{const handle=await db();if(!handle)return null;return await new Promise(resolve=>{
  const tx=handle.transaction(STORE,'readonly'),req=tx.objectStore(STORE).get(key);
  req.onsuccess=()=>{const bytes=req.result?.bytes;resolve(valid(bytes)?bytes:null);};req.onerror=()=>resolve(null);
 });}catch{return null;}
}
export async function storeModel(key,bytes){
 if(!valid(bytes))return;
 try{const handle=await db();if(!handle)return;await new Promise(resolve=>{
  const tx=handle.transaction(STORE,'readwrite'),s=tx.objectStore(STORE);
  s.put({key,bytes,at:Date.now()});const req=s.getAll();
  req.onsuccess=()=>{const records=req.result.sort((a,b)=>b.at-a.at);for(const item of records.slice(MAX))s.delete(item.key);};
  tx.oncomplete=tx.onerror=tx.onabort=()=>resolve();
 });}catch{/* optional enhancement */}
}
