import {inspectShiftSlots,readShiftSlot,exportShiftSlot,importShiftSlot,validateShiftImport,rollbackShiftSlot,hasShiftBackup} from './shift-save-slots.mjs';
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
export function shiftSlotMenu(storage,selected,onSelect){
 const button=el('button','shift-secondary','Сохранения · слот '+selected);button.type='button';
 const dialog=el('dialog','shift-title-dialog');dialog.setAttribute('aria-label','Слоты сохранений');dialog.append(el('h2','arrival-dialog-title','Сохранения'));
 const list=el('div','shift-slot-list'),preview=el('p','arrival-dialog-text'),feedback=el('p','shift-evidence-status'),actions=el('div','shift-title-actions'),close=el('button','arrival-close','Закрыть');close.type='button';dialog.append(list,preview,actions,feedback,close);document.body.append(dialog);
 let slot=selected,pending=null;
 const open=el('button','arrival-option','Открыть слот'),download=el('button','arrival-option','Экспортировать'),importLabel=el('label','arrival-option','Импортировать JSON'),file=el('input'),restore=el('button','arrival-option','Восстановить резервную копию'),confirm=el('button','arrival-option','Подтвердить действие'),cancel=el('button','arrival-close','Отмена действия');
 for(const n of [open,download,restore,confirm,cancel])n.type='button';file.type='file';file.accept='.json,application/json';importLabel.append(file);actions.append(open,download,importLabel,restore,confirm,cancel);
 function refresh(){list.replaceChildren();for(const item of inspectShiftSlots(storage)){const n=el('button','arrival-option','Слот '+item.slot+' · '+(item.status==='ready'?(item.finished?'Смена закрыта':item.events+' записей'):item.status==='invalid'?'Ошибка чтения':'Пусто'));n.type='button';n.setAttribute('aria-pressed',String(item.slot===slot));n.onclick=()=>{slot=item.slot;pending=null;feedback.textContent='';refresh();};list.append(n);}
  const r=readShiftSlot(storage,slot);preview.textContent=r.status==='ready'?'Записей: '+r.state.eventCount+' · '+(r.legacy?'старое сохранение сохранится':new Date(r.updatedAt).toLocaleString('ru-RU')):r.status==='invalid'?'Данные не читаются. Можно импортировать или восстановить копию.':'Нет сохранения.';
  download.disabled=r.status!=='ready';restore.disabled=!hasShiftBackup(storage,slot);confirm.hidden=cancel.hidden=!pending;
 }
 button.onclick=()=>{slot=selected;pending=null;feedback.textContent='';refresh();dialog.showModal();};close.onclick=()=>dialog.close();open.onclick=()=>onSelect(slot);
 download.onclick=()=>{try{const blob=new Blob([exportShiftSlot(storage,slot)],{type:'application/json'}),a=el('a');a.href=URL.createObjectURL(blob);a.download='atelier-shift-slot-'+slot+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}catch{feedback.textContent='Не удалось экспортировать сохранение.';}};
 file.onchange=async()=>{const f=file.files?.[0];file.value='';if(!f)return;try{if(f.size>1024*1024)throw Error('too large');const raw=await f.text();validateShiftImport(raw);pending={kind:'import',raw,slot};feedback.textContent='Импорт в слот '+slot+'. Существующий файл будет сохранён в резервной копии.';refresh();}catch{feedback.textContent='Файл не прошёл проверку истории.';}};
 restore.onclick=()=>{pending={kind:'rollback',slot};feedback.textContent='Заменить текущее сохранение слота '+slot+' резервной копией?';refresh();};
 cancel.onclick=()=>{pending=null;feedback.textContent='Действие отменено.';refresh();};
 confirm.onclick=()=>{if(!pending||pending.slot!==slot)return;try{if(pending.kind==='import')importShiftSlot(storage,slot,pending.raw,{confirmed:true});else rollbackShiftSlot(storage,slot,{confirmed:true});pending=null;feedback.textContent='Сохранение проверено.';refresh();if(slot===selected)onSelect(slot);}catch{feedback.textContent='Данные не изменены: операция не прошла проверку.';pending=null;refresh();}};
 return button;
}
