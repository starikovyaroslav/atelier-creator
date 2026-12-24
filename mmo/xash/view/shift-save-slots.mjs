// Transactional local-only Shift slots. The old autosave is preserved as a
// read-only migration source for slot 1. Never overwrite unless the caller
// has explicitly selected/confirmed the destination.
import {SHIFT_SAVE_KEY,shiftState} from './shift-vii-domain.mjs';
export const SHIFT_SLOTS=Object.freeze([1,2,3]);
const PREFIX='hive.shift-vii.slot.v1.',MAX=1024*1024;
const key=n=>{if(!SHIFT_SLOTS.includes(n))throw Error('Invalid Shift save slot');return PREFIX+n;};
function parse(raw){if(typeof raw!=='string'||raw.length>MAX)throw Error('Invalid save size');return JSON.parse(raw);}
function envelope(save,now=Date.now()){shiftState(save);return {version:1,updatedAt:now,save};}
function decode(raw){const v=parse(raw);if(v.version!==1||!Number.isFinite(v.updatedAt)||v.updatedAt<0||!v.save)throw Error('Invalid slot envelope');return {...v,state:shiftState(v.save)};}
function verifiedWrite(storage,k,raw){storage.setItem(k,raw);if(storage.getItem(k)!==raw)throw Error('Storage verification failed');}
export function readShiftSlot(storage,n){
 try{const raw=storage.getItem(key(n));if(raw!==null){const v=decode(raw);return{status:'ready',slot:n,...v};}
 if(n===1){const legacy=storage.getItem(SHIFT_SAVE_KEY);if(legacy!==null){const save=parse(legacy);return{status:'ready',slot:n,legacy:true,updatedAt:null,save,state:shiftState(save)};}}
 return{status:'empty',slot:n};
 }catch{return{status:'invalid',slot:n};}
}
export function inspectShiftSlots(storage){return SHIFT_SLOTS.map(n=>{const r=readShiftSlot(storage,n);return r.status==='ready'?{slot:n,status:r.status,legacy:!!r.legacy,updatedAt:r.updatedAt,events:r.state.eventCount,origin:r.save.origin??null,decision:r.state.decision??null,finished:r.state.finished}:r;});}
export function shiftSlotStorage(storage,n){
 key(n);
 return{getItem(k){if(k!==SHIFT_SAVE_KEY)return storage.getItem(k);const r=readShiftSlot(storage,n);if(r.status==='invalid')return '!invalid';return r.status==='ready'?JSON.stringify(r.save):null;},
 setItem(k,v){if(k!==SHIFT_SAVE_KEY){storage.setItem(k,v);return;}const save=parse(v);verifiedWrite(storage,key(n),JSON.stringify(envelope(save)));},
 removeItem(k){if(k===SHIFT_SAVE_KEY)throw Error('Use explicit slot management');storage.removeItem(k);}};
}
export function backupShiftSlot(storage,n){const k=key(n),raw=storage.getItem(k)??(n===1?storage.getItem(SHIFT_SAVE_KEY):null);if(raw===null)return null;
 const backup=k+'.backup';verifiedWrite(storage,backup,JSON.stringify({version:1,raw,legacy:storage.getItem(k)===null,at:Date.now()}));return backup;}
export function exportShiftSlot(storage,n){const r=readShiftSlot(storage,n);if(r.status!=='ready')throw Error('No valid saved shift');return JSON.stringify({format:'atelier-shift-vii',version:1,save:r.save},null,2);}
export function validateShiftImport(raw){const p=parse(raw);if(p.format!=='atelier-shift-vii'||p.version!==1||!p.save)throw Error('Unsupported Shift export');return envelope(p.save);}
export function importShiftSlot(storage,n,raw,{confirmed=false}={}){
 const incoming=validateShiftImport(raw),existing=readShiftSlot(storage,n);if(existing.status!=='empty'&&!confirmed)throw Error('Overwrite requires confirmation');if(existing.status!=='empty')backupShiftSlot(storage,n);
 verifiedWrite(storage,key(n),JSON.stringify(incoming));return readShiftSlot(storage,n);
}
export function rollbackShiftSlot(storage,n,{confirmed=false}={}){
 if(!confirmed)throw Error('Rollback requires confirmation');const k=key(n),raw=storage.getItem(k+'.backup');if(!raw)throw Error('No rollback backup');const b=parse(raw);if(b.version!==1||typeof b.raw!=='string')throw Error('Invalid backup');
 // Refuse a corrupt backup; retain existing slot untouched.
 const target=b.legacy?envelope(parse(b.raw)):decode(b.raw);verifiedWrite(storage,k,JSON.stringify(envelope(target.save)));return readShiftSlot(storage,n);
}
export function hasShiftBackup(storage,n){try{return storage.getItem(key(n)+'.backup')!==null;}catch{return false;}}
