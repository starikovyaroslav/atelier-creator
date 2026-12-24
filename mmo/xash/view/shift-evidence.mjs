// Journal projection derived only from replayed accepted actions. Facts and
// independent sources are distinguishable; unfinished inference is not proof.
import {SHIFT_SIDE_SCENES} from './shift-side-scenes.mjs';
const SOURCES=Object.freeze([
 {action:'accept',id:'order',source:'Регистратор',title:'Временный наряд',record:'VII-042 · бригада 07',claims:['identity']},
 {action:'listen',id:'ivo',source:'Иво',title:'Показание',record:'Прибыл до сигнала; отметка исчезла.',claims:['arrival-statement']},
 {action:'skill-trust-copy',id:'worker-copy',source:'Доверенная копия Иво',title:'Наряд работника',record:'VII-042 · печать B · 06:40',claims:['identity','original-stamp']},
 {action:'worker-copy',id:'worker-copy',source:'Копия Иво',title:'Наряд работника',record:'VII-042 · печать B · 06:40',claims:['identity','original-stamp']},
 {action:'read-rule',id:'rule',source:'Публичный регламент',title:'Правило выдачи',record:'Действительная печать + независимая отметка счётчика.',claims:['rule']},
 {action:'skill-regulation',id:'registry',source:'Заверенная протокольная копия',title:'Наряд и порядок выдачи',record:'VII-042 · B · 06:40; независимая отметка обязательна.',claims:['identity','original-stamp','rule']},
 {action:'skill-observe-seal',id:'registry',source:'Осмотр реестра',title:'Исходная печать',record:'VII-042 · B · 06:40; правка 06:57.',claims:['identity','original-stamp','late-edit']},
 {action:'inspect-seal',id:'registry',source:'Лист реестра',title:'Осмотр печати',record:'VII-042 · B · 06:40; правка 06:57.',claims:['identity','original-stamp','late-edit']},
 {action:'archive-copy',id:'archive',source:'Публичный архив',title:'Независимая копия',record:'VII-042 · B · 06:40',claims:['identity','independent-counter']},
 {action:'confirm-witness',id:'witness',source:'Свидетель очереди',title:'Вторая копия',record:'Независимое подтверждение присутствия.',claims:['independent-counter','arrival-corroborated']},
 {action:'skill-selftest',id:'signal',source:'Диагностика узла',title:'Замер канала',record:'Запись счётчика подтверждена.',claims:['counter-observed']},
 {action:'record-signal',id:'signal',source:'Сигнальный узел',title:'Замер канала',record:'Запись счётчика подтверждена.',claims:['counter-observed']},
 {action:'print-counter-copy',id:'print',source:'Распечатка узла',title:'Распечатка счётчика',record:'Независимая отметка и печать.',claims:['independent-counter','original-stamp']}
]);
const OPTIONAL_SOURCES=Object.entries(SHIFT_SIDE_SCENES).map(([action,s])=>({action,id:action,source:s.speaker,title:s.title,record:s.note,claims:[]}));
export function shiftEvidence(state){
 const records=[...SOURCES,...OPTIONAL_SOURCES].filter(s=>state.used[s.action]).map(s=>({...s,claims:[...s.claims]}));
 const sourcesFor=key=>records.filter(r=>r.claims.includes(key)).map(r=>r.id);
 const stamp=sourcesFor('original-stamp'),counter=sourcesFor('independent-counter'),identity=sourcesFor('identity');
 // Independent counter and identity cannot be two claims from a single prop.
 const corroborated=stamp.length>0&&identity.some(s=>counter.some(c=>c!==s));
 return {records,identity,stamp,counter,corroborated,missing:[...(!identity.length?['Номер наряда']:[]),...(!stamp.length?['Исходная печать']:[]),...(!counter.length?['Независимая отметка']:[])],canSubmitLegal:state.facts.includes('entrySlip')&&corroborated,canSubmitWitness:state.facts.includes('testimony')&&counter.length>0};
}

// Hints are explicit requests, not default solution text.
export function evidenceHint(state,level){
 const e=shiftEvidence(state);
 const hints=['Сверьте номер наряда с личным делом.','Найдите исходную печать, а не более позднюю правку.'];
 if(level===2){const stamp=e.records.find(r=>r.claims.includes('original-stamp'));return stamp?'Исходный источник: '+stamp.record:'Сначала найдите источник исходной печати.';}
 return hints[Math.max(0,Math.min(1,level))];
}
