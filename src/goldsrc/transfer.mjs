// A local, same-origin handoff. No server or upload; browsing other games does
// not replace the selected appearance. One latest verified model is retained.
const DB='atelier-goldsrc',STORE='models',KEY='active';
async function openDb(){
 return new Promise((resolve,reject)=>{
  const req=indexedDB.open(DB,1);
  req.onupgradeneeded=()=>req.result.createObjectStore(STORE);
  req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error);
 });
}
export function validateModelBytes(bytes){
 if(!(bytes instanceof Uint8Array)||bytes.byteLength<244||bytes.byteLength>2**24)throw new Error('Некорректный размер MDL');
 const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(String.fromCharCode(...bytes.subarray(0,4))!=='IDST'||view.getInt32(4,true)!==10||view.getInt32(72,true)!==bytes.byteLength)throw new Error('Не GoldSrc MDL v10');
 return bytes;
}
export async function saveAppearance({bytes,stats,state}){
 validateModelBytes(bytes); const db=await openDb();
 try{await new Promise((resolve,reject)=>{
  const tx=db.transaction(STORE,'readwrite');
  tx.objectStore(STORE).put({version:1,bytes,stats,state,savedAt:Date.now()},KEY);
  tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error);
 });}finally{db.close();}
}
export async function getAppearance(){
 const db=await openDb();
 try{return await new Promise((resolve,reject)=>{
  const req=db.transaction(STORE,'readonly').objectStore(STORE).get(KEY);
  req.onsuccess=()=>{const v=req.result;if(!v)return resolve(null);try{if(v.version!==1)throw new Error('Неизвестная версия образа');validateModelBytes(v.bytes);resolve(v);}catch(e){reject(e);}};
  req.onerror=()=>reject(req.error);
 });}finally{db.close();}
}
