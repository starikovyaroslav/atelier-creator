// Stable authoring identifiers; these define the approved solo episode only.
// Existing Python multiplayer contracts remain unchanged.
export const CAMPAIGN_DEFAULT={head:'human',bodyType:'male',kit:'worker',top:'maleCoatTop',bottom:'maleCoatBottom',footwear:'boots',topColor:'#49564d',bottomColor:'#414849',footwearColor:'#393b3a',hair:'#3b332c',hairstyle:'short01'};
export const ITEM = {
 entrySlip:{name:'Временный наряд',description:'Позывной зарегистрирован на сегодня. Сектор VII, запись 17. До сверки печати северный проход закрыт.',kind:'document'},
 permit:{name:'Пропуск VII',description:'Печать допуска в мануфакториум.',kind:'document'},
 cargoWest:{name:'Опечатанная провизия',description:'Партия А-17. Пломба сохранилась.',kind:'cargo'},
 cargoEast:{name:'Ящик фильтров',description:'Партия Б-04. Требует сверки с накладной.',kind:'cargo'},
 invoice:{name:'Накладная десятины',description:'Два груза: А-17 и Б-04. Запись о недостаче сделана не в тот день.',kind:'document'},
 maintenance:{name:'Журнал техноадепта',description:'Цепь: питание → стабилизация → вокс. Контур аварийного сброса не нужен.',kind:'document'},
 fuse:{name:'Запасной модуль',description:'Опечатанный резервный компонент вокс-узла.',kind:'part'},
 filter:{name:'Фильтр М-7',description:'Позволяет пройти через запылённый служебный участок.',kind:'equipment'},
 signal:{name:'Квитанция сигнала',description:'Ответ ретранслятора. Вокс-сеть восстановлена.',kind:'document'}
};
const point=(id,x,z,name,action,detail,kind='interact')=>({id,x,z,name,action,detail,kind,range:2.5});
const prefect=(id,action,detail,kind)=>point(id,0,5,'Вокс-узел префекта',action,detail,kind);
export const CHAPTERS=[
 {id:'permit',title:'Пропуск в нижний улей',description:'Обрети право работать в секторе VII.',credits:50,xp:25,stages:['arrival','seal','permit-report']},
 {id:'tithe',title:'Десятина',description:'Найди расхождение в имперском учёте и реши судьбу грузов.',credits:95,xp:45,stages:['tithe-order','cargo','tithe-decision']},
 {id:'vox',title:'Голоса в статике',description:'Выясни причину аварии и верни связь мануфакториуму.',credits:150,xp:75,stages:['vox-order','diagnose','fuse','repair','signal','final-report']}
];
export const TARGETS={
 arrival:prefect('arrival','Принять допуск','Поговорите с префектом. Сектор VII ждёт новую рабочую смену.','accept'),
 seal:point('seal',-4,-13,'Терминал допуска','Сверить печать','У ворот VII найдите действующий пропуск. Стражник может подсказать, что проверять.','puzzle'),
 'permit-report':prefect('permit-report','Сдать проверку','Передайте код ответа. После проверки откроется северный служебный проход.','turnin'),
 'tithe-order':prefect('tithe-order','Получить наряд','Префект обнаружил недостачу. Получите накладную десятины.','accept'),
 'cargo-west':point('cargo-west',-7,12,'Западный ящик','Проверить груз А','Сверьте пломбу с накладной. Мара знает, почему груз не был учтён.','puzzle'),
 'cargo-east':point('cargo-east',7,12,'Восточный ящик','Проверить груз Б','Сверьте вторую поставку. Сари слышала разговор возле ящиков.','puzzle'),
 'tithe-decision':prefect('tithe-decision','Решить судьбу грузов','Обе поставки найдены. Кто ответит за расхождение?','choice'),
 'vox-order':prefect('vox-order','Принять приказ','Вокс-сеть мануфакториума обесточена. Отправляйтесь за ворота VII.','accept'),
 diagnose:point('diagnose',-2,-29,'Техноадепт Сигма-17','Изучить журнал','Узнайте причину аварии и получите схему абстрактного вокс-контура.','investigate'),
 fuse:point('fuse',0,22,'Шкаф ЗИП','Забрать запчасть','Резервный модуль находится на транзитном ярусе. Возьмите также защитный фильтр.','collect'),
 repair:point('repair',0,-28,'Панель распределения','Восстановить цепь','Установите модуль и восстановите связь по журналу техноадепта.','puzzle'),
 signal:point('signal',0,-34,'Вокс-ретранслятор','Проверить линию','Проверьте контрольный ответ от дальней станции.','scan'),
 'final-report':prefect('final-report','Передать итоговый отчёт','Связь восстановлена. Решите, какую версию событий передать префекту.','choice')
};
export const STAGES=CHAPTERS.flatMap(c=>c.stages);
export const SEAL_CASE={title:'Терминал VII · сверка допуска',text:'На экране три архивные записи. Сверьте их с временным нарядом, который выдал префект. Старую печать и запись соседнего сектора принимать нельзя.',hint:'Стражник: сверяй номер, сектор и статус допуска. Действительная печать не отозвана.',options:[
 {id:'s-recalled',label:'VII–17 / отозвана',detail:'Вчерашняя запись. Печать погашена.'},
 {id:'s-valid',label:'VII–17 / действительна',detail:'Сегодняшняя смена. Сектор VII.'},
 {id:'s-wrong',label:'VIII–17 / действительна',detail:'Соседний сектор. Другой допуск.'}
],correct:'s-valid'};
export const CARGO_CASES={
 'cargo-west':{title:'Ящик А · провизия',text:'На ящике три отметки: номер партии, вид груза и состояние пломбы. Откройте сведения о накладной и сопоставьте их с маркировкой.',hint:'Мара говорила: западная поставка — рационы, пломбу не вскрывали.',options:[
  {id:'west-correct',label:'А-17 / провизия / цела',detail:'Маркировка и пломба совпадают.'},{id:'west-wrong',label:'Б-04 / фильтры / цела',detail:'Это другая партия.'},{id:'west-damage',label:'А-17 / вскрыта',detail:'В журнале такой отметки нет.'}],correct:'west-correct'},
 'cargo-east':{title:'Ящик Б · фильтры',text:'В учётном журнале указан предыдущий день, но товар привезли с сегодняшней сменой. Проверьте номер, содержимое и фактическую дату.',hint:'Сари слышала: восточную поставку доставили сегодня.',options:[
  {id:'east-wrong',label:'Б-04 / провизия / вчера',detail:'Тип и дата не совпадают.'},{id:'east-correct',label:'Б-04 / фильтры / сегодня',detail:'Совпадает с маркировкой.'},{id:'east-damage',label:'Б-04 / пломба сорвана',detail:'На ящике нет повреждений.'}],correct:'east-correct'}
};
export const TITHE_CHOICES=[
 {id:'report',label:'Доложить о нарушении',detail:'Сдать оба груза и указать имя торговки. Префект одобрит, жители не забудут.'},
 {id:'bargain',label:'Договориться о возврате',detail:'Исправить учёт и передать грузы без обвинения. Компромисс, который устроит обе стороны.'},
 {id:'mercy',label:'Оставить часть провизии жителям',detail:'В отчёте скрыть недостачу, фильтры сдать. Мара и Сари будут благодарны.'}
];
export const REPAIR_CASE={title:'Вокс-узел · восстановление сигнала',text:'Соберите логический путь от источника к вокс-узлу. Журнал Сигмы указывает три последовательных этапа; лишний контур сбрасывает сигнал.',hint:'Питание → стабилизация → вокс. Не включайте аварийный сброс.',nodes:[
 {id:'power',label:'Питание'},{id:'reset',label:'Аварийный сброс'},{id:'voice',label:'Вокс'},{id:'stabilize',label:'Стабилизация'}
],correct:['power','stabilize','voice']};
export const FINAL_CHOICES=[
 {id:'official',label:'Передать официальный отчёт',detail:'Подчеркнуть выполнение приказа. Префект сочтёт сектор восстановленным по установленному порядку.'},
 {id:'truth',label:'Рассказать, что происходило на самом деле',detail:'Сообщить о недостаче, страхе рабочих и причинах аварии. Жители услышат, что их слова не забыты.'}
];
export const DISTRICTS=[
 {id:'factory',title:'Мануфакториум',x:0,z:-29,description:'Вокс-сеть, аварийный цех и ретранслятор'},
 {id:'gate',title:'Ворота VII',x:0,z:-13,description:'Контроль допуска и северный проход'},
 {id:'market',title:'Нижний рынок',x:0,z:8,description:'Префект, торговые ряды и десятина'},
 {id:'transit',title:'Транзитный ярус',x:0,z:22,description:'Склад ЗИП и резервные детали'}
];
export const stageIndex=id=>STAGES.indexOf(id);
export const chapterIndex=id=>CHAPTERS.findIndex(c=>c.stages.includes(id));
export function validateCampaignContent(){
 const ids=new Set();for(const c of CHAPTERS){if(ids.has(c.id))throw Error('Duplicate chapter '+c.id);ids.add(c.id);}
 for(const id of STAGES){if(id!=='cargo'&&!TARGETS[id])throw Error('Unknown stage '+id);}
 for(const [id,t] of Object.entries(TARGETS))if(t.id!==id||![t.x,t.z,t.range].every(Number.isFinite))throw Error('Invalid target '+id);
 for(const puzzle of [SEAL_CASE,...Object.values(CARGO_CASES)])if(puzzle.options.filter(x=>x.id===puzzle.correct).length!==1)throw Error('Invalid puzzle '+puzzle.title);
 if(REPAIR_CASE.correct.some(id=>!REPAIR_CASE.nodes.some(x=>x.id===id)))throw Error('Invalid repair circuit');
 return true;
}
