// R34 lineage-specific launch/discovery, no hidden cross-campaign conversion.
import {readShift} from './shift-vii-domain.mjs';
import {readTithe,TITHE_SAVE_KEY} from './tithe-shift-domain.mjs';
import {SHIFT_R7_URL,TITHE_R7_URL} from './tithe-shift-launch.mjs';
import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
import {SHIFT_CAMPAIGN_KEY,SHIFT_CAMPAIGN_CHAPTERS,readShiftCampaign,inspectShiftCampaignTransition,beginShiftCampaignFromTithe} from './shift-campaign-domain.mjs';
import {acquireR34Writer,r34WriterMessage} from './shift-campaign-writer.mjs';
export const R34_HUB_URL='/xash/?shift-hub=1';
export const r34LateUrl=id=>SHIFT_CAMPAIGN_CHAPTERS.includes(id)?'/xash/?chapter='+encodeURIComponent(id)+'&shift-campaign=1':R34_HUB_URL;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
const button=(text,handler)=>{const b=el('button','arrival-option',text);b.type='button';b.onclick=handler;return b;};
const title=id=>HIVE_CHAPTER_INDEX[id]?.title??'Наряд';
export function r34HubModel(storage){
 const shift=readShift(storage),tithe=readTithe(storage),late=readShiftCampaign(storage),transition=inspectShiftCampaignTransition(storage);
 const titheCurrent=tithe.status==='ready'&&shift.status==='ready'&&same(tithe.save.source.save,shift.save);
 const lateCurrent=late.status==='ready'&&titheCurrent&&same(late.save.source.save,tithe.save);
 const lateMatchesTithe=late.status==='ready'&&tithe.status==='ready'&&same(late.save.source.save,tithe.save);
 return{shift,tithe,late,transition,titheCurrent,lateCurrent,lateMatchesTithe};
}
// Caller supplies the exact source raw value from displayed completed Tithe.
// A different snapshot requires a new deliberate confirmation. Lock is held
// while inspecting/writing, and immediately released before navigation.
export async function r34ContinueFromTithe(storage,{expectedTitheRaw,confirmedToken=null,acquire=acquireR34Writer}={}){
 let lease;try{lease=await acquire();}catch{return {status:'lock-unavailable',message:r34WriterMessage('unavailable')};}if(lease.status!=='ready')return {status:'lock-'+lease.status,message:r34WriterMessage(lease.status)};
 try{
  const info=inspectShiftCampaignTransition(storage);
  if(!lease.active||typeof expectedTitheRaw!=='string'||info.token?.titheRaw!==expectedTitheRaw)return {status:'stale',message:'Десятина изменилась или недоступна. Откройте сохранённое дело заново.'};
  if(info.status==='conflict'&&!confirmedToken)return{status:'confirm',token:info.token,message:'Другая запись Вокса будет сохранена отдельно. Повторите подтверждение только для этой Десятины.'};
  if(!['new','resume','conflict'].includes(info.status))return {status:'unavailable',message:'Сначала завершите Десятину с проверенными отметками склада. Прежние записи не изменены.'};
  const next=beginShiftCampaignFromTithe(storage,{confirmed:info.status==='conflict'&&Boolean(confirmedToken),expected:confirmedToken??info.token});
  if(next.status==='ready'&&lease.active)return {status:'ready',url:r34LateUrl(next.state.chapter),finished:next.state.finished};
  return {status:next.status,message:next.status==='stale'?'Запись изменилась. Выберите сохранение заново.':'Не удалось безопасно сохранить продолжение. Прежние записи сохранены либо помещены в архив.'};
 }finally{lease.release();}
}
export function r34CreateLateLink(storage,{expectedTitheRaw,onNavigate=url=>location.assign(url),acquire=acquireR34Writer}={}){
 const info=inspectShiftCampaignTransition(storage),label=info.status==='resume'&&info.token?.titheRaw===expectedTitheRaw?(info.active.state.finished?'Посмотреть итог · ':'Продолжить · ')+title(info.active.state.chapter):'Продолжить · Вокс';
 const wrap=el('div','shift-r7-launch'),msg=el('p','shift-replay-summary'),b=button(label,async()=>{
  if(b.disabled)return;b.disabled=true;
  try{const r=await r34ContinueFromTithe(storage,{expectedTitheRaw,confirmedToken:token,acquire});
   if(r.status==='ready'){onNavigate(r.url);return;}
   msg.textContent=r.message??'Продолжение недоступно.';token=r.status==='confirm'?r.token:null;b.textContent=token?'Сохранить прежнее дело и продолжить':label;
  }catch{token=null;msg.textContent='Не удалось открыть продолжение. Сохранение не изменено.';b.textContent=label;}finally{b.disabled=false;}
 });
 let token=null;b.dataset.r34Continue='true';msg.setAttribute('role','status');wrap.append(b,msg);return wrap;
}
// Full chapter starts only after the actual same-origin lease and selected
// save snapshot are validated. This is read-only and never creates a save.
export async function r34OpenLateSession(storage,chapter,expectedRaw,{acquire=acquireR34Writer}={}){
 let lease;try{lease=await acquire();}catch{return {status:'lock-unavailable',message:r34WriterMessage('unavailable')};}if(lease.status!=='ready')return {status:'lock-'+lease.status,message:r34WriterMessage(lease.status)};
 try{const active=readShiftCampaign(storage),raw=storage.getItem(SHIFT_CAMPAIGN_KEY);
  if(!lease.active||!SHIFT_CAMPAIGN_CHAPTERS.includes(chapter)||active.status!=='ready'||active.state.chapter!==chapter||raw!==expectedRaw){lease.release();return{status:'stale',message:'Сохранение или глава изменились. Вернитесь к личному делу.'};}
  return {status:'ready',lease,save:active.save,state:active.state};
 }catch{lease.release();return{status:'unavailable',message:'Сохранение недоступно.'};}
}
export function r34SetupHub(storage,{panel=document.querySelector('#launch .panel'),navigate=url=>location.assign(url),warning=''}={}){
 const model=r34HubModel(storage),{shift,tithe,late}=model;
 const head=el('small','','СЕКТОР VII · ЛИЧНОЕ ДЕЛО'),h=el('h1','','Смена VII'),desc=el('p','','Одна история жителя сектора: Смена → Десятина → Вокс → Совет → после смены. Старая история Прибытия и Арракис имеют отдельные сохранения.'),choices=el('div','camp-menu-actions');
 Object.assign(choices.style,{display:'grid',gap:'8px'});
 const note=text=>choices.append(el('p','camp-save-note',text));const go=(label,url)=>choices.append(button(label,()=>navigate(url)));
 if(warning)note(warning);
 // Retained continuations are always explicitly distinguishable from a new
 // active Shift; don't silently replace them on replay or missing parent.
 if(late.status==='ready'){note((model.lateCurrent?'Текущее':'Отдельно сохранённое')+' личное дело: '+title(late.state.chapter)+(late.state.finished?' · история завершена.':'.'));go((late.state.finished?'Посмотреть итог · ':'Продолжить · ')+title(late.state.chapter),r34LateUrl(late.state.chapter));}
 else if(late.status==='invalid'||late.status==='unavailable')note('Позднее сохранение не читается. Оно не будет перезаписано без отдельного подтверждения и архива.');
 if(tithe.status==='ready'){note((model.titheCurrent?'Текущая':'Отдельно сохранённая')+' Десятина'+(tithe.state.finished?' · закрыта.':' · в работе.'));if(tithe.state.finished&&!model.lateMatchesTithe)choices.append(r34CreateLateLink(storage,{expectedTitheRaw:model.transition.token?.titheRaw,onNavigate:navigate}));go(tithe.state.finished?'Открыть закрытую Десятину':'Продолжить · Десятина',TITHE_R7_URL);}
 else if(tithe.status==='invalid')note('Сохранение Десятины не читается. Старые данные не заменяются автоматически.');
 if(shift.status==='ready'){note(shift.state.finished?'Смена завершена. Продолжение Десятины доступно на экране наряда при совместимом деле.':'Смена в работе.');go(shift.state.finished?'Открыть Смену VII':'Продолжить · Смена VII',SHIFT_R7_URL);}
 else if(shift.status==='invalid')note('Сохранение Смены не читается. Для восстановления предусмотрен отдельный экран.');
 go(shift.status==='empty'?'Начать Смену VII':'Начать заново · Смена VII (на следующем экране выберите «Новая смена»)',SHIFT_R7_URL);
 note('Новая Смена не заменяет Десятину, Вокс или другие истории автоматически.');
 go('Главное меню · все истории','/');panel.replaceChildren(head,h,desc,choices);
}
