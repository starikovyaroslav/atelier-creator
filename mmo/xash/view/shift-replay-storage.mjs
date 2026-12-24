// Normal public Shift replay. Keep the existing autosave key/schema. Backups
// are immutable local records; replay never destroys the previous run, and
// restoring another run must preserve the current one first.
import {SHIFT_SAVE_KEY,shiftState,readShift} from './shift-vii-domain.mjs';
export const SHIFT_ARCHIVE_PREFIX='hive.shift-vii.backup.';
const MAX=1024*1024;
function checkedRaw(raw){if(typeof raw!=='string'||raw.length>MAX)throw Error('Invalid save bytes');const save=JSON.parse(raw);return {save,state:shiftState(save)};}
function verifiedWrite(storage,key,raw){storage.setItem(key,raw);if(storage.getItem(key)!==raw)throw Error('Storage verification failed');}
export function archiveShiftSave(storage,{now=Date.now()}={}){
 const raw=storage.getItem(SHIFT_SAVE_KEY);if(raw===null)return null;
 if(typeof raw!=='string'||raw.length>MAX||!Number.isSafeInteger(now)||now<0)throw Error('Cannot preserve current save');
 const base=SHIFT_ARCHIVE_PREFIX+now;
 // Timestamp collisions (including older opt-in title-screen backups) never
 // overwrite a previous file. A new copy is verified before fresh launch.
 for(let i=0;i<1000;i++){const key=base+(i?'.'+i:'');if(storage.getItem(key)===null){verifiedWrite(storage,key,raw);return key;}}
 throw Error('Cannot allocate a unique save archive record');
}
export function inspectShiftArchive(storage){
 try{
  const result=[];
  for(let i=0;i<storage.length;i++){
   const key=storage.key(i);if(typeof key!=='string'||!key.startsWith(SHIFT_ARCHIVE_PREFIX))continue;
   const name=key.slice(SHIFT_ARCHIVE_PREFIX.length),m=/^(\d+)(?:\.(\d+))?$/.exec(name);if(!m)continue;
   const at=Number(m[1]),suffix=Number(m[2]||0);if(!Number.isSafeInteger(at)||!Number.isSafeInteger(suffix))continue;
   try{const {save,state}=checkedRaw(storage.getItem(key));result.push({key,at,suffix,status:'ready',origin:save.origin??null,events:state.eventCount,finished:state.finished,decision:state.decision??null});}
   catch{result.push({key,at,suffix,status:'invalid'});}
  }
  return{status:'ready',entries:result.sort((a,b)=>b.at-a.at||b.suffix-a.suffix)};
 }catch{return{status:'unavailable',entries:[]};}
}
export function restoreShiftArchive(storage,key,{confirmed=false,now=Date.now()}={}){
 if(!confirmed)throw Error('Restore requires explicit confirmation');
 if(typeof key!=='string'||!key.startsWith(SHIFT_ARCHIVE_PREFIX)||!/^\d+(?:\.\d+)?$/.test(key.slice(SHIFT_ARCHIVE_PREFIX.length)))throw Error('Unknown archive record');
 const incoming=storage.getItem(key);checkedRaw(incoming);
 const current=storage.getItem(SHIFT_SAVE_KEY);
 if(current===incoming)return readShift(storage);
 // Browser localStorage writes are atomic per key; do not write the active
 // save before its exact previous bytes have been preserved and verified.
 if(current!==null)archiveShiftSave(storage,{now});
 try{verifiedWrite(storage,SHIFT_SAVE_KEY,incoming);}
 catch(e){if(storage.getItem(SHIFT_SAVE_KEY)!==current){if(current===null)storage.removeItem(SHIFT_SAVE_KEY);else verifiedWrite(storage,SHIFT_SAVE_KEY,current);}throw e;}
 const restored=readShift(storage);if(restored.status!=='ready')throw Error('Restored save validation failed');
 return restored;
}
