import {readShift} from './shift-vii-domain.mjs';
import {newTitheSave,readTithe,beginTitheFromShift} from './tithe-shift-domain.mjs';
import {inspectTitheVisualManifest} from './tithe-native-visuals.mjs';
import layout from './tithe-layout.json' with {type:'json'};
// Dedicated opt-in Shift continuation query until the complete actual native
// Tithe visual/gameplay gate passes. No changes to the live V25 root CTA.
export const SHIFT_R7_URL='/xash/?shift-story=1&npc=1&art-pass=1&cast=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1&cinematic=1&tithe=1';
export const TITHE_R7_URL='/xash/?chapter=tithe&shift-continuation=1';
export function inspectShiftTitheTransition(storage){
 const shift=readShift(storage);if(shift.status!=='ready'||!shift.state.finished)return{status:'unavailable'};
 let incoming;try{incoming=newTitheSave(shift.save);}catch{return{status:'legacy-unobserved'};}
 const active=readTithe(storage);
 if(active.status==='empty')return{status:'new',shift:shift.save};
 if(active.status==='ready'&&JSON.stringify(active.save.source.save)===JSON.stringify(incoming.source.save))return{status:'resume',shift:shift.save,finished:active.state.finished};
 return{status:'conflict',shift:shift.save};
}
export function enterShiftTithe(storage,{confirmed=false}={}){
 const choice=inspectShiftTitheTransition(storage);if(!['new','resume','conflict'].includes(choice.status))return{status:choice.status};if(choice.status==='conflict'&&!confirmed)return{status:'conflict'};
 const started=beginTitheFromShift(storage,choice.shift,{confirmed});if(started.status!=='ready')return{status:started.status};
 return{status:'ready',url:TITHE_R7_URL};
}
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
const button=(cls,label)=>{const b=el('button',cls,label);b.type='button';return b;};
export function setupShiftTitheContinuation({storage,demo,status}){
 const container=el('div','shift-r7-launch'),go=button('shift-secondary','Продолжить · Десятина'),message=el('p','shift-replay-summary'),returnActive=button('shift-secondary','Открыть сохранённую Десятину'),confirm=el('dialog','shift-title-dialog');
 message.setAttribute('role','status');container.hidden=true;message.hidden=true;returnActive.hidden=true;container.append(go,returnActive,message);demo.before(container);document.body.append(confirm);
 let pending=false,busy=false,available=false;
 function refresh(){
  const choice=inspectShiftTitheTransition(storage),tithe=readTithe(storage);
  container.hidden=pending||choice.status==='unavailable'&&tithe.status!=='ready';
  if(container.hidden)return;
  go.hidden=!['new','resume','conflict'].includes(choice.status);returnActive.hidden=tithe.status!=='ready'||choice.status==='resume';
  go.disabled=returnActive.disabled=busy||!available;go.textContent=choice.status==='resume'?(choice.finished?'Вернуться · Десятина закрыта':'Продолжить · Десятина'):'Продолжить · Десятина';
  message.hidden=available&&choice.status!=='legacy-unobserved';message.textContent=choice.status==='legacy-unobserved'?'Старая смена не содержит необходимых наблюдений. Пройдите новую, чтобы перенести её без выдуманных записей.':!available?'Склад пока не готов к входу. Существующее дело не изменено.':'';
 }
 function proceed(confirmed=false){try{const next=enterShiftTithe(storage,{confirmed});if(next.status==='ready')location.assign(next.url);else throw Error('Unavailable continuation');}catch{message.hidden=false;message.textContent='Не удалось подготовить продолжение. Прежняя смена сохранена.';}}
 go.onclick=()=>{
  if(pending||busy||!available)return;const choice=inspectShiftTitheTransition(storage);
  if(choice.status!=='conflict'){proceed();return;}
  confirm.setAttribute('aria-label','Начать другую Десятину');confirm.replaceChildren(el('h2','arrival-dialog-title','Начать другую Десятину?'),el('p','arrival-dialog-text','Другая Смена VII станет источником этого наряда. Прежняя Десятина будет сохранена отдельно.'));
  const yes=button('arrival-option','Сохранить прежнюю и продолжить'),no=button('arrival-close','Отмена');confirm.append(yes,no);no.onclick=()=>confirm.close();yes.onclick=()=>{try{confirm.close();proceed(true);}catch{status.textContent='Продолжение не изменено.';}};confirm.showModal();no.focus();
 };
 returnActive.onclick=()=>{if(!pending&&!busy&&available&&readTithe(storage).status==='ready')location.assign(TITHE_R7_URL);};
 refresh();inspectTitheVisualManifest(layout).then(m=>{available=m.status==='ready';refresh();});
 return{setPending(value){pending=!!value;refresh();},setBusy(value){busy=!!value;refresh();},refresh};
}
