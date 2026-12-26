import {storyBindingLegend} from './story-bindings.mjs';
// Desktop-first private title screen and objective presentation. No simulated
// rewards, camera movement, or destructive save operations in this module.
import {settingsControls,writeSettings} from './campaign-settings.mjs';
import {movementSettingsControls} from './native-movement-profile.mjs';
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;};
export function shiftGoal(state,options,gateNative){
 const used=state.used??{},ids=new Set(options.map(o=>o.id));
 if(state.finished)return 'Смена завершена. Решения сохранены. Esc — меню и новая смена.';
 if(state.decision)return used.ration?(ids.has('share-personal-ration')?'Выход открыт. Можно вернуться к Иво и распорядиться своим пайком.':ids.has('return-witness-copy')?'Выход открыт. Можно вернуться к свидетелю и решить, у кого останется его копия.':'Пройдите к выходу из сектора.'):gateNative?'Пройдите через ворота к окну пайка.':'Ожидайте открытия прохода.';
 if(!used.accept)return 'Получите временный наряд у регистратора.';
 if(ids.has('legal')||ids.has('witness'))return 'Предъявите собранные сведения регистратору. Можно продолжить сверку перед решением.';
 if(ids.has('confirm-witness'))return 'Найдите свидетеля очереди и сопоставьте копии.';
 if(used.listen&&(ids.has('worker-copy')||ids.has('skill-trust-copy')))return 'Изучите копию наряда Иво.';
 if(ids.has('print-counter-copy'))return 'Возьмите независимую распечатку счётчика.';
 if(ids.has('record-signal')||ids.has('skill-selftest'))return 'Осмотрите сигнальный узел в служебной галерее.';
 if(ids.has('archive-copy'))return 'Сопоставьте записи в публичном архиве, выше по лестнице.';
 if(ids.has('inspect-seal'))return 'Изучите печать в публичном реестре.';
 if(ids.has('listen')||ids.has('service-access')||ids.has('read-rule')||ids.has('skill-regulation')||ids.has('skill-observe-seal'))return 'Выберите источник: Иво, техник или открытый регламент.';
 // A fail-visible guard, not a fictional objective. The exhaustive runtime
 // graph asserts no valid undecided save reaches this branch.
 return 'Не найден следующий сюжетный шаг. Откройте личное дело.';
}
export function setupShiftPresentation({saved,settings,demo,originLabel,onFresh=()=>{},onSettings=()=>{}}){
 const body=document.body,panel=document.querySelector('#launch .panel');body.classList.add('shift-production');
 document.title='УЛЕЙ · Смена VII';panel.querySelector('small').textContent='ОДИНОЧНАЯ ИГРА · НИЖНИЙ УЛЕЙ';
 panel.querySelector('h1').textContent='УЛЕЙ';const subtitle=el('h2','shift-title-sub','СМЕНА VII');panel.querySelector('h1').after(subtitle);
 panel.querySelector('p').textContent='В городе, где твоё имя весит не больше печати, одна пропавшая отметка оставила рабочего без пайка.';
 const actions=el('div','shift-title-actions'),newGame=el('button','shift-secondary','Новая смена'),settingsButton=el('button','shift-secondary','Настройки'),world=el('a','shift-secondary','Другие миры · Арракис');world.href='/xash/?world=arrakis';
 const info=el('p','shift-title-save');info.textContent=saved.status==='ready'?'Сохранено · '+saved.state.eventCount+' записей'+(saved.state.finished?' · Смена закрыта':''):saved.status==='invalid'?'Сохранение не читается. Предыдущие данные будут сохранены отдельно.':'Начните путь с первого наряда.';
 demo.before(info);demo.after(actions);actions.append(newGame,settingsButton,world);newGame.type=settingsButton.type='button';newGame.hidden=saved.status==='empty';
 if(saved.status==='invalid')demo.disabled=true;
 const modal=el('dialog','shift-title-dialog');modal.setAttribute('aria-label','Настройки игры');const form=el('div','shift-title-settings');modal.append(el('h2','arrival-dialog-title','Настройки'),form);form.append(settingsControls(settings,onSettings),movementSettingsControls(settings,writeSettings));const close=el('button','arrival-close','Готово');close.type='button';modal.append(close);body.append(modal);
 settingsButton.onclick=()=>modal.showModal();close.onclick=()=>modal.close();
 const confirm=el('dialog','shift-title-dialog');confirm.setAttribute('aria-label','Начать новую смену');confirm.append(el('h2','arrival-dialog-title','Начать новую смену?'),el('p','arrival-dialog-text','Существующее сохранение будет скопировано в резервную запись. Новая история заменит его только после первого подтверждённого действия.'));
 const yes=el('button','arrival-option','Начать новую смену'),no=el('button','arrival-close','Отмена');yes.type=no.type='button';confirm.append(yes,no);body.append(confirm);newGame.onclick=()=>confirm.showModal();no.onclick=()=>confirm.close();yes.onclick=()=>{try{onFresh();}catch{info.textContent='Не удалось сохранить резервную копию. Старое дело не изменено.';confirm.close();return;}confirm.close();if(originLabel){originLabel.hidden=false;demo.before(originLabel);}demo.disabled=false;demo.textContent='Начать новую смену';newGame.hidden=true;info.textContent='Выберите специализацию или начните без неё.';demo.focus();};
 const legend=el('p','shift-title-keys');panel.append(legend);legend.textContent=storyBindingLegend(settings.bindings);document.querySelector('header .mode').textContent='СМЕНА VII';
 return {setBusy(busy){for(const x of [newGame,settingsButton])x.disabled=busy;world.setAttribute('aria-disabled',String(busy));world.style.pointerEvents=busy?'none':'';}};
}
