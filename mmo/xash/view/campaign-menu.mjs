import {readCampaignSave} from './campaign.mjs';
import {settingsControls} from './campaign-settings.mjs';
const $=id=>document.getElementById(id);
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n;};
export function setupCampaignMenu(settings,onStart){
 document.body.classList.add('camp-game');
 document.body.classList.toggle('camp-reduce-motion',settings.reduceMotion);
 document.title='УЛЕЙ — Голоса в статике';
 document.querySelector('header .mode').textContent='СЕКТОР VII · ГОЛОСА В СТАТИКЕ';
 const char=document.querySelector('header a');char.href='/atelier/v10/?game=1&solo=1&campaign=1';char.textContent='Персонаж';
 document.querySelector('header a[href="/original/"]').hidden=true;
 const panel=document.querySelector('#launch .panel');
 panel.querySelector('small').textContent='СЕКТОР VII · ЭПИЗОД 01';panel.querySelector('h1').textContent='УЛЕЙ';
 const subtitle=el('h2','camp-subtitle','Голоса в статике');panel.querySelector('h1').after(subtitle);
 panel.querySelector('p').textContent='Смена начинается. В секторе пропадают поставки, а мануфакториум остался без связи. Твоя задача — выяснить, что происходит.';
 $('join-fields').hidden=false;$('access').hidden=true;document.querySelector('label[for=access]').hidden=true;
 const save=readCampaignSave();
 const change=el('p','camp-save-note',save.status==='ready'?'Есть сохранение. Продолжите с последней контрольной точки.':save.status==='invalid'?'Сохранение повреждено или несовместимо. Новая игра создаст новый сейв.':'Одиночная RPG · без сетевого сервера');
 const actions=el('div','camp-menu-actions');
 const make=(id,label,handler)=>{const b=el('button','',label);b.id=id;b.type='button';b.addEventListener('click',handler);return b;};
 const next=make('continue-game','Продолжить',()=>onStart(true));next.disabled=save.status!=='ready';
 const demo=$('demo');demo.textContent='Новая игра';demo.classList.remove('primary');demo.disabled=false;
 if(save.status==='ready')$('name').value=save.save.player.name;
 const newNote=el('p','camp-hint');newNote.hidden=true;
 let confirmNew=false;
 demo.addEventListener('click',e=>{
   e.stopImmediatePropagation();
   if((save.status==='ready'||save.status==='invalid')&&!confirmNew){confirmNew=true;newNote.textContent='Новая игра заменит существующее сохранение. Нажмите «Начать заново» ещё раз.';newNote.hidden=false;demo.textContent='Начать заново';return;}
   onStart(false);
 });
 const character=make('choose-character','Персонаж и внешность',()=>location.assign(char.href));
 const settingsPanel=el('section','camp-menu-settings');settingsPanel.hidden=true;settingsPanel.append(settingsControls(settings));
 const config=make('settings-menu','Настройки',()=>{settingsPanel.hidden=!settingsPanel.hidden;if(settingsPanel.hidden)panel.scrollTop=0;});
 actions.append(next,demo,character,config);
 panel.querySelector('#join-fields').after(change,actions,newNote,settingsPanel);
 if(window.matchMedia?.('(pointer: coarse)').matches)actions.after(el('p','camp-save-note','Управление сенсорное. Для большего обзора поверните устройство горизонтально.'));
 const loading=el('p','camp-save-note');loading.hidden=true;loading.setAttribute('role','status');actions.after(loading);const observer=new MutationObserver(()=>{loading.textContent=$('status').textContent;});observer.observe($('status'),{childList:true,subtree:true,characterData:true});
 const recovery=panel.querySelector('details');recovery.id='archive-recovery';recovery.hidden=true;recovery.querySelector('summary').textContent='Если загрузка не удалась: выбрать свой архив';
 $('status').textContent='Готово к запуску';
 document.querySelector('.keys').textContent='WASD — движение · мышь — обзор · F — действие · R — разговор · J — журнал · I — инвентарь · M — карта';
 return {setBusy(on){loading.hidden=!on;loading.textContent=$('status').textContent;next.disabled=on||save.status!=='ready';character.disabled=config.disabled=on;demo.disabled=on;demo.textContent=on?'Загрузка…':'Новая игра';},showRecovery(){recovery.hidden=false;recovery.open=true;}};
}
