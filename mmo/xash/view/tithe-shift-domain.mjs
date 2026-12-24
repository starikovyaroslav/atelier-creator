// R7.1 continuation only. Keep legacy Arrival campaign and Shift storage
// untouched. Recompute the immutable source/seed from the genuine observed
// completed Shift on each replay; new typed freight actions cannot invent
// previous facts or awards. No direct UI-side item/credit mutation.
import {prepareShiftContinuation,validateShiftContinuation} from '../design/shift-continuation-contract.mjs';
import {giveItem,awardOnce} from './campaign-progress.mjs';
import {canUseSkill,trainSkill} from './rpg-persona.mjs';
import {requiresFreightProof,verifyFreightProof} from './tithe-freight-proof.mjs';
export const TITHE_SAVE_KEY='hive.shift-tithe.v2';
const ARCHIVE_PREFIX=TITHE_SAVE_KEY+'.backup.';
const make=(id,target,label,requires=[],more={})=>Object.freeze({id,target,label,requires:Object.freeze(requires),...more});
export const TITHE_ACTIONS=Object.freeze([
 make('tithe-open','mara','Получить накладную',[],{item:'titheInvoice'}),
 make('tithe-inspect-west','cargo-west','Осмотреть провизию A-17',['tithe-open'],{item:'titheA17'}),
 make('tithe-inspect-east','cargo-east','Осмотреть фильтры Б-04',['tithe-open'],{item:'titheB04'}),
 make('tithe-measure','cargo-west','Выполнить контрольный замер A-17',['tithe-inspect-west'],{item:'titheMeasurement',equivalent:'measure'}),
 make('tithe-measure-assisted','cargo-west','Техника · выполнить самопроверку весов',['tithe-inspect-west'],{item:'titheMeasurement',equivalent:'measure',skill:'technique'}),
 make('tithe-witness','sari','Получить независимое показание Сари',['tithe-open'],{item:'titheSariAccount'}),
 make('tithe-reconcile','ledger','Сопоставить строки накладной',['tithe-inspect-west','tithe-inspect-east'],{item:'titheLedgerCorrection',equivalent:'ledger'}),
 make('tithe-reconcile-assisted','ledger','Знание порядков · перепроверить ссылки',['tithe-inspect-west','tithe-inspect-east'],{item:'titheLedgerCorrection',equivalent:'ledger',skill:'protocol'}),
 make('tithe-report','ledger','Подать официальный доклад',['ledger'],{decision:'report',award:{credits:95,xp:45,authority:3,residents:-2}}),
 make('tithe-redistribute','ledger','Выделить подтверждённую провизию жителям',['tithe-inspect-west','tithe-inspect-east','measure','tithe-witness'],{decision:'redistribute',award:{credits:55,xp:45,authority:-2,residents:3}}),
 make('tithe-negotiate','ledger','Подписать согласованное исправление',['ledger','measure','tithe-witness'],{decision:'negotiated',award:{credits:80,xp:45,authority:1,residents:2}}),
 make('tithe-observe-stock','cargo-west','Осмотреть фактическое назначение A-17',[],{afterDecision:true}),
 make('tithe-observe-allocation','ledger','Осмотреть отметку распределения',[],{afterDecision:true}),
 make('tithe-exit','freight-lift','Закрыть наряд у подъёмника',['tithe-observe-stock','tithe-observe-allocation'],{afterDecision:true,finish:true})
]);
const ALLOCATIONS={report:'authority-hold',redistribute:'resident-delivery',negotiated:'joint-approved'};
function stock(decision=null){return {a17:{kind:'provisions',physicalLots:1,destination:ALLOCATIONS[decision]??'awaiting-audit'},b04:{kind:'filters',physicalLots:1,destination:'filters-reserved'}};}
function initial(seed){
 return {chapter:'tithe',progress:structuredClone(seed.progress),persona:structuredClone(seed.identity.persona),upstream:seed.decision,upstreamProjection:structuredClone(seed.projection),knownFacts:[...seed.knownFacts],optionalKnowledge:[...seed.optionalKnowledge],memory:structuredClone(seed.memory),used:{},decision:null,stock:stock(),finished:false};
}
function satisfied(s,id){if(id==='measure'||id==='ledger')return TITHE_ACTIONS.some(a=>a.equivalent===id&&s.used[a.id]);return !!s.used[id];}
export function titheAvailable(s,target=null){if(s.finished)return[];return TITHE_ACTIONS.filter(a=>(!target||a.target===target)&&!s.used[a.id]&&Boolean(a.afterDecision)===Boolean(s.decision)&&(!a.equivalent||!satisfied(s,a.equivalent))&&a.requires.every(id=>satisfied(s,id))&&(!a.skill||canUseSkill(s.persona,a.skill)));}
function apply(s,e){
 if(!e||s.finished)return false;
 if(e.type==='train'){if(Object.keys(e).length!==2||!s.persona)return false;const next=trainSkill(s.persona,e.skill,s.progress.xp);if(!next)return false;s.persona=next;return true;}
 if(e.type!=='choice'||e.chapter!=='tithe')return false;
 const a=titheAvailable(s,e.target).find(a=>a.id===e.action);if(!a||typeof e.target!=='string')return false;
 const required=requiresFreightProof(a.id);
 if(Object.keys(e).length!==(required?5:4)||required&&!verifyFreightProof(a.id,e.proof,s)||!required&&Object.hasOwn(e,'proof'))return false;
 s.used[a.id]=true;if(a.item)giveItem(s.progress,a.item);
 if(a.decision){if(!awardOnce(s.progress,a.id,a.award))return false;s.decision=a.decision;s.stock=stock(a.decision);}
 if(a.finish)s.finished=true;
 return true;
}
export function newTitheSave(shift){return prepareShiftContinuation(shift);}
export function titheState(save){
 if(save?.version!==2||save.chapter!=='tithe'||save.source?.observed!==true||!Array.isArray(save.history)||save.history.length>40)throw Error('Invalid observed Shift continuation');
 // Existing preproduction validates the entire seed/source envelope with
 // empty continuation history; only the new local events are replayed here.
 const validated=validateShiftContinuation({...save,history:[]}),s=initial(validated.seed);
 for(const e of save.history)if(!apply(s,e))throw Error('Invalid Tithe event '+String(e?.action??e?.skill));
 if(s.stock.a17.physicalLots!==1||s.stock.b04.physicalLots!==1||s.stock.b04.destination!=='filters-reserved')throw Error('Stock conservation failed');
 return s;
}
export function titheAppend(save,event){const s=titheState(save),copy=structuredClone(event);if(!apply(s,copy))return null;const candidate={...save,history:[...save.history,copy]};titheState(candidate);return candidate;}
function verifiedWrite(storage,key,raw){storage.setItem(key,raw);if(storage.getItem(key)!==raw)throw Error('Save write verification failed');}
export function readTithe(storage){try{const raw=storage.getItem(TITHE_SAVE_KEY);if(raw===null)return{status:'empty'};const save=JSON.parse(raw);return{status:'ready',save,state:titheState(save)};}catch{return{status:'invalid'};}}
export function writeTithe(storage,save){try{titheState(save);verifiedWrite(storage,TITHE_SAVE_KEY,JSON.stringify(save));return true;}catch{return false;}}
function backup(storage,raw,now){if(typeof raw!=='string'||raw.length>1024*1024||!Number.isSafeInteger(now)||now<0)throw Error('Cannot preserve prior Tithe save');for(let i=0;i<1000;i++){const key=ARCHIVE_PREFIX+now+(i?'.'+i:'');if(storage.getItem(key)===null){verifiedWrite(storage,key,raw);return key;}}throw Error('Cannot allocate immutable Tithe archive');}
export function beginTitheFromShift(storage,shift,{confirmed=false,now=Date.now()}={}){
 const incoming=newTitheSave(shift),existing=readTithe(storage),raw=storage.getItem(TITHE_SAVE_KEY);
 if(existing.status==='ready'&&JSON.stringify(existing.save.source.save)===JSON.stringify(incoming.source.save))return existing;
 if(raw!==null&&!confirmed)return{status:'conflict'};
 if(raw!==null)backup(storage,raw,now);
 if(!writeTithe(storage,incoming))throw Error('Could not write observed Shift continuation');
 return readTithe(storage);
}
export const titheDomain=Object.freeze({train:true,state:titheState,options:titheAvailable,all:()=>TITHE_ACTIONS,append:titheAppend,write:writeTithe});
