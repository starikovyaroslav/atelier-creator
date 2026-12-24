import {evidenceHint} from './shift-evidence.mjs';
import {evidenceUI} from './shift-evidence-ui.mjs';
import {ObjectSession} from './shift-object-contract.mjs';
const el=(tag,cls,text='')=>Object.assign(document.createElement(tag),{className:cls,textContent:text});
// This DOM is a projection of the object session, not a separate reward path.
export function createObjectUI(action,onCommit,state){
 const session=new ObjectSession(action),root=el('section','shift-object-workbench'),title=el('h3','shift-object-title',session.spec.title),card=el('article','shift-object-paper'),feedback=el('p','shift-object-feedback'),controls=el('div','shift-object-controls');
 feedback.setAttribute('aria-live','polite');root.append(title,card,feedback,controls);
 function button(label,verb,field,cls='arrival-option'){const b=el('button',cls,label);b.type='button';b.dataset.objectVerb=verb;b.dataset.objectField=field;b.onclick=()=>{if(!session.act(verb,field)){feedback.textContent=verb==='apply'?'Запись не совпадает с номером и оригинальной печатью. Проверьте сведения.':'Это действие пока не подтверждает нужный факт.';return;}feedback.textContent=verb==='inspect'?'Поле осмотрено и зафиксировано.':verb==='flip'?'Оборот документа.':verb==='apply'?'Записи совпадают.':'Действие завершено.';if(session.complete){if(!onCommit(session.proof()))feedback.textContent='Не удалось сохранить действие. Закройте и повторите.';return;}render();};return b;}
 function render(){
  card.replaceChildren(el('small','shift-object-kicker','ВЕДОМСТВЕННАЯ КОПИЯ · СЕКТОР VII'));
  for(const [field,label] of session.spec[session.side]){const b=button(label,session.spec.kind==='compare'?'apply':'inspect',field,'shift-object-field');if(session.history.some(e=>e.field===field))b.classList.add('observed');card.append(b);}
  controls.replaceChildren();
  if(session.spec.kind==='document'&&session.side==='front'&&session.spec.back.length)controls.append(button('Перевернуть лист','flip','back'));
  const terminal=session.spec.steps.at(-1);
  const final=button(terminal.verb==='return'?'Вернуть лист в реестр':'Взять копию',terminal.verb,terminal.field);
  final.disabled=session.next?.verb!==terminal.verb;controls.append(final);
  card.dataset.objectSide=session.side;root.dataset.objectStep=String(session.history.length);
 }
 if(session.spec.kind==='compare'){feedback.textContent='Сопоставьте архивные записи с собранными источниками.';const details=el('details','shift-evidence-notes'),summary=el('summary','','Сверить с личным делом');details.append(summary,evidenceUI(state));const hint=el('button','arrival-option','Подсказка'),hintText=el('p','shift-object-feedback');hint.type='button';hintText.setAttribute('aria-live','polite');let level=0;hint.onclick=()=>{hintText.textContent=evidenceHint(state,level);level++;if(level>=3)hint.disabled=true;};root.append(details,hint,hintText);}
 else feedback.textContent=session.spec.back.length?'Изучите номер документа и отметки на обороте.':'Изучите номер и заберите подтверждённую копию.';
 render();return{element:root,close:()=>session.close()};
}
