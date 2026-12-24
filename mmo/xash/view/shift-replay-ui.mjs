import {readShift} from './shift-vii-domain.mjs';
import {archiveShiftSave,inspectShiftArchive,restoreShiftArchive} from './shift-replay-storage.mjs';
import {ORIGINS} from './rpg-persona.mjs';
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
const button=(cls,label)=>{const n=el('button',cls,label);n.type='button';return n;};
const outcome={legal:'личный допуск',witness:'дело Иво подтверждено'};
const originName=id=>ORIGINS.find(o=>o.id===id)?.name??'Без специализации';
function summary(s){if(s.status==='invalid')return 'Сохранение не читается. Возможна новая смена или восстановление из архива.';if(s.status==='empty')return 'Смена готова к началу';return (s.state.finished?'Смена завершена':'Смена сохранена')+' · '+originName(s.save.origin)+' · '+s.state.eventCount+' записей'+(s.state.decision?' · '+outcome[s.state.decision]:'');}
// Secondary normal-player controls. The main launch CTA remains first and
// actionable. No automatic backup/restore or reset on loading the page.
export function setupShiftReplay({storage,demo,originLabel,status,onFresh,onResume}){
 const info=el('p','shift-replay-summary'),wrap=el('div','shift-replay-actions'),fresh=button('shift-secondary','Новая смена'),archive=button('shift-secondary','Архив сохранений'),cancelFresh=button('shift-secondary','Продолжить прежнюю смену');
 wrap.append(fresh,archive,cancelFresh);demo.before(info);demo.after(wrap);
 const modal=el('dialog','shift-title-dialog shift-replay-dialog');document.body.append(modal);
 let pending=false,busy=false;
 const close=()=>modal.close();
 function confirm(title,description,action,acceptLabel){modal.replaceChildren(el('h2','arrival-dialog-title',title),el('p','arrival-dialog-text',description));modal.setAttribute('aria-label',title);const yes=button('arrival-option',acceptLabel),no=button('arrival-close','Отмена'),msg=el('p','shift-evidence-status');msg.setAttribute('role','status');modal.append(yes,no,msg);no.onclick=close;yes.onclick=()=>{try{action();close();demo.focus({preventScroll:true});}catch{msg.textContent='Не удалось сохранить или восстановить дело. Текущее сохранение не изменено.';yes.disabled=true;}};if(!modal.open)modal.showModal();no.focus();}
 function refresh(){const saved=readShift(storage),bank=inspectShiftArchive(storage);status.textContent=pending?'Предыдущая смена сохранена в архиве. Выберите предысторию для новой.':summary(saved);info.hidden=!pending&&saved.status==='empty';info.textContent=pending?'Предыдущая смена сохранена в архиве.':summary(saved);
  demo.textContent=pending?'Начать новую смену':saved.status==='ready'?'Продолжить смену VII':'Начать смену VII';
  demo.disabled=busy||!pending&&saved.status==='invalid';
  const showOrigin=pending||saved.status==='empty';if(showOrigin){originLabel.hidden=false;demo.before(originLabel);}else originLabel.hidden=true;
  fresh.hidden=pending||saved.status==='empty';cancelFresh.hidden=!pending;archive.hidden=bank.status==='ready'&&bank.entries.length===0;
  fresh.disabled=archive.disabled=cancelFresh.disabled=busy;
 }
 fresh.onclick=()=>confirm('Начать новую смену?','Текущее дело будет сохранено в архиве. Новая смена заменит активную запись только после первого подтверждённого действия.',()=>{archiveShiftSave(storage);onFresh();pending=true;refresh();},'Сохранить прежнюю и начать новую');
 cancelFresh.onclick=()=>{pending=false;onResume();refresh();demo.focus({preventScroll:true});};
 archive.onclick=()=>{
  const result=inspectShiftArchive(storage);const list=el('div','shift-slot-list'),back=button('arrival-close','Закрыть');
  modal.setAttribute('aria-label','Архив сохранений');modal.replaceChildren(el('h2','arrival-dialog-title','Архив сохранений'),el('p','arrival-dialog-text','Выберите предыдущее дело. При восстановлении текущая смена также будет сохранена.'),list,back);
  if(result.status!=='ready')list.append(el('p','shift-evidence-status','Архив сейчас недоступен.'));
  for(const entry of result.entries){const at=new Date(entry.at).toLocaleString('ru-RU');const n=button('arrival-option',entry.status==='ready'?at+' · '+(entry.finished?'Завершена':'В процессе')+' · '+originName(entry.origin)+' · '+entry.events+' записей'+(entry.decision?' · '+outcome[entry.decision]:''):at+' · Не читается');n.disabled=entry.status!=='ready';n.onclick=()=>confirm('Восстановить эту смену?','Текущее дело будет сохранено отдельно. Выбранная архивная запись станет активной.',()=>{restoreShiftArchive(storage,entry.key,{confirmed:true});pending=false;onResume();refresh();},'Восстановить смену');list.append(n);}
  back.onclick=close;modal.showModal();
 };
 refresh();
 return{setBusy(value){busy=!!value;for(const b of [fresh,archive,cancelFresh])b.disabled=busy;}};
}
