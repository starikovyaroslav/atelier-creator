// Production chapter beats after the native Atrium prologue. Each action
// has a stable physical target; a native trace/interaction adapter must
// authorize it before the domain reducer sees the choice. No HUD rule code.
const action=(id,target,label,requires=[],extra={})=>Object.freeze({id,target,label,requires:Object.freeze(requires),...extra});
export const HIVE_CHAPTERS=Object.freeze([
 Object.freeze({id:'tithe',map:'hive_tithe',title:'Десятина',actions:Object.freeze([
  action('open-tithe','mara','Взять накладную',[],{item:'invoice'}),
  action('inspect-west','cargo-west','Сверить А-17: провизия, пломба цела',['open-tithe'],{item:'cargoWest'}),
  action('inspect-east','cargo-east','Сверить Б-04: фильтры, сегодня',['open-tithe'],{item:'cargoEast'}),
  action('hear-sari','sari','Записать показание Сари',['open-tithe'],{item:'deliveryWitness'}),
  action('tithe-weigh','cargo-east','Техника · Проверить накладные весы',['inspect-east'],{skill:'technique',item:'weightReceipt',award:{credits:15,xp:10}}),
  action('tithe-cross-check','ledger','Знание порядков · Сверить двойную запись',['inspect-west','inspect-east'],{skill:'protocol',item:'duplicateRecord',award:{credits:10,xp:10}}),
  action('tithe-report','ledger','Доложить официально',['inspect-west','inspect-east'],{choice:'tithe',result:'report',award:{credits:95,xp:45,authority:3,residents:-2}}),
  action('tithe-bargain','ledger','Исправить ведомость без обвинения',['inspect-west','inspect-east','hear-sari'],{choice:'tithe',result:'bargain',award:{credits:80,xp:45,authority:1,residents:2}}),
  action('tithe-mercy','ledger','Выделить провизию жителям',['inspect-west','inspect-east','hear-sari'],{choice:'tithe',result:'mercy',award:{credits:55,xp:45,authority:-2,residents:3}}),
  action('tithe-depart','freight-lift','Перейти к вокс-узлу',[],{requiresChoice:'tithe',next:'vox'})
 ])}),
 Object.freeze({id:'vox',map:'hive_vox',title:'Голоса в статике',actions:Object.freeze([
  action('open-vox','sigma','Взять журнал узла',[],{item:'maintenance'}),
  action('diagnose-vox','diagnostic','Проверить цепь сигнала',['open-vox'],{item:'diagnosticReceipt'}),
  action('take-module','reserve','Получить резервный модуль',['open-vox'],{item:'fuse'}),
  action('take-filter','filter-rack','Получить защитный фильтр',['open-vox'],{item:'filter'}),
  action('repair-vox','distribution','Восстановить питание, стабилизацию и вокс',['diagnose-vox','take-module'],{consume:'fuse',item:'repairedNode'}),
  action('check-signal','relay','Проверить контрольный ответ',['repair-vox'],{item:'signal'}),
  action('vox-calibrate','diagnostic','Техника · Калибровать линию без остановки',['check-signal'],{skill:'technique',item:'calibration',award:{credits:20,xp:15}}),
  action('vox-official','report','Передать официальный доклад',['check-signal'],{choice:'vox',result:'official',award:{credits:150,xp:75,authority:2,residents:-1}}),
  action('vox-truth','report','Дополнить доклад показаниями',['check-signal'],{choice:'vox',result:'truth',award:{credits:120,xp:75,authority:-1,residents:3}}),
  action('vox-depart','freight-lift','Войти в зал распределения',[],{requiresChoice:'vox',next:'verdict'})
 ])}),
 Object.freeze({id:'verdict',map:'hive_verdict',title:'Цена порядка',actions:Object.freeze([
  action('review-records','docket','Изучить последствия трёх решений',[],{item:'caseFile'}),
  action('hear-prefect','raven','Выслушать префекта',['review-records']),
  action('hear-residents','ivo','Выслушать жителей',['review-records']),
  action('check-stock','allocation','Сверить остаток провизии',['review-records'],{item:'stockReceipt'}),
  action('verdict-mediation','ivo','Коммуникация · Собрать общее согласие',['hear-prefect','hear-residents'],{skill:'communication',item:'mediation',award:{credits:15,xp:10,residents:1}}),
  action('verdict-inventory','allocation','Наблюдательность · Перепроверить скрытый резерв',['check-stock'],{skill:'observation',item:'hiddenReserve',award:{credits:15,xp:10}}),
  action('verdict-order','council','Сохранить порядок ведомства',['hear-prefect','hear-residents','check-stock'],{choice:'verdict',result:'order',award:{credits:60,xp:40,authority:3,residents:-2}}),
  action('verdict-compromise','council','Подписать прозрачный компромисс',['hear-prefect','hear-residents','check-stock'],{choice:'verdict',result:'compromise',award:{credits:45,xp:40,authority:1,residents:2}}),
  action('verdict-residents','council','Передать контроль жителям',['hear-prefect','hear-residents','check-stock'],{choice:'verdict',result:'residents',award:{credits:25,xp:40,authority:-3,residents:4}}),
  action('verdict-depart','threshold','Посмотреть, что изменилось',[],{requiresChoice:'verdict',next:'epilogue'})
 ])}),
 Object.freeze({id:'epilogue',map:'hive_epilogue',title:'После смены',actions:Object.freeze([
  action('visit-epilogue','square','Осмотреть изменившийся район'),
  action('epilogue-reaction','ivo','Поговорить с Иво',['visit-epilogue']),
  action('finish','vista','Завершить историю',['visit-epilogue','epilogue-reaction'],{finish:true})
 ])})
]);
export const HIVE_CHAPTER_INDEX=Object.freeze(Object.fromEntries(HIVE_CHAPTERS.map(c=>[c.id,c])));
export function validateHiveChapters(chapters=HIVE_CHAPTERS){
 const ids=new Set(),chapterIds=new Set(chapters.map(c=>c.id));
 for(const [i,c] of chapters.entries()){
  const known=new Set();
  for(const a of c.actions){
   if(ids.has(a.id)||!a.target||a.requires.some(r=>!known.has(r)))throw Error('Bad authored action '+a.id);
   if(a.next&&(!chapterIds.has(a.next)||chapters[i+1]?.id!==a.next))throw Error('Non-sequential exit '+a.id);
   ids.add(a.id);known.add(a.id);
  }
  if(!c.actions.some(a=>a.next||a.finish))throw Error('Missing chapter exit '+c.id);
 }
 return true;
}
