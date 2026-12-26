// Working Shift VII domain for native object interaction. The authored graph
// defines prerequisites; a runtime session supplies the native confirmation.
// Isolated story save, never replace legacy Arrival/campaign saves in this lab.
import {initialActorMemory,rememberShiftEvent,verifyShiftObservation} from './shift-actor-memory.mjs';
import {freshPersona,canUseSkill,trainSkill,ORIGINS} from './rpg-persona.mjs';
import {awardOnce} from './campaign-progress.mjs';
import {shiftEvidence} from './shift-evidence.mjs';
import {verifyPanelProof} from './shift-panel-contract.mjs';
import {requiresObjectProof,verifyObjectProof} from './shift-object-contract.mjs';
import {ACTIONS,FACTS,SKILLS,PROJECTIONS} from '../design/shift-vii-contract.mjs';
export const SHIFT_SAVE_KEY='hive.shift-vii.lab.v1';
export const LABELS=Object.freeze({
 accept:'Получить временный наряд',listen:'Расспросить Иво','worker-copy':'Осмотреть копию наряда','confirm-witness':'Получить вторую копию',
 'service-access':'Запросить доступ к панели','record-signal':'Проверить сигнальный канал','print-counter-copy':'Взять распечатку счётчика',
 'read-rule':'Изучить опубликованный регламент','inspect-seal':'Осмотреть печать реестра','archive-copy':'Сопоставить архивные записи',
 'skill-trust-copy':'Попросить копию по доверию','skill-selftest':'Запустить диагностику','skill-regulation':'Запросить заверенную копию','skill-observe-seal':'Обнаружить отличие печати',
 'ivo-home':'Узнать, кого ждёт паёк','rem-blackout':'Спросить о ночном сбросе','witness-risk':'Спросить о цене подписи','registry-deduction':'Прочитать о невыданном остатке',
 'share-personal-ration':'Отдать Иво половину своего пайка','keep-personal-ration':'Оставить весь паёк себе',
 'return-witness-copy':'Вернуть копию свидетелю','retain-witness-copy':'Сохранить копию у себя',
 legal:'Подать личный наряд',witness:'Подтвердить дело Иво',ration:'Получить паёк',exit:'Покинуть сектор'
});
export function newShiftSave(origin=null){if(origin!==null&&!ORIGINS.some(o=>o.id===origin))throw Error('Unknown origin');return{version:1,worldId:'hive',zoneId:'shift-vii',...(origin?{origin}:{}),history:[]};}
const equivalents=[['worker-copy','skill-trust-copy'],['record-signal','skill-selftest'],['inspect-seal','skill-regulation','skill-observe-seal']];
const availableSkill=s=>s.persona?SKILLS.filter(k=>canUseSkill(s.persona,k)):[];
const reward=a=>a.decision==='legal'?{credits:20,xp:15,authority:2,residents:-1}:a.decision==='witness'?{credits:10,xp:20,authority:-1,residents:3}:{xp:a.finish?10:5};
const panelProof=a=>['record-signal','skill-selftest'].includes(a);

