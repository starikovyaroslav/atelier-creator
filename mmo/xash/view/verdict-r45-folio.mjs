// R45 original tribunal folio. No storage/domain writes or native commands;
// a verified native chapter modal supplies the existing action options.
import {r34StoryRecords} from './shift-campaign-narrative.mjs';
import {voxR40Evidence} from './vox-r40-console.mjs';
import {chapterDialogue} from './hive-dialog-content.mjs';
const R45_DECISIONS=Object.freeze({
 order:Object.freeze({id:'verdict-order',title:'Сохранить порядок ведомства',short:'ЕДИНАЯ ПЕЧАТЬ',preview:'Ведомство сохранит контроль и прежнюю очередь. Часть жителей уйдёт.',text:'Распределение снова контролирует ведомство. Пайки выдают по прежней очереди; часть жителей ушла.'}),
 compromise:Object.freeze({id:'verdict-compromise',title:'Подписать прозрачный компромисс',short:'ДВЕ ПОДПИСИ',preview:'Обе стороны получат доступ к ведомости. Две подписи на каждой выдаче; спорные строки будут видны всем.',text:'Ведомость открыта обеим сторонам. Две подписи на каждой выдаче; спорные строки видны всем.'}),
 residents:Object.freeze({id:'verdict-residents',title:'Передать контроль жителям',short:'ОТВЕТСТВЕННОСТЬ ЖИТЕЛЕЙ',preview:'Жители будут распределять свободный запас. Ведомство отстранится; у квартала появятся новые обязанности.',text:'Теперь сами жители распределяют свободный запас. Ведомство отстранилось; на квартале появились новые обязанности.'})
});
const R45_LEGACY=Object.freeze({arrival:Object.freeze({legal:'Проверенная печать',witness:'Свидетельство Иво'}),tithe:Object.freeze({report:'Официальная недостача',bargain:'Исправленная ведомость',mercy:'Провизия жителям'}),vox:Object.freeze({official:'Официальный доклад',truth:'Доклад с показаниями'})});
const R45_STOCK=Object.freeze([{id:'total',label:'Всего в ведомости',value:120},{id:'reserved',label:'Зарезервировано',value:86},{id:'free',label:'Свободный остаток',value:34}].map(Object.freeze));
const R45_VISITED=Object.freeze(['review-records','hear-prefect','hear-residents','check-stock']);
const r45Used=(s,id)=>s?.used?.[id]===true;
const r45Own=(o,k)=>Object.hasOwn(o??{},k);
const r45Decision=s=>r45Own(R45_DECISIONS,s?.decisions?.verdict)?R45_DECISIONS[s.decisions.verdict]:null;
const r45Ready=s=>R45_VISITED.every(id=>r45Used(s,id));
export function verdictR45Presentation(s) {
 if(s?.finished)return [];
 if(s?.chapter==='verdict')return [
  ...(r45Used(s,'review-records')?[{id:'docket',description:'Открыть изученное дело'}]:[]),
  ...(r45Used(s,'check-stock')?[{id:'allocation',description:'Открыть сверенную ведомость'}]:[]),
  ...(r45Decision(s)&&r45Ready(s)?[{id:'council',description:'Прочитать подписанный наряд'}]:[])
 ];
 if(s?.chapter==='epilogue'&&r45Decision(s)&&r45Used(s,'visit-epilogue'))return [{id:'square',description:'Прочитать решение совета'}];
 return [];
}
export function verdictR45Evidence(s,{openedDocket=false}={}) {
 const rows=[];
 const add=(id,title,text,tone='neutral')=>rows.push({id,title,text,tone});
 if(r45Used(s,'review-records')||openedDocket&&s?.chapter==='verdict'){
  if(s.lineage==='shift-tithe'){
   for(const r of r34StoryRecords(s))if(r.id!=='verdict')add('archive-'+r.id,r.title,r.text);
  }else if(!s.lineage){
   for(const id of ['arrival','tithe','vox']){
    const d=s.decisions?.[id],table=R45_LEGACY[id];
    if(r45Own(table,d))add('archive-'+id,{arrival:'Проходная',tithe:'Десятина',vox:'Вокс-узел'}[id],table[d]);
   }
  }
  for(const [i,t] of voxR40Evidence(s).entries())add('signal-'+i,'Запись вокс-узла',t);
 }
 if(r45Used(s,'hear-prefect'))add('testimony-authority','Выслушан · Равен',chapterDialogue('verdict','raven',s).text,'authority');
 if(r45Used(s,'hear-residents'))add('testimony-residents','Выслушан · Иво',chapterDialogue('verdict','ivo',s).text,'residents');
 if(r45Used(s,'check-stock'))add('stock','Ведомость сверена','Всего 120 · зарезервировано 86 · свободно 34.');
 if(r45Used(s,'verdict-mediation'))add('mediation','Дополнительная запись','Общее согласие собрано.');
 if(r45Used(s,'verdict-inventory'))add('inventory','Дополнительная запись','Скрытый резерв перепроверен. Количество в этом деле не указано.');
 return rows;
}
export class VerdictR45Session {
 constructor(zone,target,state,options,readOnly=false){
  this.zone=zone;this.target=target;this.state=state;this.active=true;this.busy=false;this.draft=null;this.values={};this.notice='';
  const expected=zone==='verdict'&&state?.chapter==='verdict'?{docket:['review-records'],allocation:['check-stock','verdict-inventory'],council:Object.values(R45_DECISIONS).map(d=>d.id)}:zone==='epilogue'&&state?.chapter==='epilogue'?{square:['visit-epilogue']}:{};
  this.valid=r45Own(expected,target)&&!state?.finished;
  this.options=this.valid&&!readOnly?options.filter(a=>expected[target].includes(a.id)).map(a=>Object.freeze({id:a.id,label:a.label})):[];
  this.readOnly=!!readOnly;this.signed=this.valid&&r45Ready(state)?r45Decision(state):null;
 }
 has(id){return this.active&&this.valid&&!(this.target==='council'&&this.signed)&&this.options.some(a=>a.id===id);}
 pickStock(row,value){
  if(!this.has('check-stock')||this.target!=='allocation'||!r45Used(this.state,'review-records')||r45Used(this.state,'check-stock')||!R45_STOCK.some(r=>r.id===row)||!R45_STOCK.some(r=>r.value===value))return false;
  this.values={...this.values,[row]:value};this.notice='Черновик ведомости · изменения не сохранены.';return true;
 }
 stockReady(){return this.has('check-stock')&&this.target==='allocation'&&r45Used(this.state,'review-records')&&!r45Used(this.state,'check-stock')&&R45_STOCK.every(r=>this.values[r.id]===r.value)&&this.values.reserved+this.values.free===this.values.total;}
 choose(id){
  if(this.target!=='council'||!r45Ready(this.state)||this.signed||!this.has(id)||!Object.values(R45_DECISIONS).some(d=>d.id===id))return false;
  this.draft=this.draft===id?null:id;this.notice=this.draft?'Черновик наряда · не подписан.':'Черновик снят.';return true;
 }
 reset(){if(!this.active||this.busy)return false;this.draft=null;this.values={};this.notice='Черновик очищен. Ничего не сохранено.';return true;}
 canCommit(id){
  if(!this.has(id)||this.busy||this.state?.finished)return false;
  if(id==='review-records')return this.target==='docket'&&!r45Used(this.state,id);
  if(id==='check-stock')return this.stockReady();
  if(id==='visit-epilogue')return this.target==='square'&&!!this.signed&&!r45Used(this.state,id);
  return this.target==='council'&&r45Ready(this.state)&&!this.signed&&this.draft===id&&Object.values(R45_DECISIONS).some(d=>d.id===id);
 }
 commit(id,answer){
  if(!this.canCommit(id)||typeof answer!=='function')return false;
  this.busy=true;let ok=false;
  try{ok=answer(id)===true;}finally{this.busy=false;if(ok)this.close();else if(this.active)this.notice='Не сохранено. Проверьте состояние и повторите.';}
  return ok;
 }
 close(){this.active=false;this.draft=null;this.values={};this.options=[];}
}
const r45El=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const r45Button=(label,fn)=>{const b=r45El('button','arrival-option r45-button',label);b.type='button';b.addEventListener('click',fn);return b;};
function r45Record(row){const a=r45El('article','r45-record r45-'+row.tone);a.append(r45El('h3','r45-record-heading',row.title),r45El('p','',row.text));return a;}
function r45Signed(s){const a=r45El('article','r45-signed');a.append(r45El('div','r45-stamp','НАРЯД ПОДПИСАН'),r45El('h3','',s.title),r45El('p','',s.text));return a;}
export function mountVerdictR45Folio(host,session,{answer,optional,close}){
 if(!session.valid)return false;
 const frame=r45El('section','r45-folio'),body=r45El('div','r45-sheet'),foot=r45El('div','r45-footer'),status=r45El('p','r45-status');
 status.setAttribute('role','status');status.setAttribute('aria-live','polite');const crown=r45El('div','r45-crown');crown.append(r45El('span','r45-kicker','СЕКТОР VII / РАСПРЕДЕЛЕНИЕ'),r45El('span','r45-file','ДЕЛО · VII'));
 frame.append(crown,body,foot);foot.append(status);host.append(frame);
 const live=()=>session.active;
 const setStatus=msg=>{session.notice=msg;status.textContent=msg;};
 const commit=(id)=>{if(!live())return;if(!session.commit(id,answer)&&live())setStatus(session.notice||'Не сохранено.');};
 const primary=(label,fn)=>{const b=r45Button(label,fn);b.classList.add('r45-primary');return b;};
 const list=r45El('div','r45-records');const s=session.state;
 if(session.target==='docket'||session.target==='council'){
  const rows=verdictR45Evidence(s,{openedDocket:session.target==='docket'&&session.has('review-records')});
  for(const row of rows)list.append(r45Record(row));
  if(!r45Used(s,'hear-prefect'))list.append(r45Record({title:'Запад / ведомство',text:'Показание ещё не записано.',tone:'neutral'}));
  if(!r45Used(s,'hear-residents'))list.append(r45Record({title:'Восток / жители',text:'Показание ещё не записано.',tone:'neutral'}));
  if(!r45Used(s,'check-stock'))list.append(r45Record({title:'Резерв провизии',text:'Ведомость ещё не сверена.',tone:'neutral'}));
  const evidence=r45El('section','r45-evidence');evidence.append(r45El('h3','r45-section','МАТЕРИАЛЫ ДЕЛА'),list);
  if(session.target==='docket'){body.append(evidence);if(session.has('review-records'))foot.append(primary('Изучить дело · внести запись',()=>commit('review-records')));setStatus(r45Used(s,'review-records')?'Дело изучено · сохранено.':'Архив открыт · отметка ещё не внесена.');}
  else{
   body.classList.add('r45-council');body.append(evidence);
   const forms=r45El('section','r45-orders');forms.append(r45El('h3','r45-section',session.signed?'ПОДПИСАННЫЙ НАРЯД':'ПРОЕКТ НАРЯДА'));body.append(forms);
   if(session.signed){forms.append(r45Signed(session.signed));setStatus('Подписано · сохранено. Только чтение.');}
   else{
    const cards=[];const sign=primary('Подписать выбранный наряд',()=>commit(session.draft));sign.disabled=true;
    const clear=r45Button('Снять черновик',()=>{if(session.reset())refresh();});
    const refresh=()=>{for(const [id,b] of cards)b.setAttribute('aria-pressed',String(session.draft===id));sign.disabled=!session.canCommit(session.draft);setStatus(session.notice||'Выберите проект. Пока ничего не сохранено.');};
    for(const d of Object.values(R45_DECISIONS)){
     const b=r45Button('',()=>{if(session.choose(d.id))refresh();});b.classList.add('r45-order');b.disabled=!session.has(d.id)||!r45Ready(s);
     b.append(r45El('span','r45-order-tag',d.short),r45El('strong','',d.title),r45El('span','r45-order-body',d.preview));cards.push([d.id,b]);forms.append(b);
    }
    foot.append(clear,sign);refresh();
   }
  }
 }else if(session.target==='allocation'){
  const done=r45Used(s,'check-stock'),table=r45El('section','r45-ledger');body.append(table);
  table.append(r45El('h3','r45-section','ВЕДОМОСТЬ / ПРОВИЗИЯ'),r45El('p','r45-note','Исходная ведомость: всего 120, зарезервировано 86, свободно 34. Сверьте категории, не меняя запасы.'));
  const check=primary('Сверить и зарегистрировать',()=>{if(session.stockReady())commit('check-stock');else setStatus('Строки не сходятся с исходной ведомостью. Проверьте категории.');});
  const rows=[];
  const refresh=()=>{for(const [row,value,b] of rows)b.setAttribute('aria-pressed',String(session.values[row]===value));setStatus(session.notice||'Черновик · не сохранён.');};
  for(const r of R45_STOCK){
   const row=r45El('div','r45-ledger-row');row.append(r45El('strong','',r.label));
   if(done)row.append(r45El('span','r45-quantity',String(r.value)));
   else{const group=r45El('div','r45-quantities');group.setAttribute('role','group');group.setAttribute('aria-label',r.label);
    for(const v of [34,120,86]){const b=r45Button(String(v),()=>{if(session.pickStock(r.id,v))refresh();});rows.push([r.id,v,b]);group.append(b);}
    row.append(group);
   }
   table.append(row);
  }
  if(!done&&session.has('check-stock')){foot.append(r45Button('Очистить ведомость',()=>{if(session.reset())refresh();}),check);refresh();}
  else setStatus(done?'Ведомость сверена · сохранено.':'Ведомость недоступна для регистрации.');
  if(session.has('verdict-inventory'))foot.append(r45Button('Перепроверить скрытый резерв',()=>{if(live())optional('verdict-inventory');}));
 }else if(session.target==='square'){
  if(session.signed){body.append(r45El('h3','r45-section','НАРЯД / ЖИЛОЙ КВАРТАЛ'),r45Signed(session.signed),r45El('p','r45-note',chapterDialogue('epilogue','square',s).text));}
  if(session.has('visit-epilogue')&&session.signed)foot.append(primary('Осмотреть изменившийся район',()=>commit('visit-epilogue')));
  setStatus(r45Used(s,'visit-epilogue')?'Район осмотрен · сохранено.':'Решение подписано ранее · осмотр ещё не записан.');
 }
 (host.querySelector('button:not(:disabled)')??close)?.focus();
 return true;
}
