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

// Atelier's gallery model is based at its feet and faces +Y. HLSDK's player
// entity origin sits in the middle of its collision hull and faces +X at yaw 0.
// Transform root rest pose and bounding boxes for a local player-model copy.
export function asPlayerModel(bytes){
 validateModelBytes(bytes);const copy=bytes.slice(),d=new DataView(copy.buffer);
 const boneIndex=d.getInt32(144,true),boneCount=d.getInt32(140,true);
 if(boneCount<10||boneIndex<244||boneIndex+boneCount*112>copy.length)throw new Error('Для аватара требуется риг');
 const f=o=>d.getFloat32(o,true),set=(o,v)=>d.setFloat32(o,v,true);
 const originalRootZ=f(boneIndex+72);
 set(boneIndex+72,originalRootZ-36);
 set(boneIndex+84,f(boneIndex+84)-Math.PI/2);
 const transformBounds=(lo,hi)=>{
   const a=[f(lo),f(lo+4),f(lo+8)],b=[f(hi),f(hi+4),f(hi+8)];
   [a[1],-b[0],a[2]-36].forEach((v,i)=>set(lo+i*4,v));
   [b[1],-a[0],b[2]-36].forEach((v,i)=>set(hi+i*4,v));
 };
 transformBounds(88,100);transformBounds(112,124);
 const seq=d.getInt32(168,true),count=d.getInt32(164,true);
 if(count<2||seq<244||seq+count*176>copy.length)throw new Error('Некорректные анимации аватара');
 for(let i=0;i<count;i++)transformBounds(seq+i*176+96,seq+i*176+108);
 return copy;
}
