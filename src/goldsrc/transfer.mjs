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

// Cycler starts animating sequence 0; pick a sequence by swapping only the
// 176-byte descriptors in a private copy, leaving animation data offsets intact.
export function selectModelAnimation(bytes,label='idle'){
 validateModelBytes(bytes);const copy=bytes.slice(),d=new DataView(copy.buffer),count=d.getInt32(164,true),offset=d.getInt32(168,true);
 if(count<1||count>2048||offset<244||offset+count*176>copy.length)throw new Error('Некорректная таблица анимаций MDL');
 let index=-1;
 for(let i=0;i<count;i++){const name=new TextDecoder().decode(copy.subarray(offset+i*176,offset+i*176+32)).split('\0')[0];if(name===label){index=i;break;}}
 if(index<0)throw new Error('В модели нет анимации '+label);
 if(index>0){const first=copy.slice(offset,offset+176),selected=copy.slice(offset+index*176,offset+(index+1)*176);copy.set(selected,offset);copy.set(first,offset+index*176);}
 return copy;
}
