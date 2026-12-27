// R34B phase 1: a separate event-sourced lineage after genuine Shift/Tithe v2.
// This module is deliberately not mounted in V72. It never writes Shift,
// Tithe, legacy Arrival/campaign, Arrakis, or slot keys. No native trace,
// renderer, UI, URL, or stage code is changed.
import {titheState, TITHE_SAVE_KEY} from './tithe-shift-domain.mjs';
import {shiftState} from './shift-vii-domain.mjs';
import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
import {giveItem,removeItem,awardOnce} from './campaign-progress.mjs';
import {canUseSkill,trainSkill,validatePersona} from './rpg-persona.mjs';

export const SHIFT_CAMPAIGN_KEY='hive.shift-campaign.v1';
export const SHIFT_CAMPAIGN_BACKUP_PREFIX=SHIFT_CAMPAIGN_KEY+'.backup.';
export const SHIFT_CAMPAIGN_CHAPTERS=Object.freeze(['vox','verdict','epilogue']);
const MAX_HISTORY=50, MAX_RAW_UNITS=1024*1024;
const clone=structuredClone, same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const own=(o,k)=>Object.hasOwn(o,k);
const record=x=>x!==null&&typeof x==='object'&&!Array.isArray(x)&&[Object.prototype,null].includes(Object.getPrototypeOf(x));
const keys=(x,expected)=>record(x)&&Object.keys(x).length===expected.length&&expected.every(k=>own(x,k));
// The persistent contract is JSON data only. Reject prototype-pollution keys,
// inherited/custom prototypes, non-enumerable or accessor fields, sparse or
// extended arrays, non-finite numbers, symbols, and cyclic/excessive graphs
// before canonical upstream reducers or cloning can observe them.
function assertJsonData(value){
 const active=new Set();let nodes=0;
 function visit(x,depth){
  if(++nodes>50000||depth>48)throw Error('Excessive JSON data');
  if(x===null||typeof x==='boolean'||typeof x==='string'&&x.length<=MAX_RAW_UNITS||typeof x==='number'&&Number.isFinite(x))return;
  if(typeof x!=='object'||active.has(x))throw Error('Non-JSON data');
  active.add(x);
  const descriptors=Object.getOwnPropertyDescriptors(x),names=Reflect.ownKeys(descriptors);
  if(Array.isArray(x)){
   if(Object.getPrototypeOf(x)!==Array.prototype||x.length>MAX_RAW_UNITS||names.length!==x.length+1)throw Error('Invalid JSON array');
   for(let i=0;i<x.length;i++){const d=descriptors[String(i)];if(!d?.enumerable||!own(d,'value'))throw Error('Invalid JSON index');visit(d.value,depth+1);}
  }else{
   if(!record(x))throw Error('Invalid JSON prototype');
   for(const k of names){const d=descriptors[k];if(typeof k!=='string'||['__proto__','constructor','prototype'].includes(k)||!d.enumerable||!own(d,'value'))throw Error('Invalid JSON key or accessor');visit(d.value,depth+1);}
  }
  active.delete(x);
 }
 visit(value,0);
}

