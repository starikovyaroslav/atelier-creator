// Object evidence is an ordered, replay-validated interaction history.
// A click on the action label alone never awards an item or fact.
const step=(verb,field)=>Object.freeze({verb,field});
export const OBJECTS=Object.freeze({
 'skill-trust-copy':{kind:'document',title:'Доверенная копия Иво',code:'VII-042',front:[['number','VII-042 · исходная печать B · 06:40'],['holder','Копия Иво, переданная по доверию']],back:[],steps:[step('inspect','number'),step('take','copy')]},
 'skill-regulation':{kind:'document',title:'Заверенная протокольная копия',code:'VII-042',front:[['number','VII-042 · печать B · 06:40'],['rule','Действительная печать + независимая отметка']],back:[],steps:[step('inspect','number'),step('inspect','rule'),step('take','copy')]},
 'skill-observe-seal':{kind:'document',title:'Внимательный осмотр реестра',code:'VII-042',front:[['number','VII-042'],['registry','Лист реестра']],back:[['stamp','Печать B · 06:40'],['correction','Поздняя правка 06:57']],steps:[step('inspect','number'),step('flip','back'),step('inspect','stamp'),step('return','registry')]},
 'worker-copy':{kind:'document',title:'Копия наряда Иво',code:'VII-042',front:[['number','Наряд VII-042'],['holder','Иво · бригада 07'],['section','Сектор VII']],back:[['stamp','Печать B · 06:40'],['note','Копия работника'],['blank','Оборотный лист']],steps:[step('inspect','number'),step('flip','back'),step('inspect','stamp'),step('take','copy')]},
 'inspect-seal':{kind:'document',title:'Лист реестра',code:'VII-042',front:[['number','Наряд VII-042'],['registry','Реестр смены'],['section','Публичный лист']],back:[['stamp','Печать B · 06:40'],['correction','Поздняя правка · 06:57'],['blank','Служебное поле']],steps:[step('inspect','number'),step('flip','back'),step('inspect','stamp'),step('inspect','correction'),step('return','registry')]},
 'confirm-witness':{kind:'document',title:'Копия свидетеля очереди',code:'VII-042',front:[['number','Наряд VII-042'],['witness','Отметка очереди · 06:40'],['note','Независимая копия соседа']],back:[],steps:[step('inspect','number'),step('inspect','witness'),step('take','copy')]},
 'print-counter-copy':{kind:'document',title:'Распечатка счётчика',code:'VII-042',front:[['number','VII-042 · подтверждено B/2'],['note','Независимая отметка VII']],back:[],steps:[step('inspect','number'),step('take','copy')]},
 'archive-copy':{kind:'compare',title:'Публичная ведомость',code:'VII-042',front:[['wrong-a','VII-024 · печать B · 06:40'],['right','VII-042 · печать B · 06:40'],['wrong-b','VII-042 · печать A · 06:57']],back:[],steps:[step('apply','right'),step('take','copy')]}
});
export function requiresObjectProof(action){return Object.hasOwn(OBJECTS,action);}
const same=(a,b)=>a?.verb===b.verb&&a?.field===b.field&&Object.keys(a).length===2;
export function verifyObjectProof(action,proof){
 const spec=OBJECTS[action];return !!spec&&Array.isArray(proof)&&proof.length===spec.steps.length&&spec.steps.every((s,i)=>same(proof[i],s));
}
export class ObjectSession{
 constructor(action){if(!requiresObjectProof(action))throw Error('Unknown object action');this.action=action;this.spec=OBJECTS[action];this.history=[];this.side='front';this.closed=false;}
 get complete(){return verifyObjectProof(this.action,this.history);}
 get next(){return this.spec.steps[this.history.length]??null;}
 act(verb,field){
  if(this.closed||this.complete||!this.next||!same({verb,field},this.next))return false;
  if(verb==='inspect'&&!this.spec[this.side].some(([key])=>key===field))return false;
  if(verb==='flip')this.side=field;
  this.history.push({verb,field});return true;
 }
 proof(){return this.complete&&!this.closed?this.history.map(e=>({...e})):null;}
 close(){this.closed=true;this.history=[];}
}
