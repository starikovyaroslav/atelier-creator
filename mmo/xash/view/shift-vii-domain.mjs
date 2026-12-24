// Working Shift VII domain for native object interaction. The authored graph
// defines prerequisites; a runtime session supplies the native confirmation.
// Isolated story save, never replace legacy Arrival/campaign saves in this lab.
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
 legal:'Подать личный наряд',witness:'Подтвердить дело Иво',ration:'Получить паёк',exit:'Покинуть сектор'
});
export function newShiftSave(){return{version:1,worldId:'hive',zoneId:'shift-vii',history:[]};}
function initial(){return{chapter:'shift-vii',facts:[],used:{},decision:null,finished:false,skills:[],items:{},eventCount:0};}
export function shiftAvailable(state,target=null){return state.finished?[]:ACTIONS.filter(a=>(!target||a.target===target)&&!state.used[a.id]&&(!state.decision||['ration','exit'].includes(a.id))&&a.requires.every(f=>state.facts.includes(f))&&(!a.skill||state.skills.includes(a.skill))).map(a=>({...a,label:LABELS[a.id]}));}
function apply(st,e){
 if(e?.type!=='choice'||e.chapter!=='shift-vii')return false;
 const a=shiftAvailable(st,e.target).find(a=>a.id===e.action);
 if(!a||typeof e.target!=='string'||requiresObjectProof(a.id)&&!verifyObjectProof(a.id,e.proof)||a.id==='record-signal'&&!verifyPanelProof(e.proof))return false;
 if(a.decision){const e=shiftEvidence(st);if(a.decision==='legal'&&!e.canSubmitLegal||a.decision==='witness'&&!e.canSubmitWitness)return false;}
 st.used[a.id]=true;st.facts=[...new Set([...st.facts,...a.facts])].sort();
 // Item records derive from single accepted actions; no secondary currency.
 for(const f of a.facts)if(['entrySlip','workerCopy','witnessCounterCopy','archiveCounterCopy','auditReceipt','permit','rationReceipt'].includes(f))st.items[f]=1;
 st.decision=a.decision??st.decision;st.finished=a.finish===true;st.eventCount++;
 return true;
}
export function shiftState(save){
 if(save?.version!==1||save.worldId!=='hive'||save.zoneId!=='shift-vii'||!Array.isArray(save.history)||save.history.length>ACTIONS.length)throw Error('Invalid Shift VII save');
 const st=initial();for(const e of save.history)if(!apply(st,e))throw Error('Invalid Shift VII event '+String(e?.action));
 if(st.facts.some(f=>!FACTS.includes(f))||st.skills.some(s=>!SKILLS.includes(s)))throw Error('Invalid Shift VII state');
 return {...st,projection:st.decision?PROJECTIONS[st.decision]:null};
}
export function shiftAppend(save,event){const st=shiftState(save);if(!apply(st,event))return null;return {...save,history:[...save.history,{type:event.type,chapter:event.chapter,target:event.target,action:event.action,...(requiresObjectProof(event.action)?{proof:event.proof.map(e=>({...e}))}:event.action==='record-signal'?{proof:{...event.proof}}:{})}]};}
export function readShift(storage){try{const raw=storage.getItem(SHIFT_SAVE_KEY);if(!raw)return {status:'empty'};const save=JSON.parse(raw);return{status:'ready',save,state:shiftState(save)};}catch{return {status:'invalid'};}}
export function writeShift(storage,save){try{shiftState(save);storage.setItem(SHIFT_SAVE_KEY,JSON.stringify(save));return true;}catch{return false;}}
export const shiftDomain=Object.freeze({train:false,state:shiftState,options:shiftAvailable,all:()=>ACTIONS,append:shiftAppend,write:writeShift});
