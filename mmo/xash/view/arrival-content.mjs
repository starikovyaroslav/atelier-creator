// Original first production chapter. Stable canonical IDs; coordinates in metres.
// The native Atrium BSP and its collision/traces are authoritative for movement.
import {SEAL_CASE,ITEM} from './campaign-content.mjs';
const target=(id,name,x,z,description)=>Object.freeze({id,name,x,y:4.5,z,eye:1.35,range:2.8,description});
export const ARRIVAL_TARGETS=Object.freeze({
 clerk:target('clerk','Регистратор',-10,2.8,'Предъявить наряд'),
 worker:target('worker','Иво Грант',-10.9,10.5,'Поговорить с рабочим'),
 terminal:target('terminal','Реестр допуска',-8.9,5.45,'Проверить запись'),
 exit:target('exit','Служебный проход',-10,-5.2,'Пройти по пропуску')
});
export const ARRIVAL_ITEMS=Object.freeze({...ITEM,testimony:{name:'Свидетельство Иво',description:'Рабочий видел, что запись о смене внесена позже объявления. Учетную ошибку можно подтвердить.',kind:'document'},sealEvidence:{name:'Подтверждённая запись',description:'Журнал VII–17 содержит действительную печать текущей смены.',kind:'document'}});
export const ARRIVAL_SEAL_CASE=SEAL_CASE;
export const ARRIVAL_APPROACHES=Object.freeze([
 {id:'legal',label:'Предъявить подтверждённую печать',detail:'Регламент будет выполнен строго. Регистратор примет запись; помощь рабочему не зафиксирована.',needs:'sealEvidence',credits:50,xp:25,authority:2,residents:0},
 {id:'witness',label:'Подтвердить сбой вместе с Иво',detail:'Зарегистрировать задержанного работника как свидетеля ошибки. Учёт изменится, Иво получит допуск.',needs:'testimony',credits:40,xp:25,authority:0,residents:2}
]);
export const ARRIVAL_WORLD=Object.freeze({worldId:'hive',zoneId:'atrium-vii',version:1});
