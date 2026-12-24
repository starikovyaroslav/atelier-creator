// Shift VII onboarding: a real native trace opens one grounded conversation
// or inspection. Only fully implemented verbs are exposed during R1.04/05.
import {loadShiftPanel,createPanelUI} from './shift-panel-runtime.mjs';
import {evidenceUI} from './shift-evidence-ui.mjs';
import {requiresObjectProof} from './shift-object-contract.mjs';
import {createObjectUI} from './shift-object-ui.mjs';
import {NativeHiveChapter} from './hive-native-chapter.mjs';
import {shiftDomain,readShift,newShiftSave,shiftAvailable} from './shift-vii-domain.mjs';
import {MOVE_KEYS,RELEASE_NATIVE_MOVEMENT} from './native-movement-profile.mjs';
import layout from './shift-vii-layout.json' with {type:'json'};

const allowed=new Set(['accept','listen','service-access','read-rule','worker-copy','inspect-seal','archive-copy','record-signal','print-counter-copy','confirm-witness']);
const domain={...shiftDomain,options:(s,t)=>{
 const options=shiftAvailable(s,t).filter(a=>allowed.has(a.id));
 if((!t||t==='queue-witness')&&s.used.accept&&!s.used['confirm-witness']&&(!s.used.listen||!s.used['worker-copy']))options.push({id:'witness-refusal',target:'queue-witness',label:'Спросить свидетеля'});
 return options;
},append:(s,e)=>allowed.has(e.action)?shiftDomain.append(s,e):null};
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
const fmt=n=>Number(n).toFixed(3);
const lines={
 clerk:['Регистратор','Временный наряд даёт право сверить запись, а не пройти ворота. Выберите, откуда начать: очередь, служебная панель или публичный реестр.'],
 'queue-witness':['Свидетель','Я был рядом. Вот моя независимая копия. Сопоставьте её с записью Иво.'],
 worker:['Иво','Я пришёл до сигнала, но мой номер не отразился в ведомости. Копия наряда осталась у меня.'],
 engineer:['Рем','Смотрите на сигнальный узел. Сначала допуск к панели, затем проверка независимой отметки.'],
 'service-panel':['Сигнальный узел','Проверьте независимую отметку счётчика по линии своей смены.'],
 'public-registry':['Реестр смены','Сравните номер, печать и след последующей правки.'], 'public-archive':['Публичный архив','Найдите независимую архивную запись.'],
 'public-regulation':['Регламент смены','Пайковая ведомость принимается только с действительной печатью и независимой отметкой счётчика. Публичная копия хранится в архиве.']
};
export async function createShiftRuntime(engine,canvas,{storage=localStorage}={}){
 const body=document.body,command=c=>engine.em.command(c),saved=readShift(storage);
 if(saved.status==='invalid')throw Error('Не удалось прочитать изолированное сохранение Смены VII.');
 const panel=await loadShiftPanel(engine);
 let chapter,object=null,modal=false,journalOpen=false,ready=true;
 const hud=el('aside','arrival-hud'),zone=el('div','arrival-zone','СМЕНА VII'),goal=el('div','arrival-goal'),journal=el('small','arrival-save','');
 hud.append(zone,goal,journal);
 const reticle=el('span','fps-reticle'),prompt=el('span','fps-use'),capture=el('button','fps-capture','Кликните для управления');
 capture.type='button';
 const dialog=el('dialog','shift-action-dialog'),title=el('h2','arrival-dialog-title'),text=el('p','arrival-dialog-text'),choices=el('div','arrival-choices'),close=el('button','arrival-close','Закрыть');
 dialog.setAttribute('aria-label','Взаимодействие');close.type='button';dialog.append(title,text,choices,close);
 body.classList.add('arrival-story');body.append(hud,reticle,prompt,capture,dialog);
 const release=()=>{command('hive_arrival_look 0');for(const c of RELEASE_NATIVE_MOVEMENT)command(c);if(document.pointerLockElement)document.exitPointerLock();};
 command('unbind e');
 function update(){
  const locked=document.pointerLockElement===canvas,visible=ready&&!modal;
  reticle.hidden=!visible||!locked;capture.hidden=!visible||locked;
  const target=visible&&locked?chapter.candidate():null;prompt.hidden=!target;prompt.textContent=target?'E · '+target.description:'';body.dataset.shiftTarget=target?.id??'';
  const state=chapter.state;
  goal.textContent=!state.used.accept?'Подойдите к регистратору и получите временный наряд.':!state.used.listen&&!state.used['service-access']&&!state.used['read-rule']?'Выберите подход: поговорить с Иво, найти техника или прочитать регламент.':domain.options(state).length?'Исследуйте оставшиеся источники или продолжите выбранный путь.':'Источники найдены. Следующие предметные действия находятся в разработке.';
  journal.textContent='Наряд: '+(state.items.entrySlip?'получен':'ожидается')+' · факты '+state.facts.length+' · I — дело';
  body.dataset.shiftEventCount=String(state.eventCount);
 }
 function dismiss(){if(journalOpen){journalOpen=false;modal=false;chapter.pause(false);if(dialog.open)dialog.close();update();}else chapter.close();}
 function openJournal(){if(modal)return;journalOpen=true;modal=true;chapter.pause(true);release();title.textContent='Личное дело';text.textContent='Собранные материалы и источник каждого наблюдения.';choices.replaceChildren(evidenceUI(chapter.state));dialog.showModal();close.focus({preventScroll:true});update();}
 close.onclick=dismiss;
 dialog.addEventListener('cancel',e=>{e.preventDefault();dismiss();});
 chapter=new NativeHiveChapter(layout,saved.save??newShiftSave(),{storage,domain,emit:packet=>{
  if(packet.type==='chapter-modal'){
   modal=!!packet.target;
   if(modal){release();const content=lines[packet.target]??['Взаимодействие',''];title.textContent=content[0];text.textContent=packet.options.some(o=>o.id==='witness-refusal')?'Я не могу подтвердить чужой наряд вслепую. Сначала поговорите с Иво и принесите его копию, затем я дам свою отметку.':content[1];choices.replaceChildren();
    for(const option of packet.options.filter(o=>o.id!=='witness-refusal')){const b=el('button','arrival-option',option.label);b.type='button';b.dataset.shiftAction=option.id;b.onclick=()=>{if(option.id==='record-signal'){object?.close();object=createPanelUI(proof=>chapter.answer(option.id,proof),mode=>panel.show(mode));choices.replaceChildren(object.element);object.element.querySelector('button')?.focus();}else if(requiresObjectProof(option.id)){object?.close();object=createObjectUI(option.id,proof=>chapter.answer(option.id,proof),chapter.state);choices.replaceChildren(object.element);object.element.querySelector('button')?.focus();}else chapter.answer(option.id);};choices.append(b);}
    if(!dialog.open)dialog.showModal();choices.querySelector('button')?.focus();
   }else{object?.close();object=null;panel.show(chapter.state.used['record-signal']?'matched':'idle');if(dialog.open)dialog.close();}
  }else if(packet.type==='chapter-error')text.textContent=packet.message;
  update();
 }});
 capture.onclick=()=>{if(!modal){canvas.focus();canvas.requestPointerLock()?.catch?.(()=>{capture.textContent='Нажмите снова для обзора';});}};
 document.addEventListener('pointerlockchange',()=>{const locked=document.pointerLockElement===canvas;if(modal&&locked){document.exitPointerLock();return;}command('hive_arrival_look '+(locked&&!modal?'1':'0'));if(!locked)for(const c of RELEASE_NATIVE_MOVEMENT)command(c);update();});
 document.addEventListener('visibilitychange',()=>{if(document.hidden){release();dismiss();}});
 panel.show(chapter.state.used['record-signal']?'matched':'idle');update();
 body.dataset.shiftStoryReady='true';
 return {onEngineLine(line){if(chapter.observe(line))update();},handleKey(e){
   const code=e.code;if(e.type!=='keydown'||e.repeat)return false;
   if(modal){if(code==='Escape'||journalOpen&&code==='KeyI'){dismiss();return true;}return MOVE_KEYS.includes(code)&&!(code==='Space'&&e.target.closest?.('button,summary'))||code==='KeyE';}
   if(code==='KeyI'||code==='KeyJ'){openJournal();return true;}
   if(document.pointerLockElement!==canvas)return [...MOVE_KEYS,'KeyE'].includes(code)&&!(code==='Space'&&e.target===capture);
   if(code==='KeyE'){const r=chapter.request();if(r)command('hive_native_trace '+[r.token,...r.coordinates.map(fmt)].join(' '));return true;}
   return false;
 }};
}
