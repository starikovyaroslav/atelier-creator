import {FREIGHT_OBJECTS,TITHE_LABELS,newFreightWorkbench,advanceFreightWorkbench} from './tithe-freight-proof.mjs';
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
const field=(verb,id,label)=>({verb,id,label});
const cargoFields=(a)=>[
 field('inspect','lot',a?'Номер A-17':'Номер Б-04'),
 field('inspect','contents',a?'Провизия · пайки':'Фильтры · машинный отсек'),
 field('inspect','seal','Пломба цела · текущая смена'),
 field('record',a?'cargo-a17':'cargo-b04','Внести осмотр в личное дело')
];
const ledgerFields=[
 field('inspect','invoice','Накладная: A-17 / A-17 / Б-04'),
 field('inspect','a17-reference','Приложить сверенный A-17'),
 field('inspect','b04-reference','Приложить сверенный Б-04'),
 field('mark','a17-duplicate','Отметить повторную строку A-17'),
 field('mark','b04-reference','Отметить строку Б-04'),
 field('confirm','corrected-ledger','Подтвердить сопоставление')
];
const scaleControls=[
 field('inspect','zero-reference','Проверить нулевую контрольную отметку'),
 field('select','a17','Выбрать проверенный лот A-17'),
 field('measure','a17','Выполнить замер'),
 field('inspect','reading-one','Считать показание установленной партии'),
 field('record','measurement','Записать измерение')
];
const FIELDS={
 'tithe-open':[field('inspect','invoice','Открыть накладную текущей смены'),field('take','invoice','Взять накладную')],
 'tithe-inspect-west':cargoFields(true),'tithe-inspect-east':cargoFields(false),
 'tithe-measure':scaleControls,
 'tithe-measure-assisted':[field('self-test','zero-reference','Самопроверка контрольной отметки'),...scaleControls.slice(2)],
 'tithe-reconcile':ledgerFields,
 'tithe-reconcile-assisted':[field('compare','verified-references','Сопоставить две проверенные партии'),...ledgerFields.slice(3)],
 'tithe-observe-stock':[field('inspect','stock-indicator','Осмотреть отметку на партии A-17'),field('record','cargo-outcome','Зафиксировать назначение груза')],
 'tithe-observe-allocation':[field('inspect','allocation-indicator','Осмотреть состояние ведомости'),field('record','outcome','Зафиксировать видимый результат')]
};
const guidance={
 'tithe-open':'Проверьте накладную перед получением.',
 'tithe-inspect-west':'Осмотрите маркировку, содержимое и пломбу, затем зарегистрируйте результат.',
 'tithe-inspect-east':'Осмотрите независимую партию фильтров. Она не относится к пайкам.',
 'tithe-measure':'Проверьте контрольную отметку платформы, выберите партию и снимите показание.',
 'tithe-measure-assisted':'Прежний опыт позволяет запустить самопроверку, но реальный замер обязателен.',
 'tithe-reconcile':'Приложите обе проверенные записи, найдите повтор строки и подтвердите сверку.',
 'tithe-reconcile-assisted':'Знание ведомости ускоряет сопоставление, но не заменяет проверку обеих партий.',
 'tithe-observe-stock':'Проверьте видимую отметку на физической партии A-17.',
 'tithe-observe-allocation':'Сверьте подтверждённое назначение в ведомости и неизменность партии Б-04.'
};
const stockText={report:'A-17: официальный учёт · ожидание проверки',redistribute:'A-17: подтверждённый запас для жителей',negotiated:'A-17: исправленная ведомость · совместный учёт'};
export function freightObjectFields(id){return FIELDS[id]?.map(f=>({...f}))??null;}
// Display only states the typed workbench accepted AND the current native
// model acknowledged. Opening or inspecting the view never awards evidence.
export function titheScaleStatus(model,visuals,pendingMode=null){
 if(pendingMode)return{kind:'pending',text:pendingMode==='zeroed'?'Ожидается подтверждение нулевой отметки.':'Ожидается подтверждение показания весов.'};
 const steps=model?.steps??[];
 if(steps.some(s=>s.verb==='measure'&&s.field==='a17'))return visuals.ready('scale','reading')?{kind:'reading',text:TITHE_LABELS.a17Reading}:{kind:'unconfirmed',text:'Текущее показание весов не подтверждено.'};
 if(steps.some(s=>s.field==='zero-reference'&&['inspect','self-test'].includes(s.verb))&&visuals.ready('scale','zeroed'))return{kind:'zeroed',text:'Нулевая отметка проверена: 0,00 · платформа пуста.'};
 if(steps.some(s=>s.field==='zero-reference'))return{kind:'unconfirmed',text:'Текущее положение весов не подтверждено.'};
 return{kind:'idle',text:'Проверьте нулевую контрольную отметку.'};
}
export function createFreightObjectUI(action,state,visuals,onCommit){
 let model=newFreightWorkbench(action,state),closed=false,busy=false,committing=false,accepted=false,pendingMode=null,observing=false;
 const config=FREIGHT_OBJECTS[action],fields=FIELDS[action],measurement=action.startsWith('tithe-measure'),observation=action==='tithe-observe-stock'||action==='tithe-observe-allocation';
 if(!fields)throw Error('Missing Tithe workbench');
 const root=el('section','shift-object-workbench tithe-freight-workbench'),intro=el('p','tithe-workbench-guidance',guidance[action]),paper=el('section','shift-object-paper'),controls=el('div','shift-object-controls'),reading=el('div','shift-panel-reading'),feedback=el('p','shift-object-feedback');
 feedback.setAttribute('role','status');reading.setAttribute('aria-live','polite');root.dataset.titheObject=action;
 root.append(el('h3','shift-object-title',config.title),intro);
 const physical=measurement||observation;const viewButton=physical?el('button','tithe-observe-device','Посмотреть устройство'):null;if(viewButton){root.dataset.tithePhysical=action==='tithe-observe-allocation'?'ledger':'scale';viewButton.type='button';viewButton.dataset.titheViewToggle='true';viewButton.onclick=()=>{if(closed)return;observing=!observing;render();viewButton.focus({preventScroll:true});};}
 if(action==='tithe-open'){paper.append(el('strong','shift-object-kicker','Накладная текущей смены'),el('p','','A-17 · провизия'),el('p','','A-17 · повторная строка'),el('p','','Б-04 · фильтры'));}
 if(action==='tithe-inspect-west'||action==='tithe-inspect-east'){paper.append(el('strong','shift-object-kicker',action==='tithe-inspect-west'?'Партия A-17':'Партия Б-04'),el('p','',action==='tithe-inspect-west'?TITHE_LABELS.a17:TITHE_LABELS.b04));}
 if(action.startsWith('tithe-reconcile')){paper.append(el('strong','shift-object-kicker','Проверенные источники'),el('p','',TITHE_LABELS.invoice),el('p','',TITHE_LABELS.a17),el('p','',TITHE_LABELS.b04));}
 if(paper.childElementCount)root.append(paper);
 function render(){
  root.dataset.titheObjectStep=String(model.index);
  root.dataset.titheObjectComplete=String(accepted);
  const completed=model.steps.map(s=>s.verb+':'+s.field);
  for(const b of controls.querySelectorAll('button')){b.disabled=busy||accepted;b.setAttribute('aria-pressed',String(completed.includes(b.dataset.titheVerb+':'+b.dataset.titheField)));}
  if(measurement){const status=titheScaleStatus(model,visuals,pendingMode);reading.textContent=status.text;reading.dataset.titheScaleStatus=status.kind;}
  else if(observation)reading.textContent=model.index>0&&visuals.outcomeReady(state)?stockText[state.decision]+' · один фактический лот; Б-04 — фильтры, резерв не изменён.':'Осмотрите нативную отметку, чтобы зафиксировать результат.';
  if(viewButton){root.dataset.titheView=observing?'observe':'controls';intro.hidden=controls.hidden=observing;paper.hidden=observing||!paper.childElementCount;viewButton.textContent=observing?'Вернуться к управлению':root.dataset.tithePhysical==='scale'?'Посмотреть весы':'Посмотреть ведомость';viewButton.setAttribute('aria-pressed',String(observing));}
 }
 async function ensureScale(mode){
  pendingMode=mode;render();try{visuals.show('scale',mode,{retry:true});const ready=await visuals.wait('scale',mode);return !closed&&ready;}finally{pendingMode=null;}
 }
 async function choose(f){
  if(closed||busy||accepted)return;
  // A failed storage commit leaves the completed proof available for a
  // second explicit click, preserving the existing engine/UI state.
  const next=advanceFreightWorkbench(model,f.verb,f.id,state);
  if(!next){feedback.textContent='Предметная запись недоступна.';return;}
  if(next.status==='retry'){feedback.textContent=next.feedback;return;}
  if(observation&&!visuals.outcomeReady(state)){feedback.textContent='Физическая ведомость ещё не подтверждена движком.';return;}
  busy=true;render();
  try{
   if(measurement){
    if(f.id==='zero-reference'&&!await ensureScale('zeroed')){feedback.textContent='Нулевая отметка не подтверждена. Повторите проверку.';return;}
    if(f.verb==='measure'){if(!await ensureScale('reading')){feedback.textContent='Нативное показание не подтверждено. Повторите замер.';return;}}
    if((f.id==='reading-one'||f.verb==='record')&&!visuals.ready('scale','reading')){feedback.textContent='Сначала получите подтверждённое показание весов.';return;}
   }
   if(closed)return;
   if(next.status==='complete'){
    committing=true;accepted=Boolean(onCommit(next.proof));committing=false;
    if(!accepted){feedback.textContent='Не удалось сохранить. Запись не принята; можно повторить последнее действие.';return;}
    model=next.model;feedback.textContent='Запись принята.';
   }else{model=next.model;feedback.textContent='Сведения проверены. Продолжите сверку.';}
  }finally{busy=false;if(!closed)render();}
 }
 for(const f of fields){const b=el('button','shift-object-field',f.label);b.type='button';b.dataset.titheVerb=f.verb;b.dataset.titheField=f.id;b.onclick=()=>choose(f);controls.append(b);}
 if(measurement||observation)root.append(reading);
 if(viewButton)root.append(viewButton);root.append(controls,feedback);render();
 return{element:root,close(){closed=true;if(measurement&&!committing&&!accepted)visuals.sync(state);}};
}
