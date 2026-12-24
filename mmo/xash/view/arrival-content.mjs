// Original first production chapter. Stable canonical IDs; coordinates in metres.
// The native Atrium BSP and its collision/traces are authoritative for movement.
import {SEAL_CASE,ITEM} from './campaign-content.mjs';
import layout from './atrium-layout.json' with {type:'json'};
import {interactionPositions} from './zone-contract.mjs';
const positions=interactionPositions(layout);
const target=(id,name,description)=>Object.freeze({id,name,...positions[id],eye:1.35,range:2.8,description});
export const ARRIVAL_TARGETS=Object.freeze({
 clerk:target('clerk','Регистратор','Предъявить наряд'),
 worker:target('worker','Иво Грант','Поговорить с рабочим'),
 terminal:target('terminal','Реестр допуска','Проверить запись'),
 engineer:target('engineer','Архивный механик Рем','Поговорить с Ремом'),
 archive:target('archive','Архивный терминал VII','Открыть архив узла'),
 ration:target('ration','Ведомость пайков VII','Сверить и получить паёк'),
 exit:target('exit','Служебный проход','Пройти по пропуску')
});
export const ARRIVAL_ITEMS=Object.freeze({...ITEM,testimony:{name:'Свидетельство Иво',description:'Рабочий видел, что запись о смене внесена позже объявления. Учетную ошибку можно подтвердить.',kind:'document'},sealEvidence:{name:'Подтверждённая запись',description:'Журнал VII–17 содержит действительную печать текущей смены.',kind:'document'},auditReceipt:{name:'Сверка узла VII',description:'Сирена и счётчик отмечены до 06:05; задержку до 06:14 создал реестр. Сверка архивного терминала.',kind:'document'},rationReceipt:{name:'Квитанция пайка VII',description:'Наряд зарегистрирован в служебной части посадочной галереи. Получение подтверждено без изменения начисленных кредитов.',kind:'document'}});
export const ARRIVAL_SEAL_CASE=SEAL_CASE;
export const ARRIVAL_APPROACHES=Object.freeze([
 {id:'legal',label:'Предъявить подтверждённую печать',detail:'Сдать действительную печать в порядке регламента. Ошибка останется внутренней; допуск получаете только вы.',needs:'sealEvidence',credits:50,xp:25,authority:2,residents:0},
 {id:'witness',label:'Подтвердить сбой вместе с Иво',detail:'Приложить запись узла и показание Иво. Список смены исправят, Иво пройдёт; часть выплаты уйдёт на переоформление.',needs:'testimony',credits:40,xp:25,authority:0,residents:2}
]);
export const ARRIVAL_WORLD=Object.freeze({worldId:'hive',zoneId:'atrium-vii',version:4});

// Original evidence puzzle: source events, independent policy and the
// transport delay must be matched before the archive signs a receipt.
export const ARRIVAL_AUDIT=Object.freeze({
 rows:Object.freeze([
  {id:'row-siren',time:'06:00',source:'Сирена',record:'Начало смены · сектор VII'},
  {id:'row-counter',time:'06:03',source:'Счётчик VII',record:'Наряд И. Грант · отметка узла'},
  {id:'row-registry',time:'06:14',source:'Реестр',record:'Пакет VII принят · время доставки'}
 ]),
 steps:Object.freeze([
  {title:'01 / Источник события',text:'Выберите запись независимого узла, фиксирующую фактическое прибытие рабочего.',correct:'row-counter',options:[{id:'row-siren',label:'06:00 · Начало смены'},{id:'row-counter',label:'06:03 · Отметка счётчика'},{id:'row-registry',label:'06:14 · Приём пакета'}],hint:'Сирена объявляет смену; отметка узла фиксирует прибытие.'},
  {title:'02 / Сверка времени',text:'Регламент: отметка узла до 06:05 включительно считается своевременной. Каков статус наряда?',correct:'on-time',options:[{id:'late',label:'Опоздание'},{id:'on-time',label:'Вовремя · до 06:05'},{id:'unknown',label:'Недостаточно данных'}],hint:'06:03 раньше предельного времени 06:05.'},
  {title:'03 / Причина расхождения',text:'Сопоставьте время события 06:03 с приёмом пакета 06:14. Подпишите итог сверки.',correct:'audit-drift',options:[{id:'audit-late',label:'Рабочий опоздал на смену'},{id:'audit-drift',label:'Задержка передачи · 11 минут'},{id:'audit-missing',label:'Отметка узла отсутствует'}],hint:'В реестре записано время доставки, а не время прибытия.'}
 ])
});

// The result is a projection of the already locked permit decision; the
// ration clerk cannot change Ivo's fate independently of the checkpoint.
export function rationRecord(decision,name){
 const admitted=decision==='witness';
 return {admitted,rows:[
  {time:'Ваш наряд',source:name,record:'Допущен · 1 паёк'},
  {time:'VII–17',source:'Иво Грант',record:admitted?'Исправлено · паёк выдан':'Опоздание в реестре · паёк удержан'}
 ]};
}

// Alternate checks are tied to native interactions. Baseline puzzles remain
// available to every background, and every route still needs the physical audit.
export const ARRIVAL_SKILL_ACTIONS=Object.freeze({
 'trust-copy':{skill:'communication',label:'[Коммуникация] Попросить Иво о копии наряда',evidence:['testimony','sealEvidence']},
 'protocol-copy':{skill:'protocol',label:'[Знание порядков] Запросить заверенную копию реестра',evidence:['sealEvidence']},
 'observe-seal':{skill:'observation',label:'[Наблюдательность] Осмотреть следы на восковой печати',evidence:['sealEvidence']},
 'tech-audit':{skill:'technique',label:'[Техника] Включить самопроверку узла',evidence:['auditReceipt']}
});
