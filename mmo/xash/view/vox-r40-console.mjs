// Original Vox instrument panel. All trials are transient; only existing native
// trace-authorized chapter.answer(action) may commit a campaign event.
const VOX_R40_ACTIONS=Object.freeze({
 'diagnose-vox':Object.freeze({kind:'diagnostic',target:'diagnostic',required:['open-vox']}),
 'repair-vox':Object.freeze({kind:'distribution',target:'distribution',required:['diagnose-vox','take-module']}),
 'check-signal':Object.freeze({kind:'relay',target:'relay',required:['repair-vox']})
});
const VOX_R40_READINGS=Object.freeze([
 Object.freeze({id:'power',label:'Питание',reading:'18 / 24 В',detail:'Вход ниже номинала. Первичная линия разомкнута.',level:75}),
 Object.freeze({id:'stability',label:'Стабилизатор',reading:'НЕТ ОТВЕТА',detail:'Контрольный блок ожидает входное питание.',level:0}),
 Object.freeze({id:'link',label:'Вокс-линия',reading:'ЦЕПЬ ЦЕЛА',detail:'Проверка целостности пройдена. Нет рабочего сигнала.',level:100})
]);
const VOX_R40_REPAIR=Object.freeze([
 Object.freeze({id:'power',label:'Подать питание',idle:'24 В · модуль готов',active:'24 В · подано'}),
 Object.freeze({id:'stability',label:'Проверить стабилизацию',idle:'Ожидает питание',active:'Стабилизация подтверждена'}),
 Object.freeze({id:'link',label:'Запустить вокс-связь',idle:'Ожидает стабилизацию',active:'Линия готова к проверке'})
]);
const VOX_R40_FAULTS=Object.freeze([
 Object.freeze({id:'antenna',label:'Антенна'}),Object.freeze({id:'ledger',label:'Журнал учёта'}),Object.freeze({id:'power',label:'Цепь питания'})
]);
const VOX_R40_SECTORS=['IV','VII','IX'],VOX_R40_CODES=[17,24,31];
function voxR40Has(state,id){return state?.used?.[id]===true;}
export function voxR40Action(id){return Object.hasOwn(VOX_R40_ACTIONS,id)?VOX_R40_ACTIONS[id]:null;}
export function voxR40Goal(state,calibrationAvailable=false){
 if(!voxR40Has(state,'open-vox'))return 'Найдите Сигму и возьмите журнал узла.';
 if(!voxR40Has(state,'diagnose-vox')&&!voxR40Has(state,'take-module'))return 'Снимите показания диагностического пульта и возьмите резервный модуль.';
 if(!voxR40Has(state,'diagnose-vox'))return 'Найдите первичный сбой на диагностическом пульте.';
 if(!voxR40Has(state,'take-module'))return 'Возьмите резервный модуль. Защитный фильтр — по желанию.';
 if(!voxR40Has(state,'repair-vox'))return 'Восстановите линию у распределителя: питание, стабилизация, связь.';
 if(!voxR40Has(state,'check-signal'))return 'Поднимитесь к ретранслятору и проверьте контрольный ответ.';
 if(!state.decisions?.vox)return 'Передайте доклад префекту.'+(calibrationAvailable?' Дополнительно: калибровка линии.':'');
 return 'Пройдите к служебному выходу. Доклад внесён в дело.';
}
export function voxR40Presentation(state){
 if(state?.chapter!=='vox'||state.finished)return [];
 return Object.entries(VOX_R40_ACTIONS).filter(([a])=>voxR40Has(state,a)).map(([a,d])=>({id:d.target,description:'Просмотреть сохранённые показания',instrument:a}));
}
export function voxR40Evidence(state){
 const items=[];
 if(voxR40Has(state,'diagnose-vox'))items.push('Диагноз узла: первичный сбой питания (18 В вместо 24 В).');
 if(voxR40Has(state,'repair-vox'))items.push('Питание, стабилизация и вокс-линия восстановлены.');
 if(voxR40Has(state,'check-signal'))items.push('Контрольный ответ VII-24 подтверждён.');
 if(voxR40Has(state,'vox-calibrate'))items.push('Дополнительная калибровка подтверждена.');
 return items;
}
export class VoxR40Session{
 constructor(action,state){
  const cfg=voxR40Action(action);
  if(!cfg||state?.chapter!=='vox'||state.finished||voxR40Has(state,action)||!cfg.required.every(id=>voxR40Has(state,id))||(action==='repair-vox'&&state.progress?.items?.fuse!==1))throw Error('Пульт недоступен для текущего наряда');
  this.action=action;this.kind=cfg.kind;this.closed=false;this.committed=false;this.busy=false;this.reset();
 }
 get available(){return !this.closed&&!this.committed&&!this.busy;}
 reset(){
  if(!this.available)return false;
  this.inspected=new Set();this.fault=null;this.steps=0;this.sector=null;this.code=null;this.verified=false;this.message='Локальная проба. Наряд пока не изменён.';return true;
 }
 close(){this.closed=true;}
 inspect(id){
  if(!this.available)return false;
  if(this.kind==='diagnostic'&&VOX_R40_READINGS.some(r=>r.id===id)){this.inspected.add(id);this.verified=false;this.message='Показание снято. Сопоставьте состояние линий.';return true;}
  if(this.kind==='relay'&&id==='packet'){this.inspected.add(id);this.verified=false;this.message='Входящий пакет прочитан. Установите ответный сектор и код.';return true;}
  return false;
 }
 chooseFault(id){
  if(!this.available||this.kind!=='diagnostic'||!VOX_R40_FAULTS.some(f=>f.id===id))return false;
  this.fault=id;this.verified=false;this.message='Выбран предполагаемый первичный сбой.';return true;
 }
 operate(id){
  if(!this.available||this.kind!=='distribution'||!VOX_R40_REPAIR.some(s=>s.id===id))return false;
  const i=VOX_R40_REPAIR.findIndex(s=>s.id===id);
  if(i<this.steps){this.message='Эта операция уже выполнена в локальной пробе.';return false;}
  if(i!==this.steps){this.message=i===1?'Стабилизация ждёт входного питания.':'Связь ждёт подтверждённой стабилизации.';return false;}
  this.steps++;this.message=this.steps===3?'Локальная проба завершена. Закрепите ремонт, чтобы восстановить узел.':VOX_R40_REPAIR[i].active+'. Это пока локальная проба.';return true;
 }
 selectSector(id){
  if(!this.available||this.kind!=='relay'||!VOX_R40_SECTORS.includes(id))return false;
  this.sector=id;this.verified=false;this.message='Сектор установлен локально.';return true;
 }
 selectCode(code){
  if(!this.available||this.kind!=='relay'||!VOX_R40_CODES.includes(code))return false;
  this.code=code;this.verified=false;this.message='Код установлен локально.';return true;
 }
 verify(){
  if(!this.available)return false;
  this.verified=false;
  if(this.kind==='diagnostic'){
   if(this.inspected.size!==3){this.message='Снимите все три показания, чтобы отделить причину от следствия.';return false;}
   if(this.fault!=='power'){this.message='Целостность вокс-линии подтверждена; журнал — запись, а не физическая причина. Проверьте вход питания.';return false;}
   this.verified=true;this.message='Диагноз совпадает с показаниями. Запишите его в наряд.';return true;
  }
  if(this.kind==='relay'){
   if(!this.inspected.has('packet')){this.message='Сначала считайте входящий пакет.';return false;}
   if(this.sector!=='VII'||this.code!==24){this.message='Ответ не совпадает с входящим пакетом. Измените сектор или код.';return false;}
   this.verified=true;this.message='Ответ совпадает. Зафиксируйте контрольную проверку.';return true;
  }
  return false;
 }
 get ready(){return this.available&&(this.kind==='distribution'?this.steps===3:this.verified);}
 confirm(commit){
  if(!this.ready||typeof commit!=='function')return false;
  this.busy=true;
  try{
   if(commit(this.action)!==true){this.message='Наряд не сохранён. Проверьте положение и повторите подтверждение.';return false;}
   this.committed=true;this.closed=true;return true;
  }finally{this.busy=false;}
 }
}
const voxR40Node=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
function voxR40Frame(root,title,subtitle,mode){
 const frame=voxR40Node('section','vox-r40-frame');
 const crown=voxR40Node('header','vox-r40-crown');crown.append(voxR40Node('span','vox-r40-kicker','СЕКТОР VII · ВОКС'),voxR40Node('span','vox-r40-mode',mode));frame.append(crown,voxR40Node('h3','vox-r40-title',title),voxR40Node('p','vox-r40-subtitle',subtitle));root.replaceChildren(frame);return frame;
}
function voxR40Row(title,value,detail,level){
 const row=voxR40Node('div','vox-r40-reading');row.append(voxR40Node('span','vox-r40-reading-label',title),voxR40Node('strong','vox-r40-reading-value',value));
 if(level!==undefined){const gauge=voxR40Node('span','vox-r40-gauge');gauge.setAttribute('aria-hidden','true');const fill=voxR40Node('i','');fill.style.width=level+'%';gauge.append(fill);row.append(gauge);}
 row.append(voxR40Node('span','vox-r40-detail',detail));return row;
}
export function mountVoxR40Console(root,session,{commit}){
 if(!(session instanceof VoxR40Session))throw Error('Неверная сессия пульта');
 const label={diagnostic:'Диагностика линии',distribution:'Распределитель питания',relay:'Контрольный ретранслятор'}[session.kind];
 function render(focusKey=null){
  if(session.closed)return;
  const desc={diagnostic:'Снимите показания трёх линий. Найдите первичную причину, а не следствие.',distribution:'Резервный модуль получен. Проведите операции в локальной пробе и только потом закрепите ремонт.',relay:'Считайте входящий пакет; настройте ответ и проверьте совпадение.'}[session.kind];
  const frame=voxR40Frame(root,label,desc,'ЛОКАЛЬНАЯ ПРОБА · НЕ СОХРАНЕНО');
  const controls=[];
  const btn=(parent,key,text,fn,{pressed,disabled=false,primary=false}={})=>{
   const b=voxR40Node('button','arrival-option vox-r40-key'+(primary?' vox-r40-primary':''),text);b.type='button';b.dataset.voxControl=key;b.disabled=disabled;
   if(pressed!==undefined)b.setAttribute('aria-pressed',String(pressed));
   b.addEventListener('click',()=>{if(!session.available)return;fn();if(!session.closed)render(key);});
   parent.append(b);controls.push(b);return b;
  };
  if(session.kind==='diagnostic'){
   const grid=voxR40Node('div','vox-r40-grid');for(const m of VOX_R40_READINGS){const seen=session.inspected.has(m.id),card=voxR40Node('div','vox-r40-card');card.append(voxR40Row(m.label,seen?m.reading:'—',seen?m.detail:'Показание ещё не снято.',seen?m.level:undefined));btn(card,'inspect-'+m.id,'Снять показание: '+m.label,()=>session.inspect(m.id),{pressed:seen});grid.append(card);}frame.append(grid);
   const options=voxR40Node('div','vox-r40-switches');frame.append(voxR40Node('div','vox-r40-section-label','ПЕРВИЧНЫЙ СБОЙ'),options);
   for(const f of VOX_R40_FAULTS)btn(options,'fault-'+f.id,f.label,()=>session.chooseFault(f.id),{pressed:session.fault===f.id});
   btn(frame,'verify','Сверить диагноз',()=>session.verify(),{primary:true});
  }else if(session.kind==='distribution'){
   const grid=voxR40Node('div','vox-r40-grid');
   for(const [i,s] of VOX_R40_REPAIR.entries()){const done=session.steps>i,card=voxR40Node('div','vox-r40-card'+(done?' vox-r40-done':''));card.append(voxR40Row('0'+(i+1),done?s.active:s.idle,done?'Локальная операция выполнена':i===session.steps?'Операция доступна для пробы':'Ожидает предыдущую операцию',done?100:0));btn(card,'operate-'+s.id,s.label,()=>session.operate(s.id),{pressed:done});grid.append(card);}frame.append(grid);
  }else{
   const read=voxR40Node('div','vox-r40-packet');read.append(voxR40Row('Входящий пакет',session.inspected.has('packet')?'VII–24':'—',session.inspected.has('packet')?'Полученный пакет соответствует локальному протоколу.':'Прочитайте сигнал на ретрансляторе.'));btn(read,'inspect-packet','Считать входящий пакет',()=>session.inspect('packet'),{pressed:session.inspected.has('packet')});frame.append(read);
   const sect=voxR40Node('div','vox-r40-switches'),code=voxR40Node('div','vox-r40-switches');frame.append(voxR40Node('div','vox-r40-section-label','СЕКТОР'),sect,voxR40Node('div','vox-r40-section-label','КОД ОТВЕТА'),code);
   for(const s of VOX_R40_SECTORS)btn(sect,'sector-'+s,'Сектор '+s,()=>session.selectSector(s),{pressed:session.sector===s});
   for(const c of VOX_R40_CODES)btn(code,'code-'+c,'Код '+c,()=>session.selectCode(c),{pressed:session.code===c});
   btn(frame,'verify','Сверить контрольный ответ',()=>session.verify(),{primary:true});
  }
  const status=voxR40Node('p','vox-r40-status',session.message);status.setAttribute('role','status');status.setAttribute('aria-live','polite');frame.append(status);
  const footer=voxR40Node('div','vox-r40-footer');frame.append(footer);
  btn(footer,'reset','Сбросить пробу',()=>session.reset());
  btn(footer,'confirm',{diagnostic:'Записать диагноз',distribution:'Зафиксировать ремонт',relay:'Записать контрольный ответ'}[session.kind],()=>session.confirm(commit),{disabled:!session.ready,primary:true});
  const focus=controls.find(b=>b.dataset.voxControl===focusKey&&!b.disabled)??controls.find(b=>!b.disabled);
  focus?.focus({preventScroll:true});focus?.scrollIntoView?.({block:'nearest',inline:'nearest'});
 }
 render();
}
export function mountVoxR40Archive(root,id,state){
 const action=Object.entries(VOX_R40_ACTIONS).find(([a,d])=>d.target===id&&voxR40Has(state,a));
 if(!action)return false;
 const frame=voxR40Frame(root,'Сохранённое дело узла','Только чтение. Ранее записанные результаты не изменяются.','СОХРАНЕНО · АРХИВ');
 const evidence=voxR40Evidence(state);for(const line of evidence)frame.append(voxR40Node('p','vox-r40-archive-line','✓ '+line));
 return true;
}
