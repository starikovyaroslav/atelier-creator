import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {SHIFT_SAVE_KEY,newShiftSave,readShift,shiftAppend,shiftState,writeShift} from './view/shift-vii-domain.mjs';
import {archiveShiftSave,inspectShiftArchive,restoreShiftArchive,SHIFT_ARCHIVE_PREFIX} from './view/shift-replay-storage.mjs';
import {DEFAULT_ORIGIN,personaSnapshot} from './view/rpg-persona.mjs';
const actual=outcome=>JSON.parse(readFileSync(new URL('./art-pipeline/quest-expansion/shift-quest-expansion-'+outcome+'-route.proof.json',import.meta.url))).save;
function memory(initial={}){const data=new Map(Object.entries(initial));return {get length(){return data.size;},key:i=>[...data.keys()][i]??null,getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k),data};}
const raw=save=>JSON.stringify(save);
test('fresh replay preserves the exact completed V24 native save before any new accepted action',()=>{
 const old=actual('witness'),oldRaw=raw(old),storage=memory({[SHIFT_SAVE_KEY]:oldRaw});
 const id=archiveShiftSave(storage,{now:1000});assert.equal(id,SHIFT_ARCHIVE_PREFIX+'1000');
 assert.equal(storage.getItem(SHIFT_SAVE_KEY),oldRaw);assert.equal(storage.getItem(id),oldRaw);
 const fresh=newShiftSave(DEFAULT_ORIGIN);assert.equal(fresh.origin,'mechanic');
 assert.equal(shiftState(fresh).persona.levels.technique,2);
 // A fresh chapter constructor is not a storage write. Only the player's
 // first accepted choice creates the replacement autosave.
 const next=shiftAppend(fresh,{type:'choice',chapter:'shift-vii',target:'clerk',action:'accept'});assert(next);
 assert(writeShift(storage,next));assert.deepEqual(readShift(storage).save,next);assert.equal(storage.getItem(id),oldRaw);
 assert.equal(shiftState(next).progress.xp,5);assert.equal(personaSnapshot(shiftState(next).persona,5).points,0);
});
test('restore switches actual alternate outcomes only after confirmation and preserves the current save too',()=>{
 const previous=raw(actual('witness')),current=raw(actual('legal')),id=SHIFT_ARCHIVE_PREFIX+'2000',storage=memory({[id]:previous,[SHIFT_SAVE_KEY]:current});
 assert.throws(()=>restoreShiftArchive(storage,id),/confirmation/);assert.equal(storage.getItem(SHIFT_SAVE_KEY),current);assert.equal(storage.length,2);
 const restored=restoreShiftArchive(storage,id,{confirmed:true,now:2001});
 assert.equal(restored.state.decision,'witness');assert(restored.state.finished);assert.equal(storage.getItem(SHIFT_SAVE_KEY),previous);assert.equal(storage.getItem(SHIFT_ARCHIVE_PREFIX+'2001'),current);
 assert.deepEqual(inspectShiftArchive(storage).entries.map(x=>x.decision),['legal','witness']);
 const alternate=restoreShiftArchive(storage,SHIFT_ARCHIVE_PREFIX+'2001',{confirmed:true,now:2002});
 assert.equal(alternate.state.decision,'legal');assert.equal(storage.getItem(SHIFT_SAVE_KEY),current);assert.equal(storage.getItem(SHIFT_ARCHIVE_PREFIX+'2002'),previous);
});
test('archive timestamp collisions never overwrite any old backup or active save',()=>{
 const current=raw(actual('legal')),old=raw(actual('witness')),id=SHIFT_ARCHIVE_PREFIX+'500',storage=memory({[id]:old,[id+'.1']:old,[SHIFT_SAVE_KEY]:current});
 assert.equal(archiveShiftSave(storage,{now:500}),id+'.2');assert.equal(storage.getItem(id),old);assert.equal(storage.getItem(id+'.1'),old);assert.equal(storage.getItem(id+'.2'),current);assert.equal(storage.getItem(SHIFT_SAVE_KEY),current);
 assert.deepEqual(inspectShiftArchive(storage).entries.map(x=>x.key),[id+'.2',id+'.1',id]);
});
test('corrupt archive refuses restore; corrupt current bytes are preserved but never accepted as a valid save',()=>{
 const id=SHIFT_ARCHIVE_PREFIX+'10',valid=SHIFT_ARCHIVE_PREFIX+'11',bad='{bad}',storage=memory({[id]:bad,[valid]:raw(actual('legal')),[SHIFT_SAVE_KEY]:'!damaged'});
 assert.throws(()=>restoreShiftArchive(storage,id,{confirmed:true,now:12}));assert.equal(storage.getItem(SHIFT_SAVE_KEY),'!damaged');
 assert(restoreShiftArchive(storage,valid,{confirmed:true,now:12}).state.finished);
 assert.equal(storage.getItem(SHIFT_ARCHIVE_PREFIX+'12'),'!damaged');
 assert.equal(inspectShiftArchive(storage).entries.find(x=>x.key===id).status,'invalid');
 assert.equal(inspectShiftArchive(storage).entries.find(x=>x.key===SHIFT_ARCHIVE_PREFIX+'12').status,'invalid');
});
test('storage quota/readback failure stops before modifying active bytes',()=>{
 const id=SHIFT_ARCHIVE_PREFIX+'1',current=raw(actual('legal')),old=raw(actual('witness')),storage=memory({[id]:old,[SHIFT_SAVE_KEY]:current});
 storage.setItem=()=>{throw Error('quota');};
 assert.throws(()=>archiveShiftSave(storage,{now:2}));assert.throws(()=>restoreShiftArchive(storage,id,{confirmed:true,now:2}));assert.equal(storage.getItem(SHIFT_SAVE_KEY),current);assert.equal(storage.getItem(id),old);
 const denied=memory({[id]:old,[SHIFT_SAVE_KEY]:current});const set=denied.setItem;
 denied.setItem=(key,val)=>{if(key===SHIFT_SAVE_KEY)throw Error('active denied');set(key,val);};
 assert.throws(()=>restoreShiftArchive(denied,id,{confirmed:true,now:2}));assert.equal(denied.getItem(SHIFT_SAVE_KEY),current);assert.equal(denied.getItem(SHIFT_ARCHIVE_PREFIX+'2'),current);
});
test('empty save/archive and already-active restore do not create or overwrite anything',()=>{
 const storage=memory();assert.equal(archiveShiftSave(storage),null);assert.deepEqual(inspectShiftArchive(storage),{status:'ready',entries:[]});
 const old=raw(actual('legal')),id=SHIFT_ARCHIVE_PREFIX+'1';storage.setItem(id,old);storage.setItem(SHIFT_SAVE_KEY,old);
 assert.equal(restoreShiftArchive(storage,id,{confirmed:true}).state.decision,'legal');assert.equal(storage.length,2);
});