function initial(origin=null){const items={},persona=origin?freshPersona(origin):null;const s={chapter:'shift-vii',facts:[],used:{},decision:null,finished:false,skills:[],items,persona,memory:initialActorMemory(),eventCount:0,progress:{items,awards:{},xp:0,credits:0,reputation:{authority:0,residents:0}}};s.skills=availableSkill(s);return s;}
export function shiftAvailable(state,target=null){return state.finished?[]:ACTIONS.filter(a=>(!target||a.target===target)&&!state.used[a.id]&&(state.decision?['ration','exit'].includes(a.id)||a.afterDecision===state.decision:!a.afterDecision)&&(!a.exclusive||!ACTIONS.some(x=>x.exclusive===a.exclusive&&state.used[x.id]))&&!equivalents.some(g=>g.includes(a.id)&&g.some(id=>state.used[id]))&&a.requires.every(f=>state.facts.includes(f))&&(!a.skill||state.skills.includes(a.skill))&&(a.exclusive!=='witness-copy-custody'||state.used['confirm-witness']&&state.items.witnessCounterCopy===1)).map(a=>({...a,label:LABELS[a.id]}));}
function apply(st,e){
 if(!e||st.finished||e.observation!==undefined&&!verifyShiftObservation(e.target,e.observation))return false;
 if(e.type==='train'){if(!st.persona)return false;const next=trainSkill(st.persona,e.skill,st.progress.xp);if(!next)return false;st.persona=next;st.skills=availableSkill(st);st.eventCount++;return true;}
 if(e.type!=='choice'||e.chapter!=='shift-vii')return false;
 const a=shiftAvailable(st,e.target).find(a=>a.id===e.action);
 if(!a||typeof e.target!=='string'||requiresObjectProof(a.id)&&!verifyObjectProof(a.id,e.proof)||panelProof(a.id)&&!verifyPanelProof(e.proof))return false;
 if(a.decision){const e=shiftEvidence(st);if(a.decision==='legal'&&!e.canSubmitLegal||a.decision==='witness'&&!e.canSubmitWitness)return false;}
 // The original receipt is an official historical record, not duplicated food.
 // Only this directly witnessed voluntary encounter allocates the personal issue.
 if(a.exclusive==='personal-ration'){
  if(!e.observation?.gateOpen||!e.observation.witnesses.some(w=>w.id==='worker'))return false;
  const shared=a.id==='share-personal-ration';
  st.rationAllocation={issued:1,retained:shared ? .5 : 1,transferredToIvo:shared ? .5 : 0};
 }
 if(a.exclusive==='witness-copy-custody'){
  // A completed witness outcome is historical; only the carried copy changes hands.
  if(!st.used['confirm-witness']||st.items.witnessCounterCopy!==1||!e.observation?.gateOpen||!e.observation.witnesses.some(w=>w.id==='queue-witness'))return false;
  const returned=a.id==='return-witness-copy';st.witnessCopyCustody={issued:1,retained:returned?0:1,returned:returned?1:0};
  if(returned)delete st.items.witnessCounterCopy;
 }
 st.used[a.id]=true;st.facts=[...new Set([...st.facts,...a.facts])].sort();
 // Item records derive from single accepted actions; no secondary currency.
 for(const f of a.facts)if(['entrySlip','workerCopy','witnessCounterCopy','archiveCounterCopy','auditReceipt','permit','rationReceipt'].includes(f))st.items[f]=1;
 rememberShiftEvent(st.memory,e);if(!a.optional)awardOnce(st.progress,a.id,reward(a));st.decision=a.decision??st.decision;st.finished=a.finish===true;st.eventCount++;
 return true;
}
export function shiftState(save){
 if(save?.version!==1||save.worldId!=='hive'||save.zoneId!=='shift-vii'||!Array.isArray(save.history)||save.history.length>ACTIONS.length+8||save.origin!==undefined&&!ORIGINS.some(o=>o.id===save.origin))throw Error('Invalid Shift VII save');
 const st=initial(save.origin??null);for(const e of save.history)if(!apply(st,e))throw Error('Invalid Shift VII event '+String(e?.action));
 if(st.facts.some(f=>!FACTS.includes(f))||st.skills.some(s=>!SKILLS.includes(s)))throw Error('Invalid Shift VII state');
 return {...st,projection:st.decision?PROJECTIONS[st.decision]:null};
}
export function shiftAppend(save,event){const st=shiftState(save);if(!apply(st,event))return null;const e=event.type==='train'?{type:'train',skill:event.skill}:{type:event.type,chapter:event.chapter,target:event.target,action:event.action,...(requiresObjectProof(event.action)?{proof:event.proof.map(e=>({...e}))}:panelProof(event.action)?{proof:{...event.proof}}:{}),...(event.observation!==undefined?{observation:structuredClone(event.observation)}:{})};return {...save,history:[...save.history,e]};}
export function readShift(storage){try{const raw=storage.getItem(SHIFT_SAVE_KEY);if(!raw)return {status:'empty'};const save=JSON.parse(raw);return{status:'ready',save,state:shiftState(save)};}catch{return {status:'invalid'};}}
export function writeShift(storage,save){try{shiftState(save);storage.setItem(SHIFT_SAVE_KEY,JSON.stringify(save));return true;}catch{return false;}}
export const shiftDomain=Object.freeze({train:true,state:shiftState,options:shiftAvailable,all:()=>ACTIONS,append:shiftAppend,write:writeShift});