const chapterActions=chapter=>SHIFT_CAMPAIGN_CHAPTERS.includes(chapter)?HIVE_CHAPTER_INDEX[chapter].actions:[];
const identityOf=(source,persona)=>({kind:source.kind,persona:clone(persona)});
const EXPECTED_DESTINATION=Object.freeze({report:'authority-hold',redistribute:'resident-delivery',negotiated:'joint-approved'});
function validatedTithe(save){
 // The canonical Tithe validator replays the nested observed Shift source,
 // recomputes its seed and validates all typed freight proof events.
 const s=titheState(save),shift=shiftState(save.source.save);
 if(save.version!==2||save.worldId!=='hive'||save.chapter!=='tithe'||save.source?.kind!=='shift-vii'||save.source.observed!==true||
    !s.finished||!s.used['tithe-exit']||!s.used['tithe-observe-stock']||!s.used['tithe-observe-allocation']||
    !['legal','witness'].includes(s.upstream)||!own(EXPECTED_DESTINATION,s.decision)||s.stock.a17.destination!==EXPECTED_DESTINATION[s.decision]||
    s.stock.a17.physicalLots!==1||s.stock.b04.physicalLots!==1||s.stock.b04.destination!=='filters-reserved'||
    save.history.at(-1)?.action!=='tithe-exit'||shift.decision!==s.upstream)throw Error('Observed, closed Tithe required');
 const identity=save.seed.identity;
 if(!keys(identity,['kind','persona'])||!(identity.kind==='earned-persona'&&s.persona&&validatePersona(s.persona,s.progress.xp)||identity.kind==='unspecified'&&s.persona===null&&identity.persona===null))throw Error('Tithe identity mismatch');
 return {s,shift,identity};
}
export function newShiftCampaignSave(tithe){
 assertJsonData(tithe);validatedTithe(tithe);
 return {version:1,worldId:'hive',source:{kind:'shift-tithe',version:2,save:clone(tithe)},history:[]};
}
function initial({s,shift,identity}){
 const p=clone(s.persona);
 const upstream={projection:clone(s.upstreamProjection),knownFacts:clone(s.knownFacts),optionalKnowledge:clone(s.optionalKnowledge),memory:clone(s.memory),stock:clone(s.stock),titheUsed:clone(s.used),sourceIdentity:clone(identity)};
 // A historical fact and custody of the carried copy are distinct. A player
 // who never made an optional allocation/custody choice has no invented one.
 if(own(shift,'rationAllocation'))upstream.rationAllocation=clone(shift.rationAllocation);
 if(own(shift,'witnessCopyCustody'))upstream.witnessCopyCustody=clone(shift.witnessCopyCustody);
 return {worldId:'hive',lineage:'shift-tithe',chapter:'vox',player:{persona:p},identity:identityOf(identity,p),progress:clone(s.progress),used:{},decisions:{shift:s.upstream,tithe:s.decision},upstream,finished:false};
}
export function shiftCampaignAvailable(state,target=null){
 if(!state||state.finished||state.lineage!=='shift-tithe')return [];
 return chapterActions(state.chapter).filter(a=>(target===null||a.target===target)&&!own(state.used,a.id)&&(!a.skill||canUseSkill(state.player.persona,a.skill))&&a.requires.every(r=>own(state.used,r))&&(!a.choice||!own(state.decisions,a.choice))&&(!a.requiresChoice||own(state.decisions,a.requiresChoice))&&(!a.consume||state.progress.items[a.consume]===1));
}
function apply(state,event){
 if(state.finished||!record(event))return false;
 if(event.type==='train'){
  if(!keys(event,['type','skill'])||typeof event.skill!=='string'||state.player.persona===null)return false;
  const next=trainSkill(state.player.persona,event.skill,state.progress.xp);if(!next)return false;
  state.player.persona=next;state.identity=identityOf(state.identity,next);return true;
 }
 // The existing NativeHiveChapter emits these four event fields only; the
 // late maps use canonical action IDs and their authored challenge UI, not
 // Tithe's typed freight proof (which remains validated in source history).
 if(!keys(event,['type','chapter','target','action'])||event.type!=='choice'||event.chapter!==state.chapter||typeof event.target!=='string'||typeof event.action!=='string')return false;
 const action=shiftCampaignAvailable(state,event.target).find(a=>a.id===event.action);if(!action)return false;
 if(action.award&&own(state.progress.awards,action.id))return false;
 state.used[action.id]=true;
 if(action.consume)removeItem(state.progress,action.consume);
 if(action.item)giveItem(state.progress,action.item);
 if(action.choice)state.decisions[action.choice]=action.result;
 if(action.award&&!awardOnce(state.progress,action.id,action.award))return false;
 if(action.next)state.chapter=action.next;
 if(action.finish)state.finished=true;
 return true;
}
export function shiftCampaignState(save){
 assertJsonData(save);
 if(!keys(save,['version','worldId','source','history'])||save.version!==1||save.worldId!=='hive'||!keys(save.source,['kind','version','save'])||save.source.kind!=='shift-tithe'||save.source.version!==2||!Array.isArray(save.history)||save.history.length>MAX_HISTORY)throw Error('Invalid Shift campaign envelope');
 const state=initial(validatedTithe(save.source.save));
 for(const e of save.history)if(!apply(state,e))throw Error('Invalid Shift campaign event '+String(e?.action??e?.skill));
 return state;
}
export function shiftCampaignAppend(save,event){
 const state=shiftCampaignState(save);try{assertJsonData(event);}catch{return null;}if(!apply(state,event)||save.history.length>=MAX_HISTORY)return null;
 const next={...save,history:[...save.history,clone(event)]};shiftCampaignState(next);return next;
}
// All durable reads are pure. Invalid bytes stay available for explicit backup.
function parse(raw){
 if(raw===null)return {status:'empty'};
 try{if(typeof raw!=='string'||raw.length>MAX_RAW_UNITS)throw Error('Save size');const save=JSON.parse(raw);return {status:'ready',save,state:shiftCampaignState(save)};}catch{return {status:'invalid'};}
}
export function readShiftCampaign(storage){try{return parse(storage.getItem(SHIFT_CAMPAIGN_KEY));}catch{return {status:'unavailable'};}}
function parseIncoming(raw){
 if(raw===null)return {status:'empty'};
 try{if(typeof raw!=='string'||raw.length>MAX_RAW_UNITS)throw Error('Save size');const save=JSON.parse(raw);const candidate=newShiftCampaignSave(save);return {status:'ready',save:candidate,state:shiftCampaignState(candidate)};}catch{return {status:'invalid-or-incomplete'};}
}
export function inspectShiftCampaignTransition(storage){
 try{
  const campaignRaw=storage.getItem(SHIFT_CAMPAIGN_KEY),titheRaw=storage.getItem(TITHE_SAVE_KEY),active=parse(campaignRaw),incoming=parseIncoming(titheRaw);
  const token={campaignRaw,titheRaw};
  if(incoming.status!=='ready')return {status:active.status==='ready'?'resume-existing':'unavailable',active,incomingStatus:incoming.status,token};
  if(active.status==='ready'&&same(active.save.source,incoming.save.source))return {status:'resume',active,incomingStatus:incoming.status,token};
  if(campaignRaw===null)return {status:'new',active,incoming,token};
  return {status:'conflict',active,incoming,token};
 }catch{return {status:'unavailable',reason:'storage-unavailable'};}
}
const sameToken=(a,b)=>keys(a,['campaignRaw','titheRaw'])&&a.campaignRaw===b.campaignRaw&&a.titheRaw===b.titheRaw;
const snapshotMatches=(storage,t)=>storage.getItem(SHIFT_CAMPAIGN_KEY)===t.campaignRaw&&storage.getItem(TITHE_SAVE_KEY)===t.titheRaw;
function backup(storage,raw,now){
 // Preserve malformed or obsolete bytes verbatim. Bound size, don't silently
 // drop a previous save. Collision suffix makes old archives immutable.
 if(typeof raw!=='string'||raw.length>MAX_RAW_UNITS||!Number.isSafeInteger(now)||now<0)throw Error('Backup unavailable');
 for(let i=0;i<1000;i++){
  const key=SHIFT_CAMPAIGN_BACKUP_PREFIX+now+(i?'.'+i:'');if(storage.getItem(key)!==null)continue;
  if(storage.getItem(key)!==null)throw Error('Backup collision');
  storage.setItem(key,raw);if(storage.getItem(key)!==raw)throw Error('Backup verification failed');return key;
 }
 throw Error('Backup key unavailable');
}
// LocalStorage has no true multi-tab CAS. These checks are a synchronous
// optimistic compare-before-write + readback; future UI integration must use
// a same-origin Web Lock (or single-writer gate) across this full operation
// and live commits to close the inter-tab interleaving window.
export function beginShiftCampaignFromTithe(storage,{confirmed=false,expected=null,now=Date.now()}={}){
 let backupKey=null;
 try{
  const checked=inspectShiftCampaignTransition(storage);
  if(!checked.token)return {status:'unavailable'};
  if(expected!==null&&!sameToken(expected,checked.token))return {status:'stale'};
  if(checked.status==='resume'||checked.status==='resume-existing')return checked.active;
  if(checked.status!=='new'&&checked.status!=='conflict')return {status:checked.status};
  if(checked.status==='conflict'&&(!confirmed||expected===null))return {status:'conflict'};
  const raw=JSON.stringify(checked.incoming.save);if(raw.length>MAX_RAW_UNITS||!snapshotMatches(storage,checked.token))return {status:'stale'};
  if(checked.status==='conflict')backupKey=backup(storage,checked.token.campaignRaw,now);
  if(!snapshotMatches(storage,checked.token))return {status:'stale',...(backupKey?{backupKey}:{})};
  storage.setItem(SHIFT_CAMPAIGN_KEY,raw);
  if(storage.getItem(SHIFT_CAMPAIGN_KEY)!==raw)return {status:'write-unverified',...(backupKey?{backupKey}:{})};
  const next=readShiftCampaign(storage);return next.status==='ready'?{...next,...(backupKey?{backupKey}:{})}:{status:'write-unverified'};
 }catch{return {status:'storage-error',...(backupKey?{backupKey}:{})};}
}
// NativeHiveChapter's commit seam receives next save only. Verify the currently
// stored save is the exact parent prefix (or same already-written state), never
// write a new source/rewind/skip event here. Initial creation is begin-only.
export function writeShiftCampaign(storage,save){
 try{
  shiftCampaignState(save);
  const raw=JSON.stringify(save);if(raw.length>MAX_RAW_UNITS)return false;
  const before=storage.getItem(SHIFT_CAMPAIGN_KEY),active=parse(before);if(active.status!=='ready')return false;
  if(same(active.save,save))return storage.getItem(SHIFT_CAMPAIGN_KEY)===before;
  if(!save.history.length||!same(active.save,{...save,history:save.history.slice(0,-1)}))return false;
  if(storage.getItem(SHIFT_CAMPAIGN_KEY)!==before)return false;
  storage.setItem(SHIFT_CAMPAIGN_KEY,raw);return storage.getItem(SHIFT_CAMPAIGN_KEY)===raw;
 }catch{return false;}
}
export const shiftCampaignDomain=Object.freeze({train:true,state:shiftCampaignState,options:shiftCampaignAvailable,all:s=>chapterActions(s.chapter),append:shiftCampaignAppend,write:writeShiftCampaign});
